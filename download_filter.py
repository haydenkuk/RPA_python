from __future__ import print_function

import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import openpyxl
import traceback
import sys

def get_filters(download_path, credential_path, json_path):
    # If modifying these scopes, delete the file token.json.
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

    # The ID and range of a sample spreadsheet.
    SPREADSHEET_ID = '13Y7HDxzQlf63BzFQ2xvDVIabu6g0Dm5rq8UWobxVmlM'
    ranges = [
        'category!A:F',
        'vendors!A:C',
        'keywords!A:A'
    ]
    """Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists(json_path):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                credential_path, SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open(json_path, 'w') as token:
            token.write(creds.to_json())
    output = {}
    for r in ranges:
        try:
            service = build('sheets', 'v4', credentials=creds)

            # Call the Sheets API
            sheet = service.spreadsheets()
            result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                        range=r).execute()
            values = result.get('values', [])

            if not values:
                print('No data found.')
                return 0
            
        except HttpError as err:
            print(err)
        
        df = pd.DataFrame(data=values[1:], columns=values[0])
        df = df.fillna('')
        sheet_name = str(r.split('!')[0]).strip()
        output[sheet_name] = df
        print(df)
    wb = openpyxl.Workbook()
    wb.save(download_path)
    book = openpyxl.load_workbook(download_path)
    writer = pd.ExcelWriter(download_path, engine='openpyxl')
    writer.book = book
    for key in output.keys():
        try:
            data = output[key]
            data.to_excel(writer, sheet_name=key, index=False)
        except:
            pass
    try:
        if len(writer.book.sheetnames) > 1:
            for sheet_name in writer.book.sheetnames:
                if 'Sheet' in sheet_name:
                    del writer.book[sheet_name]
        writer.close()
        print('SUCCESS')
    except:
        print(traceback.format_exc())
    

if __name__ == "__main__":
    path = ''
    get_filters(sys.argv[1], sys.argv[2], sys.argv[3])