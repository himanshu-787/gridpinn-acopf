"""
Multi-model comparative optimization and benchmarking endpoint.
"""

from datetime import datetime, timezone
import numpy as np
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.dispatch import LoadInput, ComparisonResponse
from backend.app.services.dispatch_service import get_dispatch_service

router = APIRouter()


@router.post("/compare", response_model=ComparisonResponse)
def compare_solvers(
    load_in: LoadInput,
    db: Session = Depends(get_db),
):
    """
    Executes simultaneous multi-solver benchmark across:
    1. PINN (Physics-Informed Neural Network)
    2. Plain NN (Data-Driven Baseline)
    3. DC-OPF (Convex Linearized Baseline)
    4. AC-OPF (Exact Numerical Non-Linear Ground Truth)
    """
    service = get_dispatch_service()
    pd, qd = service.prepare_loads(
        scaling_factor=load_in.scaling_factor,
        custom_pd=load_in.custom_pd_mw,
        custom_qd=load_in.custom_qd_mvar,
    )

    out = service.compare_all(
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
        "results": out["results"],
        "speedup_vs_acopf": out["speedup"],
    }
