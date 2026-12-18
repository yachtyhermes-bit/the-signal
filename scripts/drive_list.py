import json

from google.auth.transport.requests import Request
from google.oauth2 import service_account
import requests

SA = '/home/chino/thesignal/.credentials/the-signal-analytics.json'
FOLDER = '13Q2mLgVRptcbOtLpPGl08VsO0qIF3rxA'
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

creds = service_account.Credentials.from_service_account_file(SA, scopes=SCOPES)
creds.refresh(Request())
h = {'Authorization': f'Bearer {creds.token}'}

r = requests.get(
    'https://www.googleapis.com/drive/v3/files',
    headers=h,
    params={
        'q': f"'{FOLDER}' in parents and trashed=false",
        'fields': 'files(id,name,mimeType,size,modifiedTime)',
        'orderBy': 'modifiedTime desc',
        'pageSize': 50,
    },
    timeout=30,
)
print('status', r.status_code)
print(r.text[:1200])
