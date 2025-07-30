# messenger.py

"""
Sends a WhatsApp message using the WaSenderAPI (https://wasenderapi.com).
"""

import requests

def send_whatsapp_message(api_key, phone_number, message):
    url = "https://wasenderapi.com/api/send-message"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "to": phone_number,
        "text": message,
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()