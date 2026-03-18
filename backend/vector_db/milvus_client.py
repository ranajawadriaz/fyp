import os
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility, MilvusClient
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict
import hashlib

# Use Milvus Lite (local file-based, no Docker needed)
MILVUS_DB_FILE = "./milvus_lite.db"

# Initialize embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
EMBEDDING_DIM = 384

def connect_to_milvus():
    try:
        # Milvus Lite uses local file connection
        connections.connect(
            alias="default",
            uri=MILVUS_DB_FILE
        )
        print("✓ Connected to Milvus Lite (local database)")
        return True
    except Exception as e:
        print(f"Failed to connect to Milvus Lite: {e}")
        return False

def create_collection(collection_name: str, include_user_id: bool = False):
    if utility.has_collection(collection_name):
        print(f"Collection {collection_name} already exists")
        return Collection(collection_name)
    
    fields = [
        FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=100, is_primary=True),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM),
        FieldSchema(name="metadata", dtype=DataType.VARCHAR, max_length=1000)
    ]
    
    # Add user_id field for student-specific collections
    if include_user_id:
        fields.append(FieldSchema(name="user_id", dtype=DataType.INT64))
    
    schema = CollectionSchema(fields=fields, description=f"{collection_name} collection")
    collection = Collection(name=collection_name, schema=schema)
    
    index_params = {
        "metric_type": "L2",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 128}
    }
    collection.create_index(field_name="embedding", index_params=index_params)
    
    print(f"Collection {collection_name} created successfully")
    return collection

def generate_text_id(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()

def embed_text(text: str) -> List[float]:
    embedding = embedding_model.encode(text)
    return embedding.tolist()

def add_documents(collection_name: str, texts: List[str], metadata_list: List[Dict] = None, user_ids: List[int] = None):
    try:
        connect_to_milvus()  # Ensure connection before operations
        include_user_id = user_ids is not None
        
        if not utility.has_collection(collection_name):
            create_collection(collection_name, include_user_id=include_user_id)
        
        collection = Collection(collection_name)
        
        if metadata_list is None:
            metadata_list = [{"source": "unknown"} for _ in texts]
        
        import time
        ids = [generate_text_id(text + str(i) + str(time.time())) for i, text in enumerate(texts)]
        embeddings = [embed_text(text) for text in texts]
        metadata_strs = [str(meta) for meta in metadata_list]
        
        data = [
            ids,
            texts,
            embeddings,
            metadata_strs
        ]
        
        # Add user_ids if provided (for student-specific data)
        if user_ids:
            data.append(user_ids)
        
        collection.insert(data)
        collection.load()
        
        print(f"Added {len(texts)} documents to {collection_name}")
        return len(texts)
    except Exception as e:
        print(f"Error adding documents: {e}")
        return 0

def search_documents(collection_name: str, query: str, top_k: int = 5, user_id: int = None) -> List[Dict]:
    try:
        connect_to_milvus()  # Ensure connection before operations
        collection = Collection(collection_name)
        collection.load()
        
        query_embedding = embed_text(query)
        
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        
        # Build filter expression for user-specific search
        expr = None
        output_fields = ["text", "metadata"]
        
        if user_id is not None:
            expr = f"user_id == {user_id}"
            output_fields.append("user_id")
        
        results = collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=output_fields,
            expr=expr
        )
        
        documents = []
        for hits in results:
            for hit in hits:
                documents.append({
                    "text": hit.entity.get('text'),
                    "metadata": hit.entity.get('metadata'),
                    "distance": hit.distance,
                    "user_id": hit.entity.get('user_id') if user_id is not None else None
                })
        
        return documents
    except Exception as e:
        print(f"Search error: {e}")
        return []

def delete_collection(collection_name: str):
    if utility.has_collection(collection_name):
        utility.drop_collection(collection_name)
        print(f"Collection {collection_name} deleted")
        return True
    return False

def clear_collection(collection_name: str, user_id: int = None):
    """Clear entire collection or just one user's data"""
    try:
        connect_to_milvus()  # Ensure connection before operations
        
        if utility.has_collection(collection_name):
            if user_id is not None:
                # Delete only specific user's data
                try:
                    collection = Collection(collection_name)
                    collection.load()
                    expr = f"user_id == {user_id}"
                    collection.delete(expr)
                    print(f"Cleared user {user_id} data from {collection_name}")
                    return True
                except Exception as e:
                    print(f"Error clearing user data: {e}")
                    return False
            else:
                # Clear entire collection
                collection = Collection(collection_name)
                collection.drop()
                create_collection(collection_name, include_user_id=(collection_name in [STUDENT_TRANSCRIPTS_COLLECTION, PSYCHIATRIST_CHAT_COLLECTION]))
                print(f"Collection {collection_name} cleared")
                return True
        return False
    except Exception as e:
        print(f"Error in clear_collection: {e}")
        return False

# Collection names
ADMIN_DOCS_COLLECTION = "admin_documents"  # Shared across all students
STUDENT_TRANSCRIPTS_COLLECTION = "student_transcripts"  # Per-student isolation
PSYCHIATRIST_CHAT_COLLECTION = "psychiatrist_chats"  # Per-student isolation
INTERNSHIPS_COLLECTION = "internships_data"  # Shared

def init_collections():
    try:
        connect_to_milvus()
        create_collection(ADMIN_DOCS_COLLECTION, include_user_id=False)  # No user isolation
        create_collection(STUDENT_TRANSCRIPTS_COLLECTION, include_user_id=True)  # User-specific
        create_collection(PSYCHIATRIST_CHAT_COLLECTION, include_user_id=True)  # User-specific
        create_collection(INTERNSHIPS_COLLECTION, include_user_id=False)  # Shared
        print("All collections initialized")
    except Exception as e:
        print(f"Error initializing collections: {e}")
