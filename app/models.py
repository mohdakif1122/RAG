import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

DATA_PATH = Path("/Users/mohdakif/Desktop/RAG_agent-main/Data/Collection")

CHROMA_PATH = Path("/Users/mohdakif/Desktop/RAG_agent-main/Data/chroma_db")

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

GROQ_MODEL_NAME = "llama-3.3-70b-versatile"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    print("Warning: GROQ_API_KEY not found.")