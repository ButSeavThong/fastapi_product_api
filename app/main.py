from fastapi import FastAPI
from fastapi.security import OAuth2AuthorizationCodeBearer
from app.config import settings
from app.routers import product

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    swagger_ui_init_oauth={
        "clientId": "your_client_id",
        "scopes": "openid",
    },
)

app.include_router(product.router)

@app.get("/health")
async def health():
    return {"status": "ok"}