#!/usr/bin/env python3
# ruff: noqa: E402, F401
"""
Single-command launcher for GridPINN FastAPI backend and database.
Usage: python run_backend.py
"""

import os
import sys

# Ensure project root is in PYTHONPATH
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import uvicorn
from backend.app.database.session import engine, SessionLocal
from backend.app.database.base import Base
import backend.app.models
from backend.app.models.prediction_run import PredictionRun
from backend.app.services.dispatch_service import get_dispatch_service


def initialize_database():
    """Initializes tables and seeds initial baseline runs if database is fresh."""
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        count = db.query(PredictionRun).count()
        if count == 0:
            print("Database is fresh. Seeding initial baseline runs...")
            service = get_dispatch_service()
            for scale in [0.90, 1.00, 1.10]:
                pd, qd = service.prepare_loads(scale)
                service.predict_pinn(pd, qd, db=db, scaling_factor=scale)
            print("Successfully seeded 3 baseline runs.")
        else:
            print(f"Database already contains {count} recorded dispatch runs.")
    except Exception as e:
        print(f"Database check notice: {e}")
    finally:
        db.close()


def main():
    print("=" * 65)
    print("   GridPINN - Physics-Informed AC-OPF Backend Service")
    print("=" * 65)

    initialize_database()

    print("\nWarming up PyTorch PINN v2.0 & IEEE 14-bus admittance matrix...")
    service = get_dispatch_service()
    print("PyTorch model and solvers successfully loaded in memory.")

    print("\nStarting Uvicorn ASGI Server on http://127.0.0.1:8000")
    print("API Documentation (Swagger UI): http://127.0.0.1:8000/docs")
    print("Interactive Redoc: http://127.0.0.1:8000/redoc")
    print("Press CTRL+C to stop the server.\n")

    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
