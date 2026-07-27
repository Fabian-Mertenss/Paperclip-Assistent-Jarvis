from fastapi import FastAPI

app = FastAPI(title="Claude API Proxy")


@app.get("/")
def hello_world():
    return {"message": "Hello, world!"}


@app.get("/health")
def health():
    return {"status": "ok"}
