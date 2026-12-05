
# SHADOW AI — Backend

The backend provides SHADOW's initial API, conversation storage, and AI chat integration.

## Requirements

- Python 3.11 or newer
- An AI provider API key
- Internet connection for online AI requests

## 1. Open the backend directory

```bash
cd backend
```

## 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:
```bash
source .venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure the AI provider

Copy `.env.example` to `.env`.

Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

Linux/macOS:
```bash
cp .env.example .env
```

Open `.env` and configure:

- `AI_API_KEY`
- `AI_BASE_URL`
- `AI_MODEL`

Never commit `.env` or share your API key.

## 5. Start SHADOW

Run from the backend directory:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

## 6. Open the API

Health check:
http://127.0.0.1:8000/health

Interactive API documentation:
http://127.0.0.1:8000/docs

## Current implementation

- FastAPI backend
- SQLite conversation storage
- Conversation creation and deletion
- Message history
- OpenAI-compatible chat provider

## Not implemented yet

- User authentication
- Long-term memory engine
- Voice processing
- Offline AI
- Flutter app integration
- Multi-provider selection interface

This backend is an early development foundation, not a production-ready deployment.
