"""
Linearized convex DC-OPF baseline solver.
"""

import time
import logging
from typing import Dict, Any
import numpy as np
import pandapower as pp
import pandapower.networks as pn
from solvers.power_flow.grid_loader import get_grid_network

logging.getLogger("pandapower").setLevel(logging.ERROR)


class DCOPFRunner:
    """Executes convex DC Optimal Power Flow assuming lossless lines & nominal voltage."""

    def __init__(self):
        self.grid = get_grid_network()

    def solve(self, pd_mw: np.ndarray, qd_mvar: np.ndarray = None) -> Dict[str, Any]:
        """
        Solves linearized convex DC-OPF on IEEE 14-bus.
        """
        net = pn.case14()
        net.load.p_mw = pd_mw
        if qd_mvar is not None:
            net.load.q_mvar = qd_mvar

        t0 = time.perf_counter()
        try:
            pp.rundcopp(net)
            converged = True
        except Exception as err:
            return {
                "converged": False,
                "error": str(err),
                "solve_time_ms": (time.perf_counter() - t0) * 1e3,
            }

        solve_time_ms = (time.perf_counter() - t0) * 1e3

        pg = net.res_gen.p_mw.values.copy()
        pext = net.res_ext_grid.p_mw.values.copy()
        va = net.res_bus.va_degree.values.copy()
        # In DC-OPF, voltages are assumed fixed at 1.0 pu and Q is ignored
        vm = np.ones(len(net.bus), dtype=float)
        qg = np.zeros(len(pg), dtype=float)
        qext = np.zeros(len(pext), dtype=float)

        cost = float(self.grid.calculate_cost(pg, pext)[0])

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
