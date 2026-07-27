from dotenv import load_dotenv
from fastapi import FastAPI

from app import db
from app.routers.chat import router as chat_router
from app.routers.history import router as history_router

load_dotenv()

app = FastAPI(title="Claude API Proxy")
app.include_router(chat_router)
app.include_router(history_router)


@app.on_event("startup")
def on_startup() -> None:
    db.init_db()


@app.get("/")
def hello_world():
    return {"message": "Hello, world!"}


@app.get("/health")
def health():
    return {"status": "ok"}
