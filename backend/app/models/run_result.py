"""
RunResult model storing dispatches, voltages, costs, and residuals per model/solver.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.database.base import Base


class RunResult(Base):
    __tablename__ = "run_results"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("prediction_runs.id"), nullable=False)
    model_type = Column(String(50), nullable=False)  # pinn, plain_nn, ac_opf, dc_opf, socp

    generators_p_json = Column(Text, nullable=False)  # [Pg0, Pg1, ...]
    generators_q_json = Column(Text, nullable=False)  # [Qg0, Qg1, ...]
    slack_p_mw = Column(Float, nullable=False)
    slack_q_mvar = Column(Float, nullable=False)
    voltages_vm_json = Column(Text, nullable=False)   # [Vm0, Vm1, ...]
    voltages_va_json = Column(Text, nullable=False)   # [Va0, Va1, ...]

    total_cost_eur = Column(Float, nullable=False)
    cost_gap_percent = Column(Float, default=0.0)
    
    max_p_residual_mw = Column(Float, nullable=False)
    max_q_residual_mvar = Column(Float, nullable=False)
    max_limit_violation_mw = Column(Float, default=0.0)
    
    solve_time_ms = Column(Float, nullable=False)
    is_feasible = Column(Boolean, default=True)

    run = relationship("PredictionRun", back_populates="results")
    violations = relationship("ConstraintViolation", back_populates="run_result", cascade="all, delete-orphan")
