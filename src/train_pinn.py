import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import pandapower.networks as pn

# 1. Data (train_nn.py jaisa hi)
df = pd.read_csv("data/opf_data.csv")
in_cols = [c for c in df.columns if c.startswith(("pd_", "qd_"))]
out_cols = [c for c in df.columns if c.startswith(("pg_", "vm_"))]
X = df[in_cols].values.astype(np.float32)
Y = df[out_cols].values.astype(np.float32)

n = len(df)
idx = np.random.RandomState(0).permutation(n)
tr, te = idx[: int(0.8 * n)], idx[int(0.8 * n):]

x_mu, x_sd = X[tr].mean(0), X[tr].std(0) + 1e-8
y_mu, y_sd = Y[tr].mean(0), Y[tr].std(0) + 1e-8
Xn = torch.tensor((X - x_mu) / x_sd)
Yn = torch.tensor((Y - y_mu) / y_sd)

pg_idx = [i for i, c in enumerate(out_cols) if c.startswith("pg_")]
vm_idx = [i for i, c in enumerate(out_cols) if c.startswith("vm_")]

net = pn.case14()
pg_min = torch.tensor(net.gen.min_p_mw.values, dtype=torch.float32)
pg_max = torch.tensor(net.gen.max_p_mw.values, dtype=torch.float32)
y_mu_t = torch.tensor(y_mu)
y_sd_t = torch.tensor(y_sd)

def limit_penalty(pred_n):
    # normalized output ko wapas MW me badlo, phir limit se bahar gaye hisse ko naapo
    pred = pred_n * y_sd_t + y_mu_t
    pg = pred[:, pg_idx]
    over = torch.relu(pg - pg_max) + torch.relu(pg_min - pg)
    return (over ** 2).mean()

def train(lam, epochs=500, seed=42):
    torch.manual_seed(seed)
    model = nn.Sequential(
        nn.Linear(X.shape[1], 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, Y.shape[1]),
    )
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    mse = nn.MSELoss()
    for _ in range(epochs):
        opt.zero_grad()
        out = model(Xn[tr])
        loss = mse(out, Yn[tr]) + lam * limit_penalty(out)
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        return model(Xn[te]).numpy() * y_sd + y_mu

def violation(pg):
    lo, hi = pg_min.numpy(), pg_max.numpy()
    return np.maximum(lo - pg, 0) + np.maximum(pg - hi, 0)

def report(name, pred):
    true = Y[te]
    mae = np.abs(pred[:, pg_idx] - true[:, pg_idx]).mean()
    v = violation(pred[:, pg_idx])
    print(f"{name:<22} MAE {mae:.4f} MW | >0.5MW: {(v.max(1) > 0.5).mean()*100:4.1f}% "
          f"| max viol {v.max():.4f} MW")

print("--- pg (generator) results, test set ---")
results = {}
for lam in [0, 1, 10, 100, 1000]:
    pred = train(lam)
    results[lam] = pred
    report(f"NN, lambda={lam}", pred)

# Seedha clipping bhi try karo: sabse simple "fix"
clipped = results[0].copy()
clipped[:, pg_idx] = np.clip(clipped[:, pg_idx], pg_min.numpy(), pg_max.numpy())
report("NN + clipping", clipped)