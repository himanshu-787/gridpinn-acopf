"""
AC-OPF solver module wrapping pandapower non-linear interior-point optimization.
"""

import time
import logging
from typing import Dict, Any, Optional
import numpy as np
import pandapower as pp
import pandapower.networks as pn
from solvers.power_flow.grid_loader import get_grid_network

logging.getLogger("pandapower").setLevel(logging.ERROR)


class ACOPFRunner:
    """Solves exact non-linear AC Optimal Power Flow on IEEE 14-bus."""

    def __init__(self):
        self.grid = get_grid_network()

    def solve(self, pd_mw: np.ndarray, qd_mvar: np.ndarray) -> Dict[str, Any]:
        """
        Executes exact non-linear AC-OPF for the specified loads.
        Returns dispatch, voltages, total cost, and execution duration.
        """
        net = pn.case14()
        net.load.p_mw = pd_mw
        net.load.q_mvar = qd_mvar

        t0 = time.perf_counter()
        converged = True
        try:
            pp.runopp(net)
        except Exception as err:
            converged = False
            return {
                "converged": False,
                "error": str(err),
                "solve_time_ms": (time.perf_counter() - t0) * 1e3,
            }

        solve_time_ms = (time.perf_counter() - t0) * 1e3

        pg = net.res_gen.p_mw.values.copy()
        qg = net.res_gen.q_mvar.values.copy()
        pext = net.res_ext_grid.p_mw.values.copy()
        qext = net.res_ext_grid.q_mvar.values.copy()
        vm = net.res_bus.vm_pu.values.copy()
        va = net.res_bus.va_degree.values.copy()
        cost = float(net.res_cost)

        return {
            "converged": True,
            "generators_p_mw": pg.tolist(),
            "generators_q_mvar": qg.tolist(),
            "slack_p_mw": pext.tolist(),
            "slack_q_mvar": qext.tolist(),
            "voltages_vm_pu": vm.tolist(),
            "voltages_va_degree": va.tolist(),
            "total_cost": cost,
            "solve_time_ms": solve_time_ms,
        }
