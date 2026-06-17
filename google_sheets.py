import gspread
from oauth2client.service_account import ServiceAccountCredentials
from gspread_dataframe import set_with_dataframe
import os

def authenticate_gsheets(credentials_path='dashboard/credentials.json'):
    """
    Authenticates with Google Sheets using a Service Account JSON file.
    """
    if not os.path.exists(credentials_path):
        print(f"Warning: Credentials file not found at {credentials_path}.")
        print("Google Sheets update will be skipped.")
        return None
        
    scopes = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scopes)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        print(f"Failed to authenticate Google Sheets: {e}")
        return None

def get_or_create_worksheet(spreadsheet, title):
    """Gets a worksheet by title, or creates it if it doesn't exist."""
    try:
        worksheet = spreadsheet.worksheet(title)
        # Clear existing content
        worksheet.clear()
        return worksheet
    except gspread.exceptions.WorksheetNotFound:
        return spreadsheet.add_worksheet(title=title, rows="1000", cols="20")

def update_dashboard(df_all, df_top, df_fno, sheet_name="Darvas_Dashboard"):
    """
    Updates the Google Sheets dashboard with the provided dataframes.
    """
    client = authenticate_gsheets()
    if not client:
        return False
        
    try:
        # Open the spreadsheet
        spreadsheet = client.open(sheet_name)
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"Spreadsheet '{sheet_name}' not found. Please create it and share it with your service account email.")
        return False
    except Exception as e:
        print(f"Error accessing spreadsheet: {e}")
        return False

    print(f"Updating Google Sheet: {sheet_name}...")

    # Update ALL_STOCKS
    ws_all = get_or_create_worksheet(spreadsheet, 'ALL_STOCKS')
    set_with_dataframe(ws_all, df_all)
    print(" - ALL_STOCKS tab updated.")

    # Update TOP_DARVAS
    ws_top = get_or_create_worksheet(spreadsheet, 'TOP_DARVAS')
    set_with_dataframe(ws_top, df_top)
    print(" - TOP_DARVAS tab updated.")

    # Update FNO_CANDIDATES
    ws_fno = get_or_create_worksheet(spreadsheet, 'FNO_CANDIDATES')
    set_with_dataframe(ws_fno, df_fno)
    print(" - FNO_CANDIDATES tab updated.")
    
    print("Google Sheets dashboard update complete!")
    return True

def get_darvas_window_from_sheet(sheet_name="Darvas_Dashboard", default_window=20):
    """
    Reads the Darvas Window size from a 'Settings' tab in Google Sheets.
    Creates the tab if it doesn't exist.
    """
    client = authenticate_gsheets()
    if not client:
        return default_window
        
    try:
        spreadsheet = client.open(sheet_name)
        try:
            ws = spreadsheet.worksheet('Settings')
            val = ws.acell('B1').value
            if val and str(val).isdigit():
                return int(val)
        except gspread.exceptions.WorksheetNotFound:
            ws = spreadsheet.add_worksheet(title='Settings', rows="10", cols="2")
            ws.update_acell('A1', 'Darvas Window (Days):')
            ws.update_acell('B1', default_window)
            return default_window
    except Exception as e:
        print(f"Could not read from Settings tab: {e}")
        
    return default_window
