import hmac
import hashlib
from fastapi import Request, HTTPException
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    github_webhook_secret: str

settings = Settings()

async def verify_signature(request: Request):
    signature_header = request.headers.get("x-hub-signature-256")
    if not signature_header:
        raise HTTPException(status_code=401, detail="x-hub-signature-256 header missing")

    body = await request.body()
    secret = settings.github_webhook_secret.encode("utf-8")
    expected_signature = "sha256=" + hmac.new(
        secret, body, hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature_header, expected_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
