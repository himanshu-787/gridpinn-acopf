"""
Automated unit tests for AC-OPF, DC-OPF, and SOCP optimization solvers.
"""

import pytest
import numpy as np
from solvers.power_flow.grid_loader import get_grid_network
from solvers.acopf.pandapower_ac import ACOPFRunner
from solvers.dcopf.dc_solver import DCOPFRunner
from solvers.socp.jabr_socp import SOCPRunner


def test_ac_opf_solver_convergence():
    """Validates that AC-OPF converges at baseline nominal load (1.0x)."""
    grid = get_grid_network()
    runner = ACOPFRunner()
    res = runner.solve(grid.base_p_mw, grid.base_q_mvar)

    assert res["converged"]
    assert len(res["generators_p_mw"]) == 4
    assert res["total_cost"] > 7000.0 and res["total_cost"] < 10000.0
    assert res["solve_time_ms"] > 0.0


def test_dc_opf_solver_convergence():
    """Validates that DC-OPF converges and produces expected lossless cost."""
    grid = get_grid_network()
    runner = DCOPFRunner()
    res = runner.solve(grid.base_p_mw, grid.base_q_mvar)

    assert res["converged"]
    assert len(res["generators_p_mw"]) == 4
    assert res["total_cost"] > 6000.0
    # DC-OPF neglects losses so its total generation is typically lower than AC
    assert res["solve_time_ms"] > 0.0


def test_socp_convex_relaxation_lower_bound():
    """Validates that the Jabr SOCP relaxation provides a valid lower bound."""
    grid = get_grid_network()
    ac_runner = ACOPFRunner()
    socp_runner = SOCPRunner()

    ac_res = ac_runner.solve(grid.base_p_mw, grid.base_q_mvar)
    socp_res = socp_runner.solve(grid.base_p_mw, grid.base_q_mvar)

    assert ac_res["converged"]
    assert socp_res["converged"]
    # Theoretical Bound: f_SOCP <= f_AC + epsilon
    f_ac = ac_res["total_cost"]
    f_socp = socp_res["lower_bound_cost"]
    assert f_socp <= f_ac * 1.001, f"SOCP bound violated: {f_socp} > {f_ac}"
    gap_percent = (f_ac - f_socp) / f_ac * 100.0
    assert gap_percent >= -0.01 and gap_percent <= 0.25, f"SOCP gap out of range: {gap_percent}%"
