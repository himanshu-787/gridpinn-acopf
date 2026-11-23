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

# ---------- 5. Training (physics loss ab MW^2 me, taaki scale sahi ho) ----------
def train(lam_pb, lam_lim, tr_idx, epochs=500, seed=0):
    torch.manual_seed(seed)
    model = nn.Sequential(
        nn.Linear(X.shape[1], 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, Y.shape[1]),
    )
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    mse = nn.MSELoss()
    Xtr, Ytr, Xraw = Xn[tr_idx], Yn[tr_idx], torch.tensor(X[tr_idx])
    for _ in range(epochs):
        opt.zero_grad()
        out = model(Xtr)
        loss = mse(out, Ytr)
        if lam_pb > 0 or lam_lim > 0:
            full = denorm(out)
            if lam_pb > 0:
                rp, rq = residual_pu(full, Xraw)
                loss = loss + lam_pb * (((rp * base) ** 2).mean() + ((rq * base) ** 2).mean())
            if lam_lim > 0:
                loss = loss + lam_lim * limit_penalty(full)
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        return denorm(model(Xn[te])).numpy()

def metrics(pred):
    true = Y[te]
    mae = np.abs(pred[:, I_pg] - true[:, I_pg]).mean()
    lo, hi = pg_min.numpy(), pg_max.numpy()
    v = np.maximum(lo - pred[:, I_pg], 0) + np.maximum(pred[:, I_pg] - hi, 0)
    with torch.no_grad():
        rp, _ = residual_pu(torch.tensor(pred), torch.tensor(X[te]))
    return mae, v.max(), rp.abs().mean().item() * base

# ---------- 6. Augmented Lagrangian training ----------
def train_al(rho, lam_lim, tr_idx, epochs=500, seed=0, dual_every=25):
    torch.manual_seed(seed)
    model = nn.Sequential(
        nn.Linear(X.shape[1], 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, Y.shape[1]),
    )
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    mse = nn.MSELoss()
    Xtr, Ytr, Xraw = Xn[tr_idx], Yn[tr_idx], torch.tensor(X[tr_idx])
    mu_p = torch.zeros(len(tr_idx), nb)
    mu_q = torch.zeros(len(tr_idx), nb)
    for ep in range(epochs):
        opt.zero_grad()
        out = model(Xtr)
        full = denorm(out)
        rp, rq = residual_pu(full, Xraw)
        rp, rq = rp * base, rq * base                       # MW / MVAr
        loss = mse(out, Ytr) + lam_lim * limit_penalty(full)
        loss = loss + (mu_p * rp).mean() + (mu_q * rq).mean() \
                    + 0.5 * rho * ((rp ** 2).mean() + (rq ** 2).mean())
        loss.backward()
        opt.step()
        if (ep + 1) % dual_every == 0:                      # dual ascent
            mu_p = mu_p + rho * rp.detach()
            mu_q = mu_q + rho * rq.detach()
    with torch.no_grad():
        f_tr = denorm(model(Xtr))
        rp_tr, _ = residual_pu(f_tr, Xraw)
        print(f"   [AL rho={rho}] train P-resid {rp_tr.abs().mean().item()*base:.3f}")
    model.eval()
    with torch.no_grad():
        return denorm(model(Xn[te])).numpy()

# ---------- 7. Experiment ----------
import matplotlib.pyplot as plt

configs = [
    ("NN",           "pen", 0),
    ("penalty 0.1",  "pen", 0.1),
    ("penalty 1",    "pen", 1),
    ("AL rho=0.1",   "al",  0.1),
    ("AL rho=1",     "al",  1),
]
fig, ax = plt.subplots(figsize=(6.5, 4.8))
for n_tr in [200, 2400]:
    print(f"\n=== train size {n_tr} (3 seeds, mean ± std) ===")
    pts = {}
    for name, kind, val in configs:
        r = []
        for seed in range(3):
            sub = np.random.RandomState(seed).permutation(tr)[:n_tr]
            if kind == "pen":
                pred = train(val, 100 if val > 0 else 0, sub, seed=seed)
            else:
                pred = train_al(val, 100, sub, seed=seed)
            r.append(metrics(pred))
        a = np.array(r)
        pts[name] = a.mean(0)
        print(f"{name:<13} MAE {a[:,0].mean():.3f}±{a[:,0].std():.3f} | "
              f"maxviol {a[:,1].mean():.2f} | P-resid {a[:,2].mean():.3f}±{a[:,2].std():.3f}")
    for name, p in pts.items():
        mk = "o" if name.startswith("penalty") or name == "NN" else "s"
        ax.scatter(p[0], p[2], marker=mk, label=f"{name} (n={n_tr})")

ax.set_xlabel("Generator MAE (MW)")
ax.set_ylabel("Mean P-residual (MW)")
ax.set_title("Penalty vs Augmented Lagrangian")
ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig("results/auglag.png", dpi=150)
print("Saved results/auglag.png")