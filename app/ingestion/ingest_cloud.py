import os
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import GoogleDriveLoader
from langchain_community.document_loaders import UnstructuredFileLoader
from app.vectorstore.store import save_to_chroma

from ingest_local import split_Documents

from langchain_google_community import GoogleDriveLoader 
from langchain_community.document_loaders import S3DirectoryLoader

CREDENTIALS_PATH = Path("credentials.json")
GOOGLE_FOLDER_ID = "1fXUYxDkvFQbgvE5Cj3Z3XjwMOWG-WnWO"


def load_google_drive():

    print(f"\n Connecting to Google Drive (Folder: {GOOGLE_FOLDER_ID})")

    if not CREDENTIALS_PATH.exists():
        print(f"Error: 'credentials.json' not found in {os.getcwd()}")
        return []
    
    try:
        loader = GoogleDriveLoader(

            folder_id=GOOGLE_FOLDER_ID,
            service_account_key=str(CREDENTIALS_PATH),
            recursive=False,        #if subfolders True
            file_loader_cls=UnstructuredFileLoader,
            file_loader_kwargs={"mode": "elements"}
        )
        
        print("...* Authenticating and fetching files (this may take a moment)...")

        docs = loader.load()
        
        for doc in docs:
            original_source = doc.metadata.get("source", "Unknown")

            doc.metadata.update({
                "source": f"G-Drive: {doc.metadata.get('title', original_source)}",
                "type": "CLOUD_DOC"
            })
            
        print(f"Loaded {len(docs)} documents from Google Drive.")
        return docs

    except Exception as e:
        print(f"Google Drive Error: {e}")
        return []

def split_cloud_docs(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    return text_splitter.split_documents(documents)

def ingest_cloud_data():
    raw_docs = load_google_drive()

    if not raw_docs:
        print("No cloud documents found.")
        return []

    print(f"Loading {len(raw_docs)} cloud documents...")
    chunks = split_cloud_docs(raw_docs)

    print(f"split cloud data into {len(chunks)} text chunks.")

    save_to_chroma(chunks)
    
    return chunks