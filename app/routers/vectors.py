import os
from fastapi import APIRouter, HTTPException
from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Filter, FieldCondition, MatchValue
from typing import List
from pydantic import BaseModel
from dotenv import load_dotenv
import uuid

# Load credentials from .env
load_dotenv()

router = APIRouter(
    prefix="/vectors",
    tags=["vectors"],
    responses={404: {"description": "Not found"}},
)

# Initialize FastEmbed model (now using cached model)
model = TextEmbedding()

# Initialize Qdrant client
api_key = os.getenv("QDRANT_API_KEY")
qdrant_client = QdrantClient(
    url=os.getenv("QDRANT_HOST"),
    api_key=api_key if api_key else None,
)

class EmbeddingRequest(BaseModel):
    text: List[str]

class Document(BaseModel):
    text: str
    metadata: dict = {}

class SearchRequest(BaseModel):
    query: str
    limit: int = 5

# Collection name for our documents
COLLECTION_NAME = "documents"

# Initialize collection on startup
def init_collection():
    """Create collection if it doesn't exist"""
    try:
        collections = qdrant_client.get_collections().collections
        collection_names = [c.name for c in collections]
        
        if COLLECTION_NAME not in collection_names:
            qdrant_client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config={
                    "size": 384,  # BAAI/bge-small-en-v1.5 produces 384-dim vectors
                    "distance": "Cosine"
                }
            )
            print(f"✅ Created collection: {COLLECTION_NAME}")
        else:
            print(f"✅ Collection already exists: {COLLECTION_NAME}")
    except Exception as e:
        print(f"⚠️  Error initializing collection: {e}")

# Initialize collection when module loads
init_collection()

@router.get("/health")
async def check_qdrant_connection():
    try:
        collections = qdrant_client.get_collections()
        return {
            "status": "connected",
            "host": os.getenv("QDRANT_HOST"),
            "collections_count": len(collections.collections)
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.get("/")
async def get_vectors():
    return {"message": "FastEmbed is ready!", "model": model.model_name}

@router.post("/embed")
async def create_embeddings(request: EmbeddingRequest):
    # Generate embeddings using the cached model
    embeddings_generator = model.embed(request.text)
    
    # Convert generator to a list of lists (floats)
    results = [embedding.tolist() for embedding in embeddings_generator]
    
    return {
        "model": model.model_name,
        "embeddings": results,
        "count": len(results)
    }

# CRUD Operations for Documents

@router.post("/documents", status_code=201)
async def create_document(document: Document):
    """Create a new document with embedding"""
    try:
        # Generate unique ID
        doc_id = str(uuid.uuid4())
        
        # Generate embedding for the text
        embedding_generator = model.embed([document.text])
        embedding = next(embedding_generator).tolist()
        
        # Create point for Qdrant
        point = PointStruct(
            id=doc_id,
            vector=embedding,
            payload={
                "text": document.text,
                "metadata": document.metadata
            }
        )
        
        # Upsert to Qdrant
        qdrant_client.upsert(
            collection_name=COLLECTION_NAME,
            points=[point]
        )
        
        return {
            "id": doc_id,
            "text": document.text,
            "metadata": document.metadata,
            "message": "Document created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    """Retrieve a document by ID"""
    try:
        result = qdrant_client.retrieve(
            collection_name=COLLECTION_NAME,
            ids=[doc_id]
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Document not found")
        
        point = result[0]
        return {
            "id": point.id,
            "text": point.payload.get("text"),
            "metadata": point.payload.get("metadata", {})
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def list_documents(limit: int = 10, offset: int = 0):
    """List all documents"""
    try:
        result = qdrant_client.scroll(
            collection_name=COLLECTION_NAME,
            limit=limit,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )
        
        documents = []
        for point in result[0]:
            documents.append({
                "id": point.id,
                "text": point.payload.get("text"),
                "metadata": point.payload.get("metadata", {})
            })
        
        return {
            "documents": documents,
            "count": len(documents)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/documents/{doc_id}")
async def update_document(doc_id: str, document: Document):
    """Update an existing document"""
    try:
        # Check if document exists
        existing = qdrant_client.retrieve(
            collection_name=COLLECTION_NAME,
            ids=[doc_id]
        )
        
        if not existing:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Generate new embedding
        embedding_generator = model.embed([document.text])
        embedding = next(embedding_generator).tolist()
        
        # Update point
        point = PointStruct(
            id=doc_id,
            vector=embedding,
            payload={
                "text": document.text,
                "metadata": document.metadata
            }
        )
        
        qdrant_client.upsert(
            collection_name=COLLECTION_NAME,
            points=[point]
        )
        
        return {
            "id": doc_id,
            "text": document.text,
            "metadata": document.metadata,
            "message": "Document updated successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document"""
    try:
        # Check if document exists
        existing = qdrant_client.retrieve(
            collection_name=COLLECTION_NAME,
            ids=[doc_id]
        )
        
        if not existing:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from Qdrant
        qdrant_client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=[doc_id]
        )
        
        return {"message": "Document deleted successfully", "id": doc_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
async def search_documents(search_request: SearchRequest):
    """Semantic search for similar documents"""
    try:
        # Generate embedding for the query
        query_embedding_generator = model.embed([search_request.query])
        query_embedding = next(query_embedding_generator).tolist()
        
        # Search in Qdrant using query_points
        search_result = qdrant_client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding,
            limit=search_request.limit
        )
        
        results = []
        for hit in search_result.points:
            results.append({
                "id": hit.id,
                "text": hit.payload.get("text"),
                "metadata": hit.payload.get("metadata", {}),
                "score": hit.score
            })
        
        return {
            "query": search_request.query,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))