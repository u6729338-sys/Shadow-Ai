
# SHADOW AI — Backend

The backend for SHADOW AI, a personal AI intelligence system.

## Current implementation

The backend currently includes:

- FastAPI application.
- SQLite database integration using SQLAlchemy.
- Conversation creation, listing, retrieval and deletion.
- Message storage and retrieval.
- AI chat through an OpenAI-compatible API.
- OpenRouter configuration.
- Manually managed persistent memories.
- Keyword-based memory retrieval during chat.
- OpenRouter model catalogue endpoint.
- Automated backend tests.
- GitHub Actions validation workflows.

## Project structure

```text
backend/
├── app/
│   ├── providers/
│   ├── services/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── memory_models.py
│   ├── memory_schemas.py
│   ├── memory_routes.py
│   └── model_routes.py
├── tests/
├── scripts/
├── .env.example
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## Requirements

- Python 3.12 recommended.
- An OpenRouter API key for live AI requests.
- Internet access for online model requests.

## Local setup

From the `backend` directory:

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env`.
4. Add your OpenRouter API key to `.env`.
5. Start the backend:

```bash
uvicorn app.main:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend information |
| GET | `/health` | Health check |
| POST | `/api/v1/chat` | Send a chat message |
| POST | `/api/v1/conversations` | Create conversation |
| GET | `/api/v1/conversations` | List conversations |
| GET | `/api/v1/conversations/{id}/messages` | Retrieve messages |
| DELETE | `/api/v1/conversations/{id}` | Delete conversation |
| POST | `/api/v1/memories` | Save a memory |
| GET | `/api/v1/memories` | List memories |
| PUT | `/api/v1/memories/{id}` | Update a memory |
| DELETE | `/api/v1/memories/{id}` | Delete a memory |
| GET | `/api/v1/models/` | Retrieve available models |

## Testing

Run the automated tests from the `backend` directory:

```bash
pytest -v
```

Compile-check the application:

```bash
python -m compileall app
```

A separate GitHub Actions workflow can test the live OpenRouter connection. It requires the repository secret:

```text
OPENROUTER_API_KEY
```

Never commit real API keys or `.env` files.

## Current limitations

The following capabilities are not yet implemented:

- User authentication and account isolation.
- Android or Windows application interface.
- Voice input and output.
- Local offline AI model integration.
- Automatic memory extraction.
- Semantic memory search.
- Automatic provider switching and fallback.
- Usage monitoring and spending controls.
- Device automation and operating-system integrations.

The backend is currently a development-stage service. Do not expose it publicly until authentication, authorization, and appropriate security protections are implemented.

## Development principle

SHADOW must only report features as operational when they have actually been implemented and tested. Planned capabilities must remain clearly identified as planned.
