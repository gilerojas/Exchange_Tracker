# sheets_logger.py

"""
Logs exchange rate data to a Google Sheet.
"""

import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import os

def log_to_google_sheet(sheet_id, date, compra, venta):
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds_path = os.getenv("GOOGLE_CREDENTIALS_JSON")

    if not creds_path:
        raise ValueError("Ruta a JSON de credenciales no definida (GOOGLE_CREDENTIALS_JSON).")

    creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(sheet_id).sheet1

    sheet.append_row([date, compra, venta])
