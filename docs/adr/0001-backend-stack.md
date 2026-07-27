# ADR-0001: Backend stack for Claude API proxy — FastAPI vs Node.js/Express

Status: Accepted
Date: 2026-07-27
Issue: LUS-3

## Context

Lusortipse AI assistant needs backend server: proxies Claude API for Android client, stores conversation history. Two candidates: Python/FastAPI, Node.js/Express.

## Evaluation

### Ease of Claude API integration
- FastAPI: official `anthropic` Python SDK, first-class streaming (SSE/async generators), Pydantic models validate request/response shapes for free, auto OpenAPI docs at `/docs` help Android team test contract without hand-written Postman collection.
- Express: official `@anthropic-ai/sdk` also solid, streaming via async iterators works too, but request/response validation needs extra lib (zod/joi), no free API docs.
- Verdict: roughly even on raw SDK capability, FastAPI wins on validation + docs being built-in rather than bolted-on.

### Conversation history storage
- FastAPI: SQLAlchemy (sync or async) + Pydantic schemas gives typed models end-to-end, easy Alembic migrations, works with SQLite locally / Postgres in prod with near-zero code change.
- Express: Prisma or TypeORM comparable in power, Prisma especially good DX, but adds a codegen step to the workflow.
- Verdict: tie in capability. Slight edge to FastAPI since Pydantic schema doubles as both API contract and DB shape reference, one less thing to keep in sync.

### Performance
- Both are async-first and comfortably fast enough for a proxy that's bottlenecked on Claude API latency (hundreds of ms), not framework overhead (single-digit ms difference, irrelevant here).
- Node has an edge on raw concurrent I/O throughput at very high scale; FastAPI (via Starlette/uvicorn+uvloop) is close behind. Neither will be the bottleneck for this project's expected traffic (single Android app, not a public API).
- Verdict: no practical difference at this scale.

### Other factors
- Team: solo/small team hiring first engineer (LUS-1) — Python is a common baseline skill and pairs well if any future ML/data work touches this backend.
- Type safety: TypeScript+Express would close the typing gap with FastAPI, but that's an extra setup step vs. FastAPI's built-in Pydantic typing.

## Decision

Use **Python 3.11 + FastAPI**.

Deciding factors: built-in request/response validation (Pydantic) and auto-generated API docs reduce integration friction with the Android client, SQLAlchemy gives straightforward conversation-history persistence, and performance is a non-issue at this project's scale — the real bottleneck is Claude API latency regardless of framework.

## Consequences

- Backend lives in `backend/`, Python venv + `requirements.txt` (see `backend/README.md` to run).
- Hello-world endpoint delivered: `GET /` → `{"message": "Hello, world!"}`, `GET /health` → `{"status": "ok"}`, verified running locally on port 8000.
- Follow-up work (separate issues): Claude API proxy endpoint (streaming + non-streaming), conversation history schema/persistence, auth for the Android client.
