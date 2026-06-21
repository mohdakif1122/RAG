import shutil
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.models import EMBEDDING_MODEL_NAME , CHROMA_PATH

def get_embedding():
    embeddings = HuggingFaceEmbeddings(model_name = EMBEDDING_MODEL_NAME)
    return embeddings

def save_to_chroma(chunks):

    if CHROMA_PATH.exists():
        shutil.rmtree(CHROMA_PATH)

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    db = Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding(),
        persist_directory=str(CHROMA_PATH)
    )