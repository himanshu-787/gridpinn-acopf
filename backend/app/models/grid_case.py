"""
Power grid network testbed metadata model.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from backend.app.database.base import Base


class GridCase(Base):
    __tablename__ = "grid_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=True)
    bus_count = Column(Integer, default=14)
    gen_count = Column(Integer, default=5)
    load_count = Column(Integer, default=11)
    branch_count = Column(Integer, default=20)
    base_mva = Column(Float, default=100.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    runs = relationship("PredictionRun", back_populates="grid_case", cascade="all, delete-orphan")
