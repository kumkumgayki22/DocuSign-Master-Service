from fastapi import APIRouter
from app.api.v1.endpoints import health, auth, envelopes, webhooks

api_v1_router = APIRouter()

api_v1_router.include_router(health.router, tags=["Health"])
api_v1_router.include_router(auth.router, prefix="/auth", tags=["DocuSign Auth"])
api_v1_router.include_router(envelopes.router, prefix="/envelopes", tags=["Envelopes"])
api_v1_router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
