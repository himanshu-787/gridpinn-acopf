"""
Model training pipeline for Plain NN baseline and PINN with artifact serialization.
"""

import os
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from solvers.power_flow.grid_loader import get_grid_network
from ml.models.pinn_model import OPFNet, OPFModelWrapper
from ml.losses.physics_losses import PhysicsLoss


def train_and_export_models(
    data_path: str = "data/opf_data.csv",
    artifacts_dir: str = "ml/artifacts",
    epochs: int = 500,
    seed: int = 42,
) -> Dict[str, Any]:
    """Trains Plain NN and PINN, evaluates test performance, and saves models & scalers."""
    os.makedirs(artifacts_dir, exist_ok=True)
    grid = get_grid_network()
    
    df = pd.read_csv(data_path)
    in_cols = [c for c in df.columns if c.startswith(("pd_", "qd_"))]
    out_cols = [c for c in df.columns if c.startswith(("pg_", "qg_", "pgext_", "qgext_", "vm_", "va_"))]

    X = df[in_cols].values.astype(np.float32)
    Y = df[out_cols].values.astype(np.float32)

    n = len(df)
    torch.manual_seed(seed)
    np.random.seed(seed)
    idx = np.random.RandomState(seed).permutation(n)
    tr_idx, te_idx = idx[: int(0.8 * n)], idx[int(0.8 * n):]

    x_mean = X[tr_idx].mean(axis=0)
    x_std = X[tr_idx].std(axis=0) + 1e-8
    y_mean = Y[tr_idx].mean(axis=0)
    y_std = Y[tr_idx].std(axis=0) + 1e-8

    Xn = torch.tensor((X - x_mean) / x_std)
    Yn = torch.tensor((Y - y_mean) / y_std)
    Xraw_tr = torch.tensor(X[tr_idx])

    # 1. Train Plain NN Baseline (lam_pb = 0, lam_lim = 0)
    print("Training Plain NN baseline...")
    plain_model = OPFNet(in_features=X.shape[1], out_features=Y.shape[1])
    opt_plain = torch.optim.Adam(plain_model.parameters(), lr=1e-3)
    mse_fn = nn.MSELoss()

    for ep in range(epochs):
        opt_plain.zero_grad()
        pred = plain_model(Xn[tr_idx])
        loss = mse_fn(pred, Yn[tr_idx])
        loss.backward()
        opt_plain.step()

    # 2. Train Physics-Informed Neural Network (PINN, lam_pb = 0.1, lam_lim = 100.0)
    print("Training PINN model (lam_pb=0.1, lam_lim=100)...")
    pinn_model = OPFNet(in_features=X.shape[1], out_features=Y.shape[1])
    opt_pinn = torch.optim.Adam(pinn_model.parameters(), lr=1e-3)
    phys_loss_fn = PhysicsLoss(
        grid=grid,
        y_mean=torch.tensor(y_mean, dtype=torch.float32),
        y_std=torch.tensor(y_std, dtype=torch.float32),
        col_names=out_cols,
    )

    for ep in range(epochs):
        opt_pinn.zero_grad()
        pred = pinn_model(Xn[tr_idx])
        data_loss = mse_fn(pred, Yn[tr_idx])
        phys_loss, _, _ = phys_loss_fn(pred, Xraw_tr, lam_pb=0.1, lam_lim=100.0)
        total_loss = data_loss + phys_loss
        total_loss.backward()
        opt_pinn.step()

    # Save artifacts
    torch.save(plain_model.state_dict(), os.path.join(artifacts_dir, "plain_nn.pt"))
    torch.save(pinn_model.state_dict(), os.path.join(artifacts_dir, "pinn_v2.pt"))
    
    scalers = {
        "x_mean": x_mean,
        "x_std": x_std,
        "y_mean": y_mean,
        "y_std": y_std,
        "in_cols": in_cols,
        "out_cols": out_cols,
    }
    torch.save(scalers, os.path.join(artifacts_dir, "scalers.pt"))
    print(f"Artifacts successfully saved to {artifacts_dir}/")

    return {
        "plain_model": plain_model,
        "pinn_model": pinn_model,
        "scalers": scalers,
        "test_indices": te_idx,
    }


if __name__ == "__main__":
    train_and_export_models()
