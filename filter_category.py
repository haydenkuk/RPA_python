from __future__ import print_function

import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import requests
import traceback
import sys

def filter(item_category:str):
    item_category = item_category.split('>')
    print(item_category)
    filter_result = get_data_auth()
    for i in range(1,5):
        cat_num = f'cat{i}'
        item_cat_idx = i-1
        filter_result = filter_result[filter_result[cat_num] == item_category[item_cat_idx]]
    filter_result = filter_result.reset_index(drop=True)
    print(filter_result)
    output_str = '<'
    for col in list(filter_result.columns):
        r = str(filter_result.iloc[0][col])
        output_str = output_str + r + ">"
    output_str = output_str[0:-1]
    
    return output_str

def get_data_auth():
    # If modifying these scopes, delete the file token.json.
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

    # The ID and range of a sample spreadsheet.
    SPREADSHEET_ID = '13Y7HDxzQlf63BzFQ2xvDVIabu6g0Dm5rq8UWobxVmlM'
    RANGE_NAME = 'category!A:F'
    """Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_rpa.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('sheets', 'v4', credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID,
                                    range=RANGE_NAME).execute()
        values = result.get('values', [])

        if not values:
            print('No data found.')
            return 0
        
    except HttpError as err:
        print(err)
    
    df = pd.DataFrame(data=values[1:], columns=values[0])
    df = df.drop(['카테고리코드'], axis=1)
    df = df.fillna('')

    print(df)
    
    return df

if __name__ == "__main__":
    filter(sys.argv[1])