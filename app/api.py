from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import traceback
from app.retriever.query import query_rag
from app.ingestion.ingest_local import ingest_local_data
from app.ingestion.ingest_cloud2 import ingest_cloud_data

app = FastAPI()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    usage: Dict[str, Any]

class IngestResponse(BaseModel):
    message: str
    chunks_count: int

@app.get("/")
def read_root():
    return {"Welcome to the RAG API "}

@app.post("/chat", response_model=QueryResponse)
def chat_endpoint(request: QueryRequest):

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query text cannot be empty")

    try:
        result = query_rag(request.query)
        return result
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

from update_db import start

@app.post("/ingest")
def ingest_endpoint():
    try:
        chunks = start()

        return {
            "message": "Ingestion complete",
            "chunks_count": len(chunks)
        }

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))