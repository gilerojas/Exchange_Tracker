# main.py

"""
Main runner: scrape USD-DOP rate, log to Google Sheets, and send via WhatsApp.
"""

import os
from datetime import datetime
from dotenv import load_dotenv

from src.scraper import get_usd_exchange_rate
from src.messenger import send_whatsapp_message
from src.sheets_logger import log_to_google_sheet

# Cargar variables del entorno
load_dotenv()

def main():
    compra, venta = get_usd_exchange_rate()
    fecha = datetime.now().strftime("%Y-%m-%d")

    # Construir mensaje
    msg = (
        f"💵 *Tasa del Dólar – Banco Popular*\n"
        f"📅 {fecha}\n"
        f"Compra: *RD${compra}*\n"
        f"Venta: *RD${venta}*"
    )

    # Enviar por WhatsApp
    send_whatsapp_message(
        api_key=os.getenv("WASENDER_API_KEY"),
        phone_number=os.getenv("GRUPO_FINANZAS_ID"),
        message=msg
    )

    # Registrar en Google Sheets
    log_to_google_sheet(
        sheet_id=os.getenv("GOOGLE_SHEET_ID"),
        date=fecha,
        compra=compra,
        venta=venta
    )

if __name__ == "__main__":
    main()
