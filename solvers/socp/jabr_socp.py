"""
Jabr Second-Order Cone Programming (SOCP) convex relaxation of AC-OPF using CVXPY.
Provides a mathematical lower bound on the true AC-OPF global minimum.
"""

import time
from typing import Dict, Any, Tuple, Optional
import numpy as np
import cvxpy as cp
from solvers.power_flow.grid_loader import get_grid_network


class SOCPRunner:
    """Solves the Jabr rotated second-order cone relaxation of AC-OPF."""

    def __init__(self):
        self.grid = get_grid_network()
        self.Y = self.grid.ybus
        self.G = self.Y.real
        self.B = self.Y.imag
        self.nb = self.grid.nb
        self.edges = [(i, k) for i in range(self.nb) for k in range(i + 1, self.nb) if abs(self.Y[i, k]) > 1e-9]

    def solve(self, pd_mw: np.ndarray, qd_mvar: np.ndarray) -> Dict[str, Any]:
        """
        Solves the SOCP relaxation:
        minimize   generation fuel cost
        subject to power flow equality in W variables, rotated cone constraints
        """
        t0 = time.perf_counter()
        
        w = cp.Variable(self.nb)
        wr = {e: cp.Variable() for e in self.edges}
        wi = {e: cp.Variable() for e in self.edges}
        
        ng = len(self.grid.net.gen)
        ne = len(self.grid.net.ext_grid)
        pg = cp.Variable(ng)
        qg = cp.Variable(ng)
        pe = cp.Variable(ne)
        qe = cp.Variable(ne)

        P = [self.G[i, i] * w[i] for i in range(self.nb)]
        Q = [-self.B[i, i] * w[i] for i in range(self.nb)]
        for (i, k) in self.edges:
            P[i] += self.G[i, k] * wr[(i, k)] + self.B[i, k] * wi[(i, k)]
            Q[i] += self.G[i, k] * wi[(i, k)] - self.B[i, k] * wr[(i, k)]
            P[k] += self.G[k, i] * wr[(i, k)] - self.B[k, i] * wi[(i, k)]
            Q[k] += -self.G[k, i] * wi[(i, k)] - self.B[k, i] * wr[(i, k)]

        vmin = self.grid.vm_min.numpy()
        vmax = self.grid.vm_max.numpy()
        g_pmin = self.grid.pg_min.numpy()
        g_pmax = self.grid.pg_max.numpy()

        cons = [
            cp.hstack(P) == (self.grid.Mg.numpy() @ pg + self.grid.Me.numpy() @ pe - self.grid.Ml.numpy() @ pd_mw) / self.grid.base_mva,
            cp.hstack(Q) == (self.grid.Mg.numpy() @ qg + self.grid.Me.numpy() @ qe - self.grid.Ml.numpy() @ qd_mvar) / self.grid.base_mva,
            w >= vmin ** 2,
            w <= vmax ** 2,
            pg >= g_pmin,
            pg <= g_pmax,
        ]

        # Rotated second-order cone: |W_ik|^2 <= W_ii * W_kk
        for (i, k) in self.edges:
            cons.append(
                cp.norm(cp.hstack([2 * wr[(i, k)], 2 * wi[(i, k)], w[i] - w[k]]), 2) <= w[i] + w[k]
            )

        # Quadratic generation cost
        cost = 0
        for _, r in self.grid.poly_cost.iterrows():
            if r["et"] == "gen":
                p = pg[self.grid.gen_pos[r["element"]]]
            elif r["et"] == "ext_grid":
                p = pe[self.grid.ext_pos[r["element"]]]
            else:
                continue
            cost += r["cp0_eur"] + r["cp1_eur_per_mw"] * p + r["cp2_eur_per_mw2"] * cp.square(p)

        prob = cp.Problem(cp.Minimize(cost), cons)
        try:
            prob.solve()
            solve_time_ms = (time.perf_counter() - t0) * 1e3
        except Exception as err:
            return {
                "converged": False,
                "error": str(err),
                "solve_time_ms": (time.perf_counter() - t0) * 1e3,
            }

        if prob.status not in ("optimal", "optimal_inaccurate"):
            return {
                "converged": False,
                "status": prob.status,
                "solve_time_ms": (time.perf_counter() - t0) * 1e3,
            }

        wv = w.value
        rank1_slack = max(
            1.0 - (wr[e].value ** 2 + wi[e].value ** 2) / (wv[e[0]] * wv[e[1]])
            for e in self.edges
        )

        return {
            "converged": True,
            "status": prob.status,
            "lower_bound_cost": float(prob.value),
            "rank1_slack": float(rank1_slack),
            "solve_time_ms": (time.perf_counter() - t0) * 1e3,
        }
