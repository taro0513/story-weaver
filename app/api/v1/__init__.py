"""
API v1 router
"""
from fastapi import APIRouter
from app.api.v1 import dungeons, storyline

api_router = APIRouter()

# Include all v1 routes
api_router.include_router(
    dungeons.router,
    tags=["dungeons"]
)

api_router.include_router(
    storyline.router,
    tags=["storyline"]
)
