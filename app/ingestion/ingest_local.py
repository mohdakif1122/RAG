from langchain_community.document_loaders import PyMuPDFLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders import UnstructuredPowerPointLoader
from langchain_community.document_loaders import TextLoader

from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.models import DATA_PATH
from app.vectorstore.store import save_to_chroma

def clean_metadata(doc):
    for key, value in doc.metadata.items():
        if isinstance(value, list):
            doc.metadata[key] = ", ".join(map(str, value))
    return doc

def Load_Documents(source_dir=DATA_PATH):
    documents = []
    
    data_path_obj = Path(source_dir)
    
    if not data_path_obj.exists():
        print(f"Error: Directory {DATA_PATH} does not exist.")
        return []
    
    for file_path in data_path_obj.iterdir():

        if not file_path.is_file() or file_path.name.startswith("."):
            continue

        loader = None
        doc_type = "UNKNOWN"

        try:
            if file_path.suffix == ".pdf":
                print(f"Loading: {file_path.name}")
                loader = PyMuPDFLoader(str(file_path))
                doc_type = "PDF"

            elif file_path.suffix == ".docx":
                print(f"Loading: {file_path.name}")
                loader = Docx2txtLoader(str(file_path))
                doc_type = "WORD"
            
            elif file_path.suffix == ".pptx":
                print(f"Loading: {file_path.name}")
                loader = UnstructuredPowerPointLoader(str(file_path)) 
                doc_type = "PPTX"

            elif file_path.suffix == ".txt":
                print (f"Loading: {file_path.name}")
                loader = TextLoader(str(file_path))
                doc_type = "TEXT"
            
            else:
                continue

            loaded_docs = loader.load()

            for doc in loaded_docs:
                doc.metadata.update ({
                    "source": file_path.name,
                    "type": doc_type
                })
                clean_metadata(doc)

            documents.extend(loaded_docs)

        except Exception as e:
            print(f"Failed to load {file_path.name}: {e}")
                
    return documents

def split_Documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = 1000,
        chunk_overlap = 200
    )
    return text_splitter.split_documents(documents)

def ingest_local_data():

    data_path_obj = Path(DATA_PATH)
    file_list = [f for f in data_path_obj.iterdir() if f.is_file() and not f.name.startswith(".")]
    file_count = len(file_list)

    raw_docs = Load_Documents()

    if not raw_docs:
        print("No documents found.")
        return []
    
    print(f"Physical Files Foundin local storage: {file_count}")
    print(f"Total Elements Extracted: {len(raw_docs)} from collections")

    chunks = split_Documents(raw_docs)
    print(f"Split Collections into {len(chunks)} text chunks.")
    
    save_to_chroma(chunks)
    return chunks

# if __name__ == "__main__":
#     ingest_local_data()