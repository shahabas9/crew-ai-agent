import os
import pickle
from googleapiclient.discovery import build
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

class GoogleDocsManager:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/documents', 
                      'https://www.googleapis.com/auth/drive']
        self.creds = self.authenticate()
        self.docs_service = build('docs', 'v1', credentials=self.creds)
        self.drive_service = build('drive', 'v3', credentials=self.creds)
        
    def authenticate(self):
        """Authenticate with Google Docs API"""
        creds = None
        
        # Try to load existing credentials
        if os.path.exists('config/token.pickle'):
            with open('config/token.pickle', 'rb') as token:
                creds = pickle.load(token)
                
        # If no valid credentials, do OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                # Use OAuth flow
                flow = InstalledAppFlow.from_client_secrets_file(
                    'config/client_secret.json', self.SCOPES)
                creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open('config/token.pickle', 'wb') as token:
                    pickle.dump(creds, token)
                    
        return creds
    
    def create_document(self, title, content, folder_id=None):
        """Create a new Google Doc with content"""
        # Create file metadata
        file_metadata = {
            'name': title,
            'mimeType': 'application/vnd.google-apps.document'
        }
        
        if folder_id:
            file_metadata['parents'] = [folder_id]
            
        # Create the document
        document = self.drive_service.files().create(body=file_metadata).execute()
        document_id = document.get('id')
        
        # Insert content into the document
        requests = [
            {
                'insertText': {
                    'location': {
                        'index': 1
                    },
                    'text': content
                }
            }
        ]
        
        result = self.docs_service.documents().batchUpdate(
            documentId=document_id, body={'requests': requests}).execute()
        
        print(f"Created Google Doc: https://docs.google.com/document/d/{document_id}/edit")
        return document_id