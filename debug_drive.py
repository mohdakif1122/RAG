from google.oauth2 import service_account
from googleapiclient.discovery import build

SERVICE_ACCOUNT_FILE = 'credentials.json'
FOLDER_ID = "1fXUYxDkvFQbgvE5Cj3Z3XjwMOWG-WnWO"

def debug_drive():
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=['https://www.googleapis.com/auth/drive']
    )
    service = build('drive', 'v3', credentials=creds)

    print(f" Robot is looking inside folder: {FOLDER_ID}")
    
    query = f"'{FOLDER_ID}' in parents"
    results = service.files().list(q=query, pageSize=10, fields="nextPageToken, files(id, name, mimeType)").execute()
    items = results.get('files', [])

    if not items:
        print(" Robot sees NOTHING. The folder appears empty to the robot.")
        print("   -> Double check that you shared the folder with the correct email.")
        print("   -> Try un-sharing and re-sharing.")
    else:
        print("Robot found these files:")
        for item in items:
            print(f"   - Found: {item['name']} (Type: {item['mimeType']})")

if __name__ == '__main__':
    debug_drive()