from app.ingestion.ingest_local import Load_Documents, split_Documents,ingest_local_data
from app.ingestion.ingest_cloud2 import ingest_cloud_data
from app.ingestion.ingest_cloud2 import download_files_from_drive, TEMP_DOWNLOAD_DIR
from app.vectorstore.store import save_to_chroma
import shutil

def start():
    print("Starting Knowledge Update...")
    all_raw_docs = []

    print("\n--- Phase 1: Local Files ---")

    local_docs = Load_Documents()
    all_raw_docs.extend(local_docs)

    print(f"Collected {len(local_docs)} local document elements")

    print("\n--- Phase 2: Cloud Data ---")

    if download_files_from_drive():
        cloud_docs = Load_Documents(source_dir=TEMP_DOWNLOAD_DIR)

        for doc in cloud_docs:
            doc.metadata["source"] = f"G-Drive: {doc.metadata.get('source', 'Unknown')}"
            doc.metadata["type"] = "CLOUD_DOC"

        all_raw_docs.extend(cloud_docs)

        if TEMP_DOWNLOAD_DIR.exists():
            shutil.rmtree(TEMP_DOWNLOAD_DIR)

    if all_raw_docs:
        chunks = split_Documents(all_raw_docs)
        save_to_chroma(chunks)
        return chunks

    return []

if __name__ == "__main__":
    start()