"""
Historical dispatch runs query and retrieval endpoints.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import json

from backend.app.database.session import get_db
from backend.app.models.prediction_run import PredictionRun
from backend.app.models.run_result import RunResult
from backend.app.schemas.dispatch import RunSummary

router = APIRouter()


@router.get("", response_model=List[RunSummary])
def list_runs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Retrieves paginated historical dispatch runs."""
    runs = (
        db.query(PredictionRun)
        .order_by(PredictionRun.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return runs


@router.get("/{run_uuid}")
def get_run_detail(run_uuid: str, db: Session = Depends(get_db)):
    """Retrieves full details, inputs, dispatches, and metrics for a specific run UUID."""
    run = db.query(PredictionRun).filter(PredictionRun.run_uuid == run_uuid).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    results = []
    for r in run.results:
        results.append({
            "model_type": r.model_type,
            "generators_p_mw": json.loads(r.generators_p_json),
            "generators_q_mvar": json.loads(r.generators_q_json),
            "slack_p_mw": r.slack_p_mw,
            "slack_q_mvar": r.slack_q_mvar,
            "voltages_vm_pu": json.loads(r.voltages_vm_json),
            "voltages_va_degree": json.loads(r.voltages_va_json),
            "total_cost_eur": r.total_cost_eur,
            "max_p_residual_mw": r.max_p_residual_mw,
            "max_q_residual_mvar": r.max_q_residual_mvar,
            "max_limit_violation_mw": r.max_limit_violation_mw,
            "solve_time_ms": r.solve_time_ms,
            "is_feasible": r.is_feasible,
        })

    return {
        "run_uuid": run.run_uuid,
        "created_at": run.created_at.isoformat(),
        "scaling_factor": run.scaling_factor,
        "total_active_load_mw": run.total_active_load_mw,
        "total_reactive_load_mvar": run.total_reactive_load_mvar,
        "loads": json.loads(run.raw_loads_json),
        "results": results,
    }
