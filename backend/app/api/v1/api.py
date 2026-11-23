"""
FastAPI v1 API router aggregation.
"""

from fastapi import APIRouter
from backend.app.api.v1.endpoints import health, auth, predict, compare, solve, runs

api_router = APIRouter()
api_router.include_router(health.router, tags=["system"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(predict.router, tags=["prediction"])
api_router.include_router(compare.router, tags=["benchmarking"])
api_router.include_router(solve.router, prefix="/solve", tags=["solvers"])
api_router.include_router(runs.router, prefix="/runs", tags=["history"])
