import io
import shutil
from pathlib import Path
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from app.ingestion.ingest_local import Load_Documents, split_Documents
from app.vectorstore.store import save_to_chroma

CREDENTIALS_PATH = Path("credentials.json")
GOOGLE_FOLDER_ID = "1fXUYxDkvFQbgvE5Cj3Z3XjwMOWG-WnWO"
TEMP_DOWNLOAD_DIR = Path("temp_drive_downloads")

def download_files_from_drive():
    print(f"\n--- Connecting to Google Drive (Folder: {GOOGLE_FOLDER_ID}) ---")
    
    if not CREDENTIALS_PATH.exists():
        print(f" Error: 'credentials.json' not found.")
        return False

    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_PATH, scopes=['https://www.googleapis.com/auth/drive']
    )
    service = build('drive', 'v3', credentials=creds)

    if not TEMP_DOWNLOAD_DIR.exists():
        TEMP_DOWNLOAD_DIR.mkdir()

    results = service.files().list(
        q=f"'{GOOGLE_FOLDER_ID}' in parents and trashed=false",
        fields="files(id, name, mimeType)"
    ).execute()
    items = results.get('files', [])

    if not items:
        print(" No files found in Drive folder.")
        return False

    print(f"Found {len(items)} files. Downloading to temp folder...")

    for item in items:
        file_id = item['id']
        file_name = item['name']
        mime_type = item['mimeType']
        
        if "application/vnd.google-apps" in mime_type:
            continue

        request = service.files().get_media(fileId=file_id)
        file_path = TEMP_DOWNLOAD_DIR / file_name
        
        with io.FileIO(file_path, 'wb') as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while done is False:
                status, done = downloader.next_chunk()
        
        print(f"    Downloaded: {file_name}")

    return True

def ingest_cloud_data():
    
    has_files = download_files_from_drive()
    
    if not has_files:
        if TEMP_DOWNLOAD_DIR.exists():
            shutil.rmtree(TEMP_DOWNLOAD_DIR)
        return []

    print("Processing downloaded files...")
    raw_docs = Load_Documents(source_dir=TEMP_DOWNLOAD_DIR)

    for doc in raw_docs:
        doc.metadata["source"] = f"G-Drive: {doc.metadata['source']}"
        doc.metadata["type"] = "CLOUD_DOC"

    if TEMP_DOWNLOAD_DIR.exists():
        shutil.rmtree(TEMP_DOWNLOAD_DIR)
        print("Cleaned up temporary files.")

    if not raw_docs:
        return []

    chunks = split_Documents(raw_docs)
    print(f"Saving {len(chunks)} chunks from Cloud...")
    
    save_to_chroma(chunks)
    
    return chunks