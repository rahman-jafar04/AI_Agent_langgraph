from fastapi import APIRouter
from app.api.endpoints import campaigns, workflow

api_router = APIRouter()
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(workflow.router, prefix="/workflow", tags=["workflow"])
