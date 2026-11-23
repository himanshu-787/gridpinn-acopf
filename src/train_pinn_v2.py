import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import pandapower as pp
import pandapower.networks as pn

# ---------- 1. Data ----------
df = pd.read_csv("data/opf_data.csv")
need = ["pgext_0", "qgext_0", "qg_0", "va_0"]
assert all(c in df.columns for c in need), "generate_data.py dobara chalao (naye columns missing)"

in_cols = [c for c in df.columns if c.startswith(("pd_", "qd_"))]
out_cols = [c for c in df.columns if c.startswith(("pg_", "qg_", "pgext_", "qgext_", "vm_", "va_"))]
col = lambda pre: [i for i, c in enumerate(out_cols) if c.startswith(pre)]
I_pg, I_qg, I_pe, I_qe, I_vm, I_va = (col(p) for p in ["pg_", "qg_", "pgext_", "qgext_", "vm_", "va_"])

X = df[in_cols].values.astype(np.float32)
Y = df[out_cols].values.astype(np.float32)
n = len(df)
idx = np.random.RandomState(0).permutation(n)
tr, te = idx[: int(0.8 * n)], idx[int(0.8 * n):]
x_mu, x_sd = X[tr].mean(0), X[tr].std(0) + 1e-8
y_mu, y_sd = Y[tr].mean(0), Y[tr].std(0) + 1e-8
Xn = torch.tensor((X - x_mu) / x_sd)
Yn = torch.tensor((Y - y_mu) / y_sd)
y_mu_t, y_sd_t = torch.tensor(y_mu), torch.tensor(y_sd)

# ---------- 2. Grid: Ybus aur bus mapping ----------
net = pn.case14()
pp.runpp(net)                                   # sirf Ybus nikalne ke liye
ppc = net._ppc
base = float(ppc["baseMVA"])
Ybus = ppc["internal"]["Ybus"].toarray()
lookup = net._pd2ppc_lookups["bus"]
ppc_idx = lookup[net.bus.index.values]          # pandapower bus -> ppc bus
Yb = torch.tensor(Ybus[np.ix_(ppc_idx, ppc_idx)], dtype=torch.complex64)

nb = len(net.bus)
pos = {b: i for i, b in enumerate(net.bus.index)}
def incidence(buses):
    M = np.zeros((nb, len(buses)), dtype=np.float32)
    for j, b in enumerate(buses):
        M[pos[b], j] = 1.0
    return torch.tensor(M)
Mg, Me, Ml = incidence(net.gen.bus.values), incidence(net.ext_grid.bus.values), incidence(net.load.bus.values)

pg_min = torch.tensor(net.gen.min_p_mw.values, dtype=torch.float32)
pg_max = torch.tensor(net.gen.max_p_mw.values, dtype=torch.float32)

# ---------- 3. Physics ----------
def split(Yfull, Xin):
    """Yfull: (B, outputs) MW/MVAr/pu/degree units me; Xin: (B, inputs) MW/MVAr"""
    nl = len(net.load)
    pd_, qd_ = Xin[:, :nl], Xin[:, nl:]
    return (Yfull[:, I_pg], Yfull[:, I_qg], Yfull[:, I_pe], Yfull[:, I_qe],
            Yfull[:, I_vm], Yfull[:, I_va], pd_, qd_)

def residual_pu(Yfull, Xin):
    pg, qg, pe, qe, vm, va, pd_, qd_ = split(Yfull, Xin)
    V = torch.polar(vm, va * np.pi / 180.0)               # complex voltage
    S = V * torch.conj(V @ Yb.T)                          # bus injection (pu)
    Pinj = (pg @ Mg.T + pe @ Me.T - pd_ @ Ml.T) / base
    Qinj = (qg @ Mg.T + qe @ Me.T - qd_ @ Ml.T) / base
    return S.real - Pinj, S.imag - Qinj

def denorm(out_n):
    return out_n * y_sd_t + y_mu_t

def limit_penalty(Yfull):
    pg = Yfull[:, I_pg]
    over = torch.relu(pg - pg_max) + torch.relu(pg_min - pg)
    return (over ** 2).mean()

# ---------- 4. Sanity check: ground truth ka residual ~0 hona chahiye ----------
with torch.no_grad():
    rp, rq = residual_pu(torch.tensor(Y[te]), torch.tensor(X[te]))
print(f"[Sanity] Ground truth max P residual: {rp.abs().max().item()*base:.5f} MW "
      f"| max Q residual: {rq.abs().max().item()*base:.5f} MVAr")
print("         (agar ye 0.1 se bada hai toh Ybus/mapping me galti hai, aage mat badho)\n")

# ---------- 5. Training ----------
def train(lam_pb, lam_lim, epochs=500, seed=42):
    torch.manual_seed(seed)
    model = nn.Sequential(
        nn.Linear(X.shape[1], 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, Y.shape[1]),
    )
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    mse = nn.MSELoss()
    Xtr, Ytr, Xraw = Xn[tr], Yn[tr], torch.tensor(X[tr])
    for _ in range(epochs):
        opt.zero_grad()
        out = model(Xtr)
        loss = mse(out, Ytr)
        if lam_pb > 0 or lam_lim > 0:
            full = denorm(out)
            if lam_pb > 0:
                rp, rq = residual_pu(full, Xraw)
                loss = loss + lam_pb * ((rp ** 2).mean() + (rq ** 2).mean())
            if lam_lim > 0:
                loss = loss + lam_lim * limit_penalty(full)
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        return denorm(model(Xn[te])).numpy()

# ---------- 6. Report ----------
def report(name, pred):
    true = Y[te]
    mae = np.abs(pred[:, I_pg] - true[:, I_pg]).mean()
    lo, hi = pg_min.numpy(), pg_max.numpy()
    v = np.maximum(lo - pred[:, I_pg], 0) + np.maximum(pred[:, I_pg] - hi, 0)
    with torch.no_grad():
        rp, rq = residual_pu(torch.tensor(pred), torch.tensor(X[te]))
    rp, rq = rp.abs().numpy() * base, rq.abs().numpy() * base
    print(f"{name:<26} MAE {mae:.3f} | pg>0.5MW {(v.max(1)>0.5).mean()*100:4.1f}% "
          f"maxviol {v.max():.2f} | P-resid mean {rp.mean():.3f} max {rp.max():.2f} MW "
          f"| Q-resid mean {rq.mean():.3f}")

print("--- Test set results (MW units) ---")
base_pred = train(0, 0)
report("NN (lam=0)", base_pred)

clipped = base_pred.copy()
clipped[:, I_pg] = np.clip(clipped[:, I_pg], pg_min.numpy(), pg_max.numpy())
report("NN + clipping", clipped)

for lam_pb in [10, 100, 1000, 10000]:
    report(f"PINN pb={lam_pb}, lim=100", train(lam_pb, 100))