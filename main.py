"""
Valdivian M — Bot WhatsApp Immobilier
Serveur principal FastAPI

Démarrage : uvicorn main:app --host 0.0.0.0 --port 8000
"""

import os
import logging
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

from whatsapp_client import send_message, extract_message_data
from agent import get_agent_response, get_conversation_summary, reset_conversation

load_dotenv()

# Configuration
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")
OWNER_PHONE = os.getenv("OWNER_PHONE")

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("valdivian")

app = FastAPI(title="Valdivian M — WhatsApp Bot", version="1.0.0")


# ---------------------------------------------------------------------------
# WEBHOOK META — Vérification (GET)
# ---------------------------------------------------------------------------

@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """
    Meta appelle cette URL pour vérifier le webhook.
    Configure cette URL dans Meta Developer > WhatsApp > Configuration.
    """
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        logger.info("Webhook vérifié avec succès.")
        return PlainTextResponse(content=hub_challenge)

    logger.warning("Tentative de vérification webhook échouée.")
    raise HTTPException(status_code=403, detail="Token de vérification invalide")


# ---------------------------------------------------------------------------
# WEBHOOK META — Réception des messages (POST)
# ---------------------------------------------------------------------------

@app.post("/webhook")
async def receive_message(request: Request):
    """
    Reçoit les messages WhatsApp entrants et génère une réponse IA.
    """
    payload = await request.json()
    logger.debug(f"Payload reçu : {payload}")

    # Extraire le numéro et le texte du message
    phone, text = extract_message_data(payload)

    if not phone or not text:
        # Message non textuel (image, audio, etc.) — on ignore silencieusement
        return {"status": "ignored"}

    logger.info(f"Message de {phone} : {text[:80]}...")

    # Commande spéciale : réinitialiser la conversation
    if text.strip().lower() in ["/reset", "reset", "recommencer"]:
        reset_conversation(phone)
        await send_message(phone, "Conversation réinitialisée. Bonjour, comment puis-je vous aider ? 🏡")
        return {"status": "reset"}

    try:
        # Générer la réponse IA
        response_text, escalade, motif = await get_agent_response(phone, text)

        # Envoyer la réponse au client
        await send_message(phone, response_text)
        logger.info(f"Réponse envoyée à {phone}")

        # Escalade vers le conseiller si nécessaire
        if escalade and OWNER_PHONE:
            await notify_owner(phone, text, motif)

    except Exception as e:
        logger.error(f"Erreur lors du traitement du message de {phone} : {e}")
        # Message de fallback pour ne pas laisser le client sans réponse
        await send_message(
            phone,
            "Je rencontre une difficulté technique momentanée. "
            "Un conseiller Valdivian M vous recontactera très prochainement. "
            "Merci de votre patience 🙏"
        )

    return {"status": "ok"}


# ---------------------------------------------------------------------------
# NOTIFICATION D'ESCALADE
# ---------------------------------------------------------------------------

async def notify_owner(client_phone: str, last_message: str, motif: str):
    """
    Envoie une notification WhatsApp au conseiller (toi) quand un prospect est chaud
    ou quand la situation nécessite une intervention humaine.
    """
    summary = get_conversation_summary(client_phone)

    alert = (
        f"🔔 ALERTE VALDIVIAN M — Prospect à rappeler\n\n"
        f"📱 Numéro client : +{client_phone}\n"
        f"⚡ Motif : {motif}\n\n"
        f"💬 Dernier message :\n{last_message}\n\n"
        f"📋 Résumé de la conversation :\n{summary}\n\n"
        f"👉 Réponds directement à ce numéro sur WhatsApp."
    )

    try:
        await send_message(OWNER_PHONE, alert)
        logger.info(f"Alerte escalade envoyée pour {client_phone} — Motif : {motif}")
    except Exception as e:
        logger.error(f"Impossible d'envoyer l'alerte escalade : {e}")


# ---------------------------------------------------------------------------
# ROUTES UTILITAIRES
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    return {"status": "running", "service": "Valdivian M WhatsApp Bot"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
