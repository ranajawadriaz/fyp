import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

# Initialize ChromaDB client (persistent local database)
CHROMA_DB_PATH = "./chroma_db"
client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

# Initialize embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Collection names
ADMIN_DOCS_COLLECTION = "admin_documents"
STUDENT_TRANSCRIPTS_COLLECTION = "student_transcripts"
PSYCHIATRIST_CHAT_COLLECTION = "psychiatrist_chats"

def get_or_create_collection(collection_name: str):
    """Get existing collection or create new one"""
    try:
        collection = client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        return collection
    except Exception as e:
        print(f"Error creating collection: {e}")
        return None

def add_documents(collection_name: str, texts: List[str], metadata_list: List[Dict] = None, user_ids: List[int] = None):
    """Add documents to ChromaDB collection"""
    try:
        collection = get_or_create_collection(collection_name)
        if not collection:
            return 0
        
        if metadata_list is None:
            metadata_list = [{"source": "unknown"} for _ in texts]
        
        # Add user_id to metadata if provided
        if user_ids:
            for i, meta in enumerate(metadata_list):
                meta["user_id"] = user_ids[i]
        
        # Generate embeddings
        embeddings = [embedding_model.encode(text).tolist() for text in texts]
        
        # Generate IDs
        import time
        ids = [f"{collection_name}_{i}_{time.time()}" for i in range(len(texts))]
        
        # Add to collection
        collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadata_list,
            ids=ids
        )
        
        print(f"✓ Added {len(texts)} documents to {collection_name}")
        return len(texts)
    except Exception as e:
        print(f"Error adding documents: {e}")
        return 0

def search_documents(collection_name: str, query: str, top_k: int = 5, user_id: int = None) -> List[Dict]:
    """Search documents in ChromaDB collection"""
    try:
        collection = get_or_create_collection(collection_name)
        if not collection:
            return []
        
        # Generate query embedding
        query_embedding = embedding_model.encode(query).tolist()
        
        # Build filter for user-specific search
        where_filter = None
        if user_id is not None:
            where_filter = {"user_id": user_id}
        
        # Search
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter
        )
        
        # Format results
        documents = []
        if results and results['documents'] and len(results['documents']) > 0:
            for i in range(len(results['documents'][0])):
                documents.append({
                    "text": results['documents'][0][i],
                    "metadata": str(results['metadatas'][0][i]) if results['metadatas'] else "{}",
                    "distance": results['distances'][0][i] if results['distances'] else 0,
                    "user_id": results['metadatas'][0][i].get('user_id') if results['metadatas'] else None
                })
        
        return documents
    except Exception as e:
        print(f"Search error: {e}")
        return []

def clear_collection(collection_name: str, user_id: int = None):
    """Clear entire collection or just one user's data"""
    try:
        collection = get_or_create_collection(collection_name)
        if not collection:
            return False
        
        if user_id is not None:
            # Delete only specific user's data
            try:
                results = collection.get(where={"user_id": user_id})
                if results and results['ids']:
                    collection.delete(ids=results['ids'])
                print(f"Cleared user {user_id} data from {collection_name}")
                return True
            except Exception as e:
                print(f"Error clearing user data: {e}")
                return False
        else:
            # Clear entire collection
            client.delete_collection(collection_name)
            get_or_create_collection(collection_name)
            print(f"✓ Collection {collection_name} cleared")
            return True
    except Exception as e:
        print(f"Error in clear_collection: {e}")
        return False

def init_collections():
    """Initialize all collections"""
    try:
        get_or_create_collection(ADMIN_DOCS_COLLECTION)
        get_or_create_collection(STUDENT_TRANSCRIPTS_COLLECTION)
        get_or_create_collection(PSYCHIATRIST_CHAT_COLLECTION)
        print("✓ ChromaDB collections initialized")
    except Exception as e:
        print(f"Error initializing collections: {e}")

# Test connection on import
try:
    init_collections()
    print("✓ ChromaDB vector database ready")
except Exception as e:
    print(f"ChromaDB initialization error: {e}")
