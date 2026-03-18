from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
import shutil
from datetime import datetime

from controllers import AuthController, StudentController, AdminController, ChatController, PsychiatristController
from jwt_ import verify_token
from models import User

app = FastAPI(title="AI University API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "transcripts"), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "documents"), exist_ok=True)

# Pydantic models
class RegisterRequest(BaseModel):
    email: str
    password: str
    user_type: str
    full_name: str

class LoginRequest(BaseModel):
    email: str
    password: str
    user_type: str

class ChatRequest(BaseModel):
    message: str
    advisor_type: str
    context: Optional[str] = ""

class TranscriptUpload(BaseModel):
    cgpa: Optional[float] = None
    semester: Optional[int] = None

# Dependency to get current user
async def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = verify_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail="Authentication failed")

# Auth endpoints
@app.post("/api/auth/register")
async def register(request: RegisterRequest):
    result = AuthController.register(
        request.email,
        request.password,
        request.user_type,
        request.full_name
    )
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.post("/api/auth/login")
async def login(request: LoginRequest):
    result = AuthController.login(
        request.email,
        request.password,
        request.user_type
    )
    if not result["success"]:
        raise HTTPException(status_code=401, detail=result["message"])
    return result

@app.get("/api/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    user = User.find_by_id(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.pop("password", None)
    return {"success": True, "user": user}

# Student endpoints
@app.post("/api/student/transcript")
async def upload_transcript(
    file: UploadFile = File(...),
    cgpa: Optional[float] = None,
    semester: Optional[int] = None,
    current_user: dict = Depends(get_current_user)
):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Only students can upload transcripts")
    
    file_path = os.path.join(UPLOAD_DIR, "transcripts", f"{current_user['user_id']}_{datetime.now().timestamp()}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    result = StudentController.upload_transcript(
        current_user["user_id"],
        file.filename,
        file_path,
        cgpa,
        semester
    )
    return result

@app.get("/api/student/transcripts")
async def get_transcripts(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = StudentController.get_transcripts(current_user["user_id"])
    return result

@app.get("/api/student/profile")
async def get_student_profile(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = StudentController.get_profile(current_user["user_id"])
    return result

# Admin endpoints
@app.post("/api/admin/document")
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = "handbook",
    current_user: dict = Depends(get_current_user)
):
    if current_user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can upload documents")
    
    file_path = os.path.join(UPLOAD_DIR, "documents", f"{datetime.now().timestamp()}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    result = AdminController.upload_document(
        current_user["user_id"],
        file.filename,
        file_path,
        document_type
    )
    return result

@app.get("/api/admin/documents")
async def get_documents(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = AdminController.get_documents()
    return result

@app.delete("/api/admin/document/{doc_id}")
async def delete_document(doc_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = AdminController.delete_document(doc_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result

@app.post("/api/admin/index-documents")
async def index_documents(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    success = ChatController.index_documents_to_vector_db()
    if success:
        return {"success": True, "message": "Documents indexed to vector database for RAG"}
    else:
        return {"success": False, "message": "Vector database not available or no documents to index"}

@app.get("/api/admin/analytics")
async def get_analytics(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = AdminController.get_student_analytics()
    return result

# Chat endpoints
@app.post("/api/chat")
async def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Only students can use advisors")
    
    # Check warning advisor access
    if request.advisor_type == "warning":
        user = User.find_by_id(current_user["user_id"])
        if user.get("warning_count", 0) == 0:
            raise HTTPException(status_code=403, detail="Warning advisor only available to students with warnings")
    
    result = ChatController.generate_response(
        current_user["user_id"],
        request.advisor_type,
        request.message,
        request.context
    )
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    
    return result

@app.get("/api/chat/history/{advisor_type}")
async def get_chat_history(advisor_type: str, current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = ChatController.get_chat_history(current_user["user_id"], advisor_type)
    return result

# Psychiatrist endpoints
@app.post("/api/psychiatrist/classify")
async def classify_message(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = PsychiatristController.classify_message(
        current_user["user_id"],
        request.message
    )
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    
    return result

@app.get("/api/psychiatrist/classifications")
async def get_classifications(current_user: dict = Depends(get_current_user)):
    if current_user["user_type"] != "student":
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    result = PsychiatristController.get_student_classifications(current_user["user_id"])
    return result

@app.get("/")
async def root():
    return {"message": "AI University API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
