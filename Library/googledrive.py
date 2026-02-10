import pickle
import os
import re
import io
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.http import MediaIoBaseDownload
import requests
from tqdm import tqdm
import time
from googleapiclient.http import MediaFileUpload

"""
To use this script, you need to have the following:
1. A Google Cloud project with the Drive API enabled.
2. A credentials.json file downloaded from the Google Cloud Console.
3. The required libraries installed (google-auth, google-auth-oauthlib, google-api-python-client, requests, tqdm). You can install them using pip.
"""
class google_drive:
    # If modifying these scopes, delete the file token.pickle.
    SCOPES = ['https://www.googleapis.com/auth/drive.metadata',
            'https://www.googleapis.com/auth/drive',
            'https://www.googleapis.com/auth/drive.file'
            ]

    def download_file_from_google_drive(self, id, destination):
        def get_confirm_token(response):
            for key, value in response.cookies.items():
                if key.startswith('download_warning'):
                    return value
            return None

        def save_response_content(response, destination):
            CHUNK_SIZE = 32768
            file_size = int(response.headers.get("Content-Length", 0))
            content_disposition = response.headers.get("content-disposition")
            filename = re.findall("filename=\"(.+)\"", content_disposition)[0]
            print("[+] File size:", file_size)
            print("[+] File name:", filename)
            progress = tqdm(response.iter_content(CHUNK_SIZE), f"Downloading {filename}", total=file_size, unit="Byte", unit_scale=True, unit_divisor=1024)
            with open(destination, "wb") as f:
                for chunk in progress:
                    if chunk: 
                        f.write(chunk)
                        progress.update(len(chunk))
            progress.close()

        URL = "https://docs.google.com/uc?export=download"
        session = requests.Session()
        response = session.get(URL, params = {'id': id}, stream=True)
        print("[+] Downloading", response.url)
        token = get_confirm_token(response)
        if token:
            params = {'id': id, 'confirm':token}
            response = session.get(URL, params=params, stream=True)
        save_response_content(response, destination)  

    def download(self, destination, filename, folder_name):
        service = self.get_gdrive_service()
        
        folder_id = self.search(service, query=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' ")[0][0]
        search_result = self.search(service, query=f"name='{filename}' and '{folder_id}' in parents and trashed=false")
        file_id = search_result[0][0]
        service.permissions().create(body={"role": "reader", "type": "anyone"}, fileId=file_id).execute()
        self.download_file_from_google_drive(file_id, destination)

    def get_gdrive_service(self):
        creds = None
        token_file = 'token.pickle'
        
        # Try to load existing credentials
        if os.path.exists(token_file):
            try:
                with open(token_file, 'rb') as token:
                    creds = pickle.load(token)
            except Exception as e:
                print(f"Warning: Could not load token file: {e}")
                print("Deleting corrupted token file...")
                os.remove(token_file)
                creds = None
        
        # Check if credentials are valid
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    print("Refreshing expired token...")
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Error refreshing token: {e}")
                    print("Token refresh failed. Deleting token and re-authenticating...")
                    if os.path.exists(token_file):
                        os.remove(token_file)
                    creds = None
            
            # If we still don't have valid creds, get new ones
            if not creds or not creds.valid:
                print("\n" + "="*80)
                print("GOOGLE DRIVE AUTHENTICATION REQUIRED")
                print("="*80)
                print("A browser window will open for you to sign in.")
                print("Please grant the requested permissions.")
                print("="*80 + "\n")
                
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'Library\\googledrivecredentials.json', self.SCOPES)
                    creds = flow.run_local_server(port=0)
                    print("\n✓ Authentication successful!")
                except FileNotFoundError:
                    raise FileNotFoundError(
                        "Google Drive credentials file not found at 'Library\\googledrivecredentials.json'. "
                        "Please ensure this file exists."
                    )
                except Exception as e:
                    raise Exception(f"Authentication failed: {e}")
            
            # Save the credentials for future use
            try:
                with open(token_file, 'wb') as token:
                    pickle.dump(creds, token)
                print("✓ Token saved successfully")
            except Exception as e:
                print(f"Warning: Could not save token: {e}")
        
        return build('drive', 'v3', credentials=creds)

    def watch_folder(self, service, folder_name, interval=60):
        folder_id = self.search(service, query=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'")[0][0]
        known_files = set(file[0] for file in self.search(service, query=f"'{folder_id}' in parents and trashed=false"))
        time.sleep(interval)
        while True:
            current_files = set(file[0] for file in self.search(service, query=f"'{folder_id}' in parents and trashed=false"))
            new_files = current_files - known_files

            if new_files:
                for file_id in new_files:
                    file_info = service.files().get(fileId=file_id, fields="name").execute()
                    print(f"New file added: {file_info['name']}")

            known_files = current_files
            time.sleep(interval)
            return new_files

    def search(self, service, query):
        result = []
        page_token = None
        while True:
            response = service.files().list(q=query,
                                            spaces="drive",
                                            fields="nextPageToken, files(id, name, mimeType)",
                                            pageToken=page_token).execute()
            for file in response.get("files", []):
                result.append((file["id"], file["name"], file["mimeType"]))
            page_token = response.get('nextPageToken', None)
            if not page_token:
                break
        return result

    def upload_file_to_google_drive(self, file_path, folder_name):
        """
        Uploads a file to Google Drive
        :param file_path: str: Path to the file to upload
        :param folder_name: str: Name of the folder in which to upload the file
        """
        service = self.get_gdrive_service()
        
        folder_id = self.search(service, query=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'")[0][0]
        
        file_metadata = {
            'name': os.path.basename(file_path),
            'parents': [folder_id]
        }
        media = MediaFileUpload(file_path, resumable=True)
        
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        print(f"File {file_path} uploaded to Google Drive with ID: {file.get('id')}")

    def upload_folder_to_google_drive(self, folder_path, folder_name):
        """
        Uploads a folder to Google Drive
        :param folder_path: str: Path to the folder to upload
        :param folder_name: str: Name of the folder in which to upload the folder
        """
        service = self.get_gdrive_service()
        
        folder_id = self.search(service, query=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'")[0][0]
        
        for root, _, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_metadata = {
                    'name': os.path.relpath(file_path, folder_path),
                    'parents': [folder_id]
                }
                media = MediaFileUpload(file_path, resumable=True)
                service.files().create(body=file_metadata, media_body=media, fields='id').execute()
                print(f"File {file_path} uploaded to Google Drive")

    def create_folder(self, folder_name):
        service = self.get_gdrive_service()
        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        file = service.files().create(body=file_metadata, fields='id').execute()
        print(f"Folder {folder_name} created in Google Drive with ID: {file.get('id')}")

    def create_folder_in_parent(self, folder_name, parent_folder_name):
        """
        Creates a folder within a specified parent folder in Google Drive
        :param folder_name: str: Name of the folder to create
        :param parent_folder_name: str: Name of the parent folder
        """
        service = self.get_gdrive_service()
        
        parent_folder_id = self.search(service, query=f"name='{parent_folder_name}' and mimeType='application/vnd.google-apps.folder'")[0][0]
        
        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder',
            'parents': [parent_folder_id]
        }
        file = service.files().create(body=file_metadata, fields='id').execute()
        print(f"Folder {folder_name} created in Google Drive within parent folder {parent_folder_name} with ID: {file.get('id')}")