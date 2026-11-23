"""
Pydantic schemas for dispatch prediction, solvers, and multi-model benchmarking.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class LoadInput(BaseModel):
    scaling_factor: float = Field(1.0, ge=0.5, le=2.0, description="Uniform load scaling factor")
    custom_pd_mw: Optional[List[float]] = Field(None, description="Optional custom active loads for 11 buses")
    custom_qd_mvar: Optional[List[float]] = Field(None, description="Optional custom reactive loads for 11 buses")


class ViolationDetail(BaseModel):
    type: str
    element: str
    magnitude: float
    limit: float
    predicted: float


class ModelDispatchOutput(BaseModel):
    model_name: str
    generators_p_mw: List[float]
    generators_q_mvar: List[float]
    slack_p_mw: float
    slack_q_mvar: float
    voltages_vm_pu: List[float]
    voltages_va_degree: List[float]
    total_cost_eur: float
    cost_gap_percent: float = 0.0
    max_p_residual_mw: float
    max_q_residual_mvar: float
    max_limit_violation_mw: float
    is_feasible: bool
    solve_time_ms: float
    violations: List[Dict[str, Any]] = []


class PredictResponse(BaseModel):
    status: str = "success"
    run_uuid: str
    timestamp: datetime
    active_load_total_mw: float
    reactive_load_total_mvar: float
    prediction: ModelDispatchOutput


class ComparisonResponse(BaseModel):
    status: str = "success"
    run_uuid: str
    timestamp: datetime
    active_load_total_mw: float
    reactive_load_total_mvar: float
    results: Dict[str, ModelDispatchOutput]
    speedup_vs_acopf: Dict[str, float]


class RunSummary(BaseModel):
    id: int
    run_uuid: str
    scaling_factor: float
    total_active_load_mw: float
    created_at: datetime

    class Config:
        from_attributes = True
