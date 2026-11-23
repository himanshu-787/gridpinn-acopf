"""
PINN real-time dispatch prediction endpoint.
"""

from datetime import datetime, timezone
import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.dispatch import LoadInput, PredictResponse
from backend.app.services.dispatch_service import get_dispatch_service

router = APIRouter()


@router.post("/predict", response_model=PredictResponse)
def predict_dispatch(
    load_in: LoadInput,
    db: Session = Depends(get_db),
):
    """
    Submits active and reactive load levels and returns sub-millisecond PINN
    generator dispatch, voltages, fuel costs, and physics-residual checks.
    """
    service = get_dispatch_service()
    pd, qd = service.prepare_loads(
        scaling_factor=load_in.scaling_factor,
        custom_pd=load_in.custom_pd_mw,
        custom_qd=load_in.custom_qd_mvar,
    )

    out = service.predict_pinn(
        pd=pd,
        qd=qd,
        db=db,
        scaling_factor=load_in.scaling_factor,
    )

    return {
        "status": "success",
        "run_uuid": out["run_uuid"],
        "timestamp": datetime.now(timezone.utc),
        "active_load_total_mw": float(np.sum(pd)),
        "reactive_load_total_mvar": float(np.sum(qd)),
        "prediction": out["result"],
    }
