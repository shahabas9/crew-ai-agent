from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# OAuth 2.0 flow for user authentication
SCOPES = ["https://www.googleapis.com/auth/drive", "https://www.googleapis.com/auth/documents"]

flow = InstalledAppFlow.from_client_secrets_file(
    "config/client_secret.json", SCOPES
)
creds = flow.run_local_server(port=0)

drive_service = build("drive", "v3", credentials=creds)

# Use your shared folder ID
FOLDER_ID = "1r33GlW-SeExj9eHjVRS9zC1-ZCG92U3U"

file_metadata = {
    "name": "AI Blog Test",
    "mimeType": "application/vnd.google-apps.document",
    "parents": [FOLDER_ID]  # 👈 very important!
}

# Add this to check your storage quota
about = drive_service.about().get(fields="storageQuota").execute()
print("Storage quota:", about.get('storageQuota'))

file = drive_service.files().create(body=file_metadata).execute()
print("Created file:", file.get("id"))
