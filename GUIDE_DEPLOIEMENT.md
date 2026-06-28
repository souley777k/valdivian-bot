# Guide de déploiement — Valdivian M WhatsApp Bot

## Architecture

```
Client WhatsApp → Meta API → Ton serveur (webhook) → Claude IA → Réponse WhatsApp
```

---

## Étape 1 — Prérequis

- Python 3.11+
- Un compte **Meta Business** vérifié : https://business.facebook.com
- Une clé API **Anthropic** : https://console.anthropic.com
- Un serveur avec une URL publique HTTPS (voir Étape 3)

---

## Étape 2 — Installation locale

```bash
# Cloner / copier les fichiers dans un dossier
cd valdivian-bot

# Installer les dépendances
pip install -r requirements.txt

# Copier et remplir les variables d'environnement
cp .env.example .env
# Éditer .env avec tes clés
```

---

## Étape 3 — Obtenir une URL publique HTTPS

### Option A : Render.com (gratuit, recommandé)
1. Crée un compte sur https://render.com
2. New > Web Service > connecte ton repo GitHub
3. Build Command : `pip install -r requirements.txt`
4. Start Command : `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Ajoute tes variables d'environnement dans l'interface Render
6. Ton URL sera : `https://valdivian-bot.onrender.com`

### Option B : Ngrok (pour tester en local)
```bash
ngrok http 8000
# Copie l'URL https://xxxx.ngrok.io
```

---

## Étape 4 — Configurer Meta WhatsApp Business API

1. Va sur https://developers.facebook.com
2. Crée une App > Business > WhatsApp
3. Dans **WhatsApp > Configuration** :
   - **Webhook URL** : `https://ton-url.com/webhook`
   - **Verify Token** : la valeur de `WHATSAPP_VERIFY_TOKEN` dans ton `.env`
   - Coche : `messages`
4. Dans **WhatsApp > API Setup** :
   - Copie le **Phone Number ID** → `WHATSAPP_PHONE_NUMBER_ID` dans `.env`
   - Génère un **Access Token permanent** → `WHATSAPP_TOKEN` dans `.env`

---

## Étape 5 — Lancer le serveur

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Vérifie que tout fonctionne : `GET https://ton-url.com/health`

---

## Fonctionnement

| Action | Comportement |
|--------|-------------|
| Client envoie un message | Sofia (IA) répond automatiquement |
| Client dit "urgent", "cash", "investisseur"... | Tu reçois une alerte WhatsApp avec résumé |
| Client écrit "reset" | La conversation repart à zéro |
| Message non-texte (photo, audio) | Ignoré silencieusement |
| Erreur technique | Message de fallback envoyé au client |

---

## Personnalisation

### Modifier le comportement de Sofia
Édite le `SYSTEM_PROMPT` dans `agent.py` :
- Change son nom
- Ajoute les biens disponibles
- Modifie les créneaux de RDV
- Ajoute les quartiers/villes où tu opères

### Ajouter des mots-clés d'escalade
Dans `agent.py`, liste `ESCALADE_KEYWORDS` :
```python
ESCALADE_KEYWORDS = ["urgent", "cash", "investisseur", ...]
```

### Persister les conversations (production)
Par défaut, les conversations sont en mémoire (perdues au redémarrage).
Pour la production, remplace le dict `conversation_history` dans `agent.py`
par Redis ou SQLite.

---

## Structure des fichiers

```
valdivian-bot/
├── main.py              # Serveur webhook FastAPI
├── agent.py             # Agent IA (Claude) + logique métier
├── whatsapp_client.py   # Client Meta WhatsApp API
├── requirements.txt     # Dépendances Python
├── .env                 # Tes clés (ne jamais commiter !)
└── .env.example         # Modèle de configuration
```

---

## Coûts estimés

| Service | Coût |
|---------|------|
| Hébergement Render (free tier) | Gratuit |
| Claude Haiku (IA) | ~0.001€ par conversation |
| WhatsApp Business API | Gratuit jusqu'à 1000 conversations/mois |

---

## Support

Pour toute question sur le code, contacte le développeur.
Pour les questions Meta API : https://developers.facebook.com/docs/whatsapp
