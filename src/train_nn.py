import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import pandapower.networks as pn

torch.manual_seed(42)

# 1. Data load
df = pd.read_csv("data/opf_data.csv")
in_cols = [c for c in df.columns if c.startswith(("pd_", "qd_"))]
out_cols = [c for c in df.columns if c.startswith(("pg_", "vm_"))]

X = df[in_cols].values.astype(np.float32)
Y = df[out_cols].values.astype(np.float32)

# 2. Train/test split (80/20)
n = len(df)
idx = np.random.RandomState(0).permutation(n)
tr, te = idx[: int(0.8 * n)], idx[int(0.8 * n):]

# 3. Normalize (train ke stats se)
x_mu, x_sd = X[tr].mean(0), X[tr].std(0) + 1e-8
y_mu, y_sd = Y[tr].mean(0), Y[tr].std(0) + 1e-8
Xn = torch.tensor((X - x_mu) / x_sd)
Yn = torch.tensor((Y - y_mu) / y_sd)

# 4. Model
model = nn.Sequential(
    nn.Linear(X.shape[1], 128), nn.ReLU(),
    nn.Linear(128, 128), nn.ReLU(),
    nn.Linear(128, Y.shape[1]),
)
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()

# 5. Training
for epoch in range(300):
    model.train()
    opt.zero_grad()
    loss = loss_fn(model(Xn[tr]), Yn[tr])
    loss.backward()
    opt.step()
    if epoch % 50 == 0:
        print(f"epoch {epoch}  train loss {loss.item():.4f}")

# 6. Evaluate
model.eval()
with torch.no_grad():
    pred = model(Xn[te]).numpy() * y_sd + y_mu
true = Y[te]

pg_idx = [i for i, c in enumerate(out_cols) if c.startswith("pg_")]
vm_idx = [i for i, c in enumerate(out_cols) if c.startswith("vm_")]

print("\n--- Accuracy (test set) ---")
print("Generator MAE (MW):", np.abs(pred[:, pg_idx] - true[:, pg_idx]).mean())
print("Voltage MAE (pu):  ", np.abs(pred[:, vm_idx] - true[:, vm_idx]).mean())

# 7. Constraint violation (behtar tareeka)
net = pn.case14()
pg_min, pg_max = net.gen.min_p_mw.values, net.gen.max_p_mw.values
vm_min, vm_max = net.bus.min_vm_pu.values, net.bus.max_vm_pu.values

def violation_amount(v, lo, hi):
    # limit se kitna bahar gaya (andar hai toh 0)
    return np.maximum(lo - v, 0) + np.maximum(v - hi, 0)

def report(name, pg, vm, tol_pg=0.5, tol_vm=1e-3):
    pg_v = violation_amount(pg, pg_min, pg_max)
    vm_v = violation_amount(vm, vm_min, vm_max)
    print(f"\n[{name}]")
    print(f"  Strict violation  -> pg: {(pg_v.max(1) > 0).mean()*100:.1f}%  vm: {(vm_v.max(1) > 0).mean()*100:.1f}%")
    print(f"  Beyond tolerance  -> pg(>{tol_pg} MW): {(pg_v.max(1) > tol_pg).mean()*100:.1f}%  vm(>{tol_vm} pu): {(vm_v.max(1) > tol_vm).mean()*100:.1f}%")
    print(f"  Max violation     -> pg: {pg_v.max():.4f} MW   vm: {vm_v.max():.6f} pu")

report("NN prediction", pred[:, pg_idx], pred[:, vm_idx])
report("Asli OPF (ground truth)", true[:, pg_idx], true[:, vm_idx])