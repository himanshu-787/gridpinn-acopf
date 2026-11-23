"""
Differentiable physics-informed loss functions for PyTorch training.
"""

from typing import Tuple
import torch
import torch.nn as nn
import numpy as np
from solvers.power_flow.grid_loader import GridNetwork


class PhysicsLoss(nn.Module):
    """Computes active/reactive power balance and generator limit violation losses."""

    def __init__(self, grid: GridNetwork, y_mean: torch.Tensor, y_std: torch.Tensor, col_names: list):
        super().__init__()
        self.grid = grid
        self.register_buffer("y_mean", y_mean)
        self.register_buffer("y_std", y_std)

        self.I_pg = [i for i, c in enumerate(col_names) if c.startswith("pg_")]
        self.I_qg = [i for i, c in enumerate(col_names) if c.startswith("qg_")]
        self.I_pe = [i for i, c in enumerate(col_names) if c.startswith("pgext_")]
        self.I_qe = [i for i, c in enumerate(col_names) if c.startswith("qgext_")]
        self.I_vm = [i for i, c in enumerate(col_names) if c.startswith("vm_")]
        self.I_va = [i for i, c in enumerate(col_names) if c.startswith("va_")]

    def denormalize(self, y_norm: torch.Tensor) -> torch.Tensor:
        return y_norm * self.y_std + self.y_mean

    def forward(
        self,
        y_pred_norm: torch.Tensor,
        x_raw_mw: torch.Tensor,
        lam_pb: float = 0.1,
        lam_lim: float = 100.0,
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Calculates physics loss components in engineering units (MW^2 / MVAr^2).
        Returns total_physics_loss, p_residual_loss, limit_loss.
        """
        y_full = self.denormalize(y_pred_norm)

        nl = len(self.grid.net.load)
        pd_raw = x_raw_mw[:, :nl]
        qd_raw = x_raw_mw[:, nl:]

        pg = y_full[:, self.I_pg]
        qg = y_full[:, self.I_qg]
        pe = y_full[:, self.I_pe]
        qe = y_full[:, self.I_qe]
        vm = y_full[:, self.I_vm]
        va = y_full[:, self.I_va]

        # Complex polar voltage
        V = torch.polar(vm, va * (np.pi / 180.0))
        # Network transmission power flow injection in pu
        S_flow = V * torch.conj(V @ self.grid.ybus_tensor.T)

        Pinj = (pg @ self.grid.Mg.T + pe @ self.grid.Me.T - pd_raw @ self.grid.Ml.T) / self.grid.base_mva
        Qinj = (qg @ self.grid.Mg.T + qe @ self.grid.Me.T - qd_raw @ self.grid.Ml.T) / self.grid.base_mva

        rp_pu = S_flow.real - Pinj
        rq_pu = S_flow.imag - Qinj

        # Residual loss in MW^2 and MVAr^2
        rp_mw = rp_pu * self.grid.base_mva
        rq_mvar = rq_pu * self.grid.base_mva
        loss_pb = ((rp_mw ** 2).mean() + (rq_mvar ** 2).mean())

        # Generator capacity limit loss
        over = torch.relu(pg - self.grid.pg_max) + torch.relu(self.grid.pg_min - pg)
        loss_lim = (over ** 2).mean()

        total_loss = lam_pb * loss_pb + lam_lim * loss_lim
        return total_loss, loss_pb, loss_lim
