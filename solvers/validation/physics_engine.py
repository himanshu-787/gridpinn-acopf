"""
Independent physics engine for computing Kirchhoff power-balance residuals
and equipment constraint violations across AC power networks.
"""

from typing import Dict, Any, Tuple
import numpy as np
import torch
from solvers.power_flow.grid_loader import GridNetwork, get_grid_network


class PhysicsEngine:
    """Calculates active/reactive power residuals via Ybus and equipment limit breaches."""

    def __init__(self, grid: GridNetwork = None):
        self.grid = grid or get_grid_network()

    def compute_residuals(
        self,
        pg_mw: np.ndarray,
        qg_mvar: np.ndarray,
        pext_mw: np.ndarray,
        qext_mvar: np.ndarray,
        vm_pu: np.ndarray,
        va_degree: np.ndarray,
        pd_mw: np.ndarray,
        qd_mvar: np.ndarray,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes active (r_P in MW) and reactive (r_Q in MVAr) power-balance residuals
        at each of the 14 buses using the complex bus admittance matrix Ybus.
        """
        # Ensure 2D arrays: (Batch, N)
        if pg_mw.ndim == 1:
            pg_mw = pg_mw[None, :]
            qg_mvar = qg_mvar[None, :]
            pext_mw = pext_mw[None, :]
            qext_mvar = qext_mvar[None, :]
            vm_pu = vm_pu[None, :]
            va_degree = va_degree[None, :]
            pd_mw = pd_mw[None, :]
            qd_mvar = qd_mvar[None, :]

        # Convert to PyTorch tensors for vectorized complex matrix math
        t_pg = torch.tensor(pg_mw, dtype=torch.float32)
        t_qg = torch.tensor(qg_mvar, dtype=torch.float32)
        t_pe = torch.tensor(pext_mw, dtype=torch.float32)
        t_qe = torch.tensor(qext_mvar, dtype=torch.float32)
        t_vm = torch.tensor(vm_pu, dtype=torch.float32)
        t_va = torch.tensor(va_degree, dtype=torch.float32)
        t_pd = torch.tensor(pd_mw, dtype=torch.float32)
        t_qd = torch.tensor(qd_mvar, dtype=torch.float32)

        # Complex bus voltage in polar coordinates: V = |V| * exp(j * theta_rad)
        V = torch.polar(t_vm, t_va * np.pi / 180.0)

        # Injected complex power into network transmission lines: S_flow = V * conj(Ybus * V)
        # Note: (V @ Ybus.T) corresponds to matrix-vector multiplication for each batch
        I_inj = V @ self.grid.ybus_tensor.T
        S_flow = V * torch.conj(I_inj)

        # Net physical generation minus consumption injected at buses (in p.u.)
        Pinj = (t_pg @ self.grid.Mg.T + t_pe @ self.grid.Me.T - t_pd @ self.grid.Ml.T) / self.grid.base_mva
        Qinj = (t_qg @ self.grid.Mg.T + t_qe @ self.grid.Me.T - t_qd @ self.grid.Ml.T) / self.grid.base_mva

        # Residual = Network Flow - Net Generation Injection
        r_p_pu = S_flow.real - Pinj
        r_q_pu = S_flow.imag - Qinj

        # Scale back to engineering units: MW and MVAr
        r_p_mw = (r_p_pu.numpy() * self.grid.base_mva)
        r_q_mvar = (r_q_pu.numpy() * self.grid.base_mva)

        return r_p_mw, r_q_mvar

    def evaluate_constraints(
        self,
        pg_mw: np.ndarray,
        vm_pu: np.ndarray,
        tolerance_pg: float = 0.5,
        tolerance_vm: float = 0.005,
    ) -> Dict[str, Any]:
        """Checks generator limits and bus voltage band compliance."""
        if pg_mw.ndim == 1:
            pg_mw = pg_mw[None, :]
        if vm_pu.ndim == 1:
            vm_pu = vm_pu[None, :]

        pg_lo = self.grid.pg_min.numpy()
        pg_hi = self.grid.pg_max.numpy()
        vm_lo = self.grid.vm_min.numpy()
        vm_hi = self.grid.vm_max.numpy()

        pg_viol = np.maximum(pg_lo - pg_mw, 0) + np.maximum(pg_mw - pg_hi, 0)
        vm_viol = np.maximum(vm_lo - vm_pu, 0) + np.maximum(vm_pu - vm_hi, 0)

        max_pg_viol = float(np.max(pg_viol))
        max_vm_viol = float(np.max(vm_viol))

        is_feasible = (max_pg_viol <= tolerance_pg) and (max_vm_viol <= tolerance_vm)

        violations_list = []
        for i in range(pg_mw.shape[1]):
            if pg_viol[0, i] > 1e-4:
                violations_list.append({
                    "type": "generator_capacity",
                    "element": f"Gen_{i}",
                    "magnitude_mw": float(pg_viol[0, i]),
                    "min_limit_mw": float(pg_lo[i]),
                    "max_limit_mw": float(pg_hi[i]),
                    "predicted_mw": float(pg_mw[0, i]),
                })

        for i in range(vm_pu.shape[1]):
            if vm_viol[0, i] > 1e-4:
                violations_list.append({
                    "type": "bus_voltage",
                    "element": f"Bus_{i}",
                    "magnitude_pu": float(vm_viol[0, i]),
                    "min_limit_pu": float(vm_lo[i]),
                    "max_limit_pu": float(vm_hi[i]),
                    "predicted_pu": float(vm_pu[0, i]),
                })

        return {
            "is_feasible": is_feasible,
            "max_pg_violation_mw": max_pg_viol,
            "max_vm_violation_pu": max_vm_viol,
            "violations": violations_list,
        }
