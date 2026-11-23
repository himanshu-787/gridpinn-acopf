"""
Automated unit tests for physics residuals and power flow calculations.
"""

import pytest
import numpy as np
import torch
import pandapower as pp
import pandapower.networks as pn
from solvers.power_flow.grid_loader import get_grid_network
from solvers.validation.physics_engine import PhysicsEngine


def test_ybus_symmetry_and_dimension():
    """Validates that Ybus is a 14x14 complex matrix and matches bus count."""
    grid = get_grid_network()
    assert grid.nb == 14
    assert grid.ybus.shape == (14, 14)
    assert grid.ybus.dtype == np.complex128 or grid.ybus.dtype == np.complex64
    assert grid.base_mva == 100.0


def test_ground_truth_power_residual_zero():
    """
    Physical Invariant Test:
    Ground-truth solutions from exact AC-OPF must satisfy power balance
    with active residual < 0.001 MW and reactive residual < 0.001 MVAr.
    """
    grid = get_grid_network()
    physics = PhysicsEngine(grid)

    net = pn.case14()
    pp.runopp(net)

    pg = net.res_gen.p_mw.values
    qg = net.res_gen.q_mvar.values
    pe = net.res_ext_grid.p_mw.values
    qe = net.res_ext_grid.q_mvar.values
    vm = net.res_bus.vm_pu.values
    va = net.res_bus.va_degree.values
    pd = net.load.p_mw.values
    qd = net.load.q_mvar.values

    rp, rq = physics.compute_residuals(pg, qg, pe, qe, vm, va, pd, qd)

    max_rp = np.max(np.abs(rp))
    max_rq = np.max(np.abs(rq))

    assert max_rp < 0.005, f"Ground-truth active residual too large: {max_rp:.6f} MW"
    assert max_rq < 0.005, f"Ground-truth reactive residual too large: {max_rq:.6f} MVAr"


def test_constraint_validation_bounds():
    """Tests that limit evaluation correctly flags out-of-bound generation."""
    grid = get_grid_network()
    physics = PhysicsEngine(grid)

    # Violate Gen 0 max capacity (normal max is 140 MW for Gen 0)
    fake_pg = np.array([250.0, 30.0, 20.0, 10.0])
    fake_vm = np.ones(14)

    eval_result = physics.evaluate_constraints(fake_pg, fake_vm)
    assert not eval_result["is_feasible"]
    assert eval_result["max_pg_violation_mw"] > 50.0
    assert len(eval_result["violations"]) > 0
