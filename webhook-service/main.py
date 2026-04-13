import logging
from fastapi import FastAPI
from routers import github

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

app = FastAPI(title="PR Review Agent Webhook Service")

app.include_router(github.router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}
