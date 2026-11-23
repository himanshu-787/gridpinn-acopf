"""
PyTorch neural network architecture for OPF dispatch prediction.
"""

from typing import Dict, Any, Tuple
import torch
import torch.nn as nn
import numpy as np


class OPFNet(nn.Module):
    """Multi-Layer Perceptron (MLP) predicting operating variables from bus loads."""

    def __init__(self, in_features: int = 22, out_features: int = 38, hidden_dim: int = 128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, out_features),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class OPFModelWrapper:
    """Wraps OPFNet with feature normalization and output denormalization."""

    def __init__(
        self,
        model: OPFNet,
        x_mean: np.ndarray,
        x_std: np.ndarray,
        y_mean: np.ndarray,
        y_std: np.ndarray,
        col_names: list,
    ):
        self.model = model
        self.model.eval()
        
        self.x_mean = torch.tensor(x_mean, dtype=torch.float32)
        self.x_std = torch.tensor(x_std + 1e-8, dtype=torch.float32)
        self.y_mean = torch.tensor(y_mean, dtype=torch.float32)
        self.y_std = torch.tensor(y_std + 1e-8, dtype=torch.float32)
        self.col_names = col_names

        # Index lookups
        self.I_pg = [i for i, c in enumerate(col_names) if c.startswith("pg_")]
        self.I_qg = [i for i, c in enumerate(col_names) if c.startswith("qg_")]
        self.I_pe = [i for i, c in enumerate(col_names) if c.startswith("pgext_")]
        self.I_qe = [i for i, c in enumerate(col_names) if c.startswith("qgext_")]
        self.I_vm = [i for i, c in enumerate(col_names) if c.startswith("vm_")]
        self.I_va = [i for i, c in enumerate(col_names) if c.startswith("va_")]

    def predict(self, pd_mw: np.ndarray, qd_mvar: np.ndarray) -> Dict[str, np.ndarray]:
        """Runs fast inference and denormalizes predictions into physical engineering units."""
        if pd_mw.ndim == 1:
            pd_mw = pd_mw[None, :]
            qd_mvar = qd_mvar[None, :]

        x_raw = np.hstack([pd_mw, qd_mvar]).astype(np.float32)
        x_tensor = torch.tensor(x_raw)
        x_norm = (x_tensor - self.x_mean) / self.x_std

        with torch.no_grad():
            out_norm = self.model(x_norm)
            out_raw = (out_norm * self.y_std + self.y_mean).numpy()

        return {
            "generators_p_mw": out_raw[:, self.I_pg],
            "generators_q_mvar": out_raw[:, self.I_qg],
            "slack_p_mw": out_raw[:, self.I_pe],
            "slack_q_mvar": out_raw[:, self.I_qe],
            "voltages_vm_pu": out_raw[:, self.I_vm],
            "voltages_va_degree": out_raw[:, self.I_va],
            "full_output": out_raw,
        }
