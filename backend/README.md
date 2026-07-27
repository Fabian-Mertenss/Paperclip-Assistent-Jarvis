# backend

Backend Claude API proxy for the Lusortipse AI assistant (Android client).

Stack: Python 3.11+ / FastAPI. See ADR in issue LUS-3 for rationale.

## Run

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Verify

```bash
curl http://127.0.0.1:8000/
# {"message":"Hello, world!"}
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

Docs auto-generated at `/docs` (Swagger) and `/redoc`.
