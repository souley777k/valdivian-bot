"""
Client WhatsApp Business API (Meta)
Gère l'envoi de messages texte vers les clients.
"""

import os
import httpx
from dotenv import load_dotenv

load_dotenv()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
API_URL = f"https://graph.facebook.com/v20.0/{PHONE_NUMBER_ID}/messages"


async def send_message(to: str, text: str) -> dict:
    """
    Envoie un message texte WhatsApp à un destinataire.

    Args:
        to: Numéro de téléphone au format international sans + (ex: "33612345678")
        text: Texte du message à envoyer

    Returns:
        Réponse JSON de l'API Meta
    """
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"preview_url": False, "body": text},
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()


async def send_template_message(to: str, template_name: str, language: str = "fr") -> dict:
    """
    Envoie un message template WhatsApp (pour initier une conversation après 24h).
    Le template doit être approuvé dans Meta Business Manager.

    Args:
        to: Numéro de téléphone
        template_name: Nom du template approuvé
        language: Code langue (ex: "fr", "en_US")
    """
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language},
        },
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()


def extract_message_data(payload: dict) -> tuple[str, str] | tuple[None, None]:
    """
    Extrait le numéro d'expéditeur et le texte du message depuis le payload webhook Meta.

    Returns:
        (phone_number, message_text) ou (None, None) si ce n'est pas un message texte
    """
    try:
        entry = payload["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]

        if "messages" not in value:
            return None, None

        message = value["messages"][0]

        if message.get("type") != "text":
            return None, None

        phone = message["from"]
        text = message["text"]["body"]
        return phone, text

    except (KeyError, IndexError):
        return None, None
