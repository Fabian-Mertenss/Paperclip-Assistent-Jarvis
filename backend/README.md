# backend

Backend Claude API proxy for the Lusortipse AI assistant (Android client).

Stack: Python 3.11+ / FastAPI. See ADR in issue LUS-3 for rationale.

## Run

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate   # Windows; use `source .venv/bin/activate` on Linux/macOS
pip install -r requirements.txt
cp .env.example .env    # then fill in ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000
```

Conversation history is stored in `data/chat_history.db` (SQLite, gitignored, created automatically on startup).

## API

### `GET /health`

Liveness check.

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

### `POST /chat`

Send a message and get a Claude reply. Omit `conversation_id` to start a new conversation; pass the one returned by a previous call to continue it with full history.

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, who are you?"}'
# {"conversation_id":"...", "reply":"..."}

curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What did I just ask you?", "conversation_id": "<id from above>"}'
```

Docs auto-generated at `/docs` (Swagger) and `/redoc`.

## Running persistently

For a long-lived deployment (e.g. on a small VPS reachable via Tailscale), run under a process supervisor rather than a foreground terminal so it survives disconnects and restarts on crash/reboot.

**systemd (Linux):**

```bash
sudo cp deploy/claude-backend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now claude-backend
sudo systemctl status claude-backend
```

Edit the `WorkingDirectory`, `ExecStart`, and `User` paths in `deploy/claude-backend.service` to match the deployment host first.

**Security note:** `/chat` and friends have no auth. Bind to the host's
Tailscale IP (e.g. `--host 100.75.22.105`), never `0.0.0.0` — on a VPS with
a public IP, `0.0.0.0` exposes an unauthenticated proxy in front of the
Anthropic API key to the whole internet, not just the tailnet.

**Quick alternative (any OS), e.g. via `pm2` or `nohup`:**

```bash
nohup .venv/bin/uvicorn app.main:app --host 100.75.22.105 --port 8000 > backend.log 2>&1 &
```
