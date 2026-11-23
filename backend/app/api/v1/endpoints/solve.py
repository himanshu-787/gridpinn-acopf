"""
Individual solver endpoints for direct AC-OPF, DC-OPF, or SOCP execution.
"""

from fastapi import APIRouter
from backend.app.schemas.dispatch import LoadInput
from solvers.acopf.pandapower_ac import ACOPFRunner
from solvers.dcopf.dc_solver import DCOPFRunner
from solvers.socp.jabr_socp import SOCPRunner
from solvers.power_flow.grid_loader import get_grid_network

router = APIRouter()


@router.post("/acopf")
def solve_acopf(load_in: LoadInput):
    """Executes standalone exact non-linear AC-OPF via pandapower."""
    grid = get_grid_network()
    pd = (grid.base_p_mw * load_in.scaling_factor) if not load_in.custom_pd_mw else load_in.custom_pd_mw
    qd = (grid.base_q_mvar * load_in.scaling_factor) if not load_in.custom_qd_mvar else load_in.custom_qd_mvar
    runner = ACOPFRunner()
    return runner.solve(pd, qd)


@router.post("/dcopf")
def solve_dcopf(load_in: LoadInput):
    """Executes standalone linearized convex DC-OPF."""
    grid = get_grid_network()
    pd = (grid.base_p_mw * load_in.scaling_factor) if not load_in.custom_pd_mw else load_in.custom_pd_mw
    runner = DCOPFRunner()
    return runner.solve(pd)


@router.post("/socp")
def solve_socp(load_in: LoadInput):
    """Computes the Jabr Second-Order Cone Programming lower bound."""
    grid = get_grid_network()
    pd = (grid.base_p_mw * load_in.scaling_factor) if not load_in.custom_pd_mw else load_in.custom_pd_mw
    qd = (grid.base_q_mvar * load_in.scaling_factor) if not load_in.custom_qd_mvar else load_in.custom_qd_mvar
    runner = SOCPRunner()
    return runner.solve(pd, qd)
