import bcrypt
from models import User, Transcript, ChatHistory, AdminDocument, PsychiatristClassification, Analytics
from jwt_ import create_access_token
import os
from typing import List, Dict, Optional
from psychiatrist_classifier import get_classifier
from groq import Groq
from dotenv import load_dotenv
import PyPDF2
import docx

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

try:
    from vector_db.chroma_client import (
        search_documents, add_documents, clear_collection, 
        ADMIN_DOCS_COLLECTION, STUDENT_TRANSCRIPTS_COLLECTION, PSYCHIATRIST_CHAT_COLLECTION
    )
    MILVUS_AVAILABLE = True
    print("✓ ChromaDB vector database available for RAG")
except Exception as e:
    MILVUS_AVAILABLE = False
    print(f"⚠ Vector database not available: {e}")

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

class AuthController:
    @staticmethod
    def register(email: str, password: str, user_type: str, full_name: str):
        existing_user = User.find_by_email(email)
        if existing_user:
            return {"success": False, "message": "Email already registered"}
        
        hashed_password = hash_password(password)
        user_id = User.create(email, hashed_password, user_type, full_name)
        
        if user_id:
            token = create_access_token({"user_id": user_id, "email": email, "user_type": user_type})
            return {
                "success": True,
                "token": token,
                "user": {
                    "id": user_id,
                    "email": email,
                    "user_type": user_type,
                    "full_name": full_name
                }
            }
        return {"success": False, "message": "Registration failed"}
    
    @staticmethod
    def login(email: str, password: str, user_type: str):
        user = User.find_by_email(email)
        
        if not user:
            return {"success": False, "message": "Invalid credentials"}
        
        if user["user_type"] != user_type:
            return {"success": False, "message": "Invalid user type"}
        
        if not verify_password(password, user["password"]):
            return {"success": False, "message": "Invalid credentials"}
        
        token = create_access_token({
            "user_id": user["id"],
            "email": user["email"],
            "user_type": user["user_type"]
        })
        
        return {
            "success": True,
            "token": token,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "user_type": user["user_type"],
                "full_name": user["full_name"],
                "warning_count": user.get("warning_count", 0)
            }
        }

class StudentController:
    @staticmethod
    def upload_transcript(student_id: int, file_name: str, file_path: str, cgpa: float = None, semester: int = None):
        transcript_id = Transcript.create(student_id, file_name, file_path, cgpa, semester)
        
        # Index transcript to vector DB for RAG (student-specific)
        if MILVUS_AVAILABLE:
            try:
                transcript_text = f"Student Transcript:\nCGPA: {cgpa}\nSemester: {semester}\nFile: {file_name}"
                
                # Try to extract text from PDF if possible
                if file_path.endswith('.pdf'):
                    extracted = ChatController.extract_text_from_pdf(file_path)
                    if extracted:
                        transcript_text += f"\n\nTranscript Details:\n{extracted[:2000]}"
                
                add_documents(
                    STUDENT_TRANSCRIPTS_COLLECTION,
                    [transcript_text],
                    metadata_list=[{"student_id": student_id, "cgpa": cgpa, "semester": semester, "file_name": file_name}],
                    user_ids=[student_id]
                )
                print(f"✓ Indexed transcript for student {student_id} to vector DB")
            except Exception as e:
                print(f"⚠ Failed to index transcript: {e}")
        
        return {"success": True, "transcript_id": transcript_id}
    
    @staticmethod
    def get_transcripts(student_id: int):
        transcripts = Transcript.get_by_student(student_id)
        return {"success": True, "transcripts": transcripts}
    
    @staticmethod
    def get_profile(student_id: int):
        user = User.find_by_id(student_id)
        latest_transcript = Transcript.get_latest(student_id)
        return {
            "success": True,
            "profile": user,
            "latest_transcript": latest_transcript
        }

class AdminController:
    @staticmethod
    def upload_document(admin_id: int, file_name: str, file_path: str, document_type: str):
        doc_id = AdminDocument.create(admin_id, file_name, file_path, document_type)
        return {"success": True, "document_id": doc_id}
    
    @staticmethod
    def get_documents():
        documents = AdminDocument.get_all()
        return {"success": True, "documents": documents}
    
    @staticmethod
    def delete_document(doc_id: int):
        doc = AdminDocument.delete(doc_id)
        if doc:
            # Delete file from filesystem
            try:
                if os.path.exists(doc["file_path"]):
                    os.remove(doc["file_path"])
            except Exception as e:
                print(f"Error deleting file: {e}")
            return {"success": True, "message": "Document deleted"}
        return {"success": False, "message": "Document not found"}
    
    @staticmethod
    def get_student_analytics():
        performance = Analytics.get_student_performance()
        depression_stats = Analytics.get_depression_stats()
        return {
            "success": True,
            "student_performance": performance,
            "depression_stats": depression_stats
        }

class ChatController:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                print(f"Successfully extracted {len(text)} characters from PDF: {file_path}")
                return text
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
            return ""
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            text = ""
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
            
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text + " | "
                    text += "\n"
            
            print(f"Successfully extracted {len(text)} characters from DOCX: {file_path}")
            return text
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
            return ""
    
    @staticmethod
    def search_in_text(text: str, query: str) -> str:
        query_lower = query.lower()
        text_lower = text.lower()
        
        query_words = query_lower.split()
        
        sentences = text.split('.')
        relevant_sentences = []
        
        for i, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            match_count = sum(1 for word in query_words if word in sentence_lower)
            
            if match_count > 0:
                start_idx = max(0, i - 2)
                end_idx = min(len(sentences), i + 3)
                context_window = '.'.join(sentences[start_idx:end_idx])
                relevant_sentences.append((match_count, context_window))
        
        relevant_sentences.sort(reverse=True, key=lambda x: x[0])
        
        if relevant_sentences:
            return '\n'.join([sent[1] for sent in relevant_sentences[:5]])
        
        return text[:5000]
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks for better RAG"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    @staticmethod
    def index_documents_to_vector_db():
        """Index all admin documents into vector database with RAG"""
        if not MILVUS_AVAILABLE:
            print("⚠ Milvus unavailable - RAG disabled")
            return False
        
        try:
            # Clear existing vectors first
            print("Clearing old vector index...")
            clear_collection(ADMIN_DOCS_COLLECTION)
            
            documents = AdminDocument.get_all()
            all_chunks = []
            all_metadata = []
            
            print(f"Processing {len(documents)} documents for RAG indexing...")
            
            for doc in documents:
                file_path = doc.get("file_path", "")
                if os.path.exists(file_path):
                    if file_path.endswith('.pdf'):
                        text = ChatController.extract_text_from_pdf(file_path)
                    elif file_path.endswith('.docx'):
                        text = ChatController.extract_text_from_docx(file_path)
                    else:
                        continue
                    
                    if text:
                        chunks = ChatController.chunk_text(text)
                        all_chunks.extend(chunks)
                        
                        for chunk in chunks:
                            all_metadata.append({
                                "file_name": doc.get("file_name"),
                                "document_type": doc.get("document_type"),
                                "doc_id": doc.get("id")
                            })
                        
                        print(f"  → {doc.get('file_name')}: {len(chunks)} chunks")
            
            if all_chunks:
                add_documents(ADMIN_DOCS_COLLECTION, all_chunks, all_metadata)
                print(f"✓ RAG: Indexed {len(all_chunks)} chunks from {len(documents)} documents")
                return True
            else:
                print("⚠ No documents to index")
                return False
        except Exception as e:
            print(f"✗ Error indexing documents: {e}")
            return False
    
    @staticmethod
    def get_document_context(advisor_type: str, user_id: int = None, query: str = "") -> str:
        context_parts = []
        
        if advisor_type == "batch":
            if MILVUS_AVAILABLE and query:
                try:
                    results = search_documents(ADMIN_DOCS_COLLECTION, query, top_k=5)
                    
                    if results:
                        print(f"✓ RAG: Found {len(results)} relevant chunks from vector DB")
                        for idx, result in enumerate(results):
                            metadata = result.get('metadata', '{}')
                            text = result.get('text', '')
                            distance = result.get('distance', 0)
                            context_parts.append(f"[Relevant Section {idx+1} - Similarity: {1/(1+distance):.2f}]\n{text}\n")
                        
                        return "\n\n".join(context_parts)
                except Exception as e:
                    print(f"⚠ RAG search failed, falling back to text search: {e}")
            
            documents = AdminDocument.get_all()
            for doc in documents:
                file_path = doc.get("file_path", "")
                if os.path.exists(file_path):
                    if file_path.endswith('.pdf'):
                        text = ChatController.extract_text_from_pdf(file_path)
                    elif file_path.endswith('.docx'):
                        text = ChatController.extract_text_from_docx(file_path)
                    else:
                        continue
                    
                    if text:
                        if query:
                            relevant_text = ChatController.search_in_text(text, query)
                        else:
                            relevant_text = text[:5000]
                        
                        context_parts.append(f"=== Document: {doc.get('file_name')} ===\n{relevant_text}\n")
        
        elif advisor_type == "warning" and user_id:
            # Search rules from admin documents (RAG)
            if MILVUS_AVAILABLE and query:
                try:
                    rules_results = search_documents(ADMIN_DOCS_COLLECTION, query + " rules regulations", top_k=3)
                    if rules_results:
                        print(f"✓ RAG: Found {len(rules_results)} relevant rule chunks")
                        for idx, result in enumerate(rules_results):
                            text = result.get('text', '')
                            context_parts.append(f"[Rule Section {idx+1}]\n{text}\n")
                except Exception as e:
                    print(f"⚠ RAG rules search failed: {e}")
            
            # Fallback to traditional search
            if not context_parts:
                documents = AdminDocument.get_all()
                for doc in documents:
                    if doc.get("document_type") == "rules":
                        file_path = doc.get("file_path", "")
                        if os.path.exists(file_path):
                            if file_path.endswith('.pdf'):
                                text = ChatController.extract_text_from_pdf(file_path)
                            elif file_path.endswith('.docx'):
                                text = ChatController.extract_text_from_docx(file_path)
                            else:
                                continue
                            
                            if text:
                                if query:
                                    relevant_text = ChatController.search_in_text(text, query)
                                else:
                                    relevant_text = text[:5000]
                                
                                context_parts.append(f"=== Rules & Regulations ===\n{relevant_text}\n")
            
            # Get student's transcript from vector DB (student-specific)
            if MILVUS_AVAILABLE:
                try:
                    transcript_results = search_documents(STUDENT_TRANSCRIPTS_COLLECTION, query, top_k=2, user_id=user_id)
                    if transcript_results:
                        print(f"✓ RAG: Found student {user_id} transcript data")
                        for result in transcript_results:
                            text = result.get('text', '')
                            context_parts.append(f"=== Student Academic Record ===\n{text}\n")
                except Exception as e:
                    print(f"⚠ RAG transcript search failed: {e}")
            
            # Fallback to SQL
            if not any("Transcript" in part or "Academic" in part for part in context_parts):
                transcript = Transcript.get_latest(user_id)
                if transcript:
                    context_parts.append(f"=== Student Transcript ===\nCGPA: {transcript.get('cgpa')}, Semester: {transcript.get('semester')}")
        
        return "\n\n".join(context_parts)
    
    @staticmethod
    def get_chat_history(user_id: int, advisor_type: str):
        history = ChatHistory.get_history(user_id, advisor_type)
        return {"success": True, "history": history}
    
    @staticmethod
    def save_message(user_id: int, advisor_type: str, message: str, role: str):
        ChatHistory.add_message(user_id, advisor_type, message, role)
        return {"success": True}
    
    @staticmethod
    def generate_response(user_id: int, advisor_type: str, message: str, context: str = ""):
        system_prompts = {
            "batch": """You are an AI Batch Advisor at a university. Your role is to provide career counseling, 
            internship guidance, and answer questions about the university prospectus and student handbook.
            
            CRITICAL INSTRUCTIONS:
            1. You have been provided with ACTUAL university documents in the context below
            2. Search through the entire context carefully for relevant information
            3. Answer questions using ONLY the information found in the provided documents
            4. Quote specific sections when relevant (e.g., "According to the Student Handbook...")
            5. If asked about dress code, fine policies, scholarships, rules, etc., look for keywords in the context
            6. If the information is NOT found in any of the documents provided, clearly state: "I could not find this information in the available university documents. Please contact the administration office for specific details."
            7. Be thorough in searching - the answer might be anywhere in the document context
            8. Do NOT make assumptions or provide generic university information
            9. Do NOT invent policies, rules, or numbers that are not in the documents
            
            Be professional, helpful, and accurate.""",
            
            "psychiatrist": """You are an AI Psychiatrist providing therapeutic support to university students. 
            Your role is to listen empathetically, provide mental health guidance, and offer appropriate support.
            
            IMPORTANT: You have access to the student's previous mental health assessments and conversations in the context below.
            - Reference previous conversations to show continuity of care
            - Note patterns in the student's mental health over time
            - Build rapport by remembering what they've shared before
            - Track progress or concerns across sessions
            
            Be compassionate, non-judgmental, and encourage students to seek professional help when needed. 
            Reference university wellness resources when appropriate.""",
            
            "warning": """You are an AI Warning Advisor helping students who are on academic warning. 
            Your role is to provide guidance on course selection, workload management, and academic improvement 
            strategies based on university rules and regulations and the student's academic transcript. 
            IMPORTANT: Use ONLY the information from the context (rules, regulations, and student transcript) provided below.
            Be supportive but firm in helping students understand restrictions and opportunities for improvement.
            If information is not available in the context, say so clearly."""
        }
        
        system_prompt = system_prompts.get(advisor_type, "You are a helpful AI assistant.")
        
        document_context = ChatController.get_document_context(advisor_type, user_id, message)
        
        # Add mental health context for psychiatrist
        if advisor_type == "psychiatrist":
            mental_health_context = PsychiatristController.get_student_mental_health_context(user_id, message)
            if mental_health_context:
                document_context = f"{mental_health_context}\n\n{document_context}" if document_context else mental_health_context
        
        print(f"\n=== Chat Debug Info ===")
        print(f"Advisor Type: {advisor_type}")
        print(f"User Query: {message}")
        print(f"Context Length: {len(document_context)} characters")
        print(f"Context Preview: {document_context[:500]}...")
        print(f"======================\n")
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        if document_context:
            messages.append({"role": "system", "content": f"University Documents Context:\n{document_context}"})
        else:
            print("WARNING: No document context available!")
        
        if context:
            messages.append({"role": "system", "content": f"Additional Context:\n{context}"})
        
        history = ChatHistory.get_history(user_id, advisor_type, limit=10)
        for msg in history[-6:]:
            messages.append({"role": msg["role"], "content": msg["message"]})
        
        messages.append({"role": "user", "content": message})
        
        try:
            completion = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.7,
                max_completion_tokens=1024,
                top_p=1,
                stream=False
            )
            
            response = completion.choices[0].message.content
            
            ChatHistory.add_message(user_id, advisor_type, message, "user")
            ChatHistory.add_message(user_id, advisor_type, response, "assistant")
            
            return {"success": True, "response": response}
        except Exception as e:
            return {"success": False, "message": f"Error generating response: {str(e)}"}

class PsychiatristController:
    @staticmethod
    def classify_message(student_id: int, message: str):
        try:
            classifier = get_classifier()
            result = classifier.classify(message)
            
            PsychiatristClassification.create(
                student_id,
                message,
                result["classification"],
                result["confidence"]
            )
            
            # Store conversation in vector DB for student-specific context
            if MILVUS_AVAILABLE:
                try:
                    chat_text = f"Student Message: {message}\nClassification: {result['classification']}\nConfidence: {result['confidence']:.2f}"
                    add_documents(
                        PSYCHIATRIST_CHAT_COLLECTION,
                        [chat_text],
                        metadata_list=[{
                            "student_id": student_id,
                            "classification": result['classification'],
                            "confidence": result['confidence']
                        }],
                        user_ids=[student_id]
                    )
                    print(f"✓ Stored psychiatrist conversation for student {student_id} in vector DB")
                except Exception as e:
                    print(f"⚠ Failed to store psychiatrist conversation: {e}")
            
            return {"success": True, "classification": result}
        except Exception as e:
            return {"success": False, "message": f"Classification error: {str(e)}"}
    
    @staticmethod
    def get_student_classifications(student_id: int):
        classifications = PsychiatristClassification.get_by_student(student_id)
        return {"success": True, "classifications": classifications}
    
    @staticmethod
    def get_student_mental_health_context(student_id: int, query: str = "") -> str:
        """Get student's mental health history from vector DB"""
        if not MILVUS_AVAILABLE:
            return ""
        
        try:
            results = search_documents(PSYCHIATRIST_CHAT_COLLECTION, query or "mental health history", top_k=5, user_id=student_id)
            if results:
                print(f"✓ RAG: Found {len(results)} mental health records for student {student_id}")
                context_parts = []
                for idx, result in enumerate(results):
                    text = result.get('text', '')
                    context_parts.append(f"[Previous Assessment {idx+1}]\n{text}\n")
                return "\n\n".join(context_parts)
        except Exception as e:
            print(f"⚠ Failed to retrieve mental health context: {e}")
        
        return ""
