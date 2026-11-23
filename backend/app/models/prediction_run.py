"""
PredictionRun model tracking dispatch queries and input loads.
"""

from datetime import datetime, timezone
import json
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.app.database.base import Base


class PredictionRun(Base):
    __tablename__ = "prediction_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_uuid = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    case_id = Column(Integer, ForeignKey("grid_cases.id"), nullable=True)
    
    scaling_factor = Column(Float, default=1.0)
    raw_loads_json = Column(Text, nullable=False)  # JSON-serialized {pd_mw: [...], qd_mvar: [...]}
    total_active_load_mw = Column(Float, nullable=False)
    total_reactive_load_mvar = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = relationship("User", back_populates="runs")
    grid_case = relationship("GridCase", back_populates="runs")
    results = relationship("RunResult", back_populates="run", cascade="all, delete-orphan")
