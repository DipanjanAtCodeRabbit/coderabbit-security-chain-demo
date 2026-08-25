"""ML model-serving service."""
from fastapi import FastAPI

from app.admin import router as admin_router
from app.predict import router as predict_router

app = FastAPI(title="coderabbit-security-chain-demo")
app.include_router(predict_router)
app.include_router(admin_router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
