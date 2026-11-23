"""
ConstraintViolation model tracking equipment limit breaches.
"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database.base import Base


class ConstraintViolation(Base):
    __tablename__ = "constraint_violations"

    id = Column(Integer, primary_key=True, index=True)
    run_result_id = Column(Integer, ForeignKey("run_results.id"), nullable=False)
    
    constraint_type = Column(String(50), nullable=False)  # generator_capacity, bus_voltage, line_flow
    element_name = Column(String(50), nullable=False)     # Gen_0, Bus_3, Line_1_2
    violation_magnitude = Column(Float, nullable=False)
    limit_threshold = Column(Float, nullable=False)
    actual_value = Column(Float, nullable=False)

    run_result = relationship("RunResult", back_populates="violations")
