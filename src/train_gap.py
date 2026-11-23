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

# ---------- 7. Cost function (pandapower ke poly_cost se) ----------
pc = net.poly_cost
gen_pos = {g: i for i, g in enumerate(net.gen.index)}
ext_pos = {g: i for i, g in enumerate(net.ext_grid.index)}

def total_cost(pg, pge):
    cost = np.zeros(len(pg))
    for _, r in pc.iterrows():
        if r["et"] == "gen":
            p = pg[:, gen_pos[r["element"]]]
        elif r["et"] == "ext_grid":
            p = pge[:, ext_pos[r["element"]]]
        else:
            continue
        cost += r["cp0_eur"] + r["cp1_eur_per_mw"] * p + r["cp2_eur_per_mw2"] * p ** 2
    return cost

true_cost = df["cost"].values[te]

# Sanity: ground truth dispatch ki cost, solver ki cost se match honi chahiye
chk = total_cost(Y[te][:, I_pg], Y[te][:, I_pe])
print(f"[Cost sanity] max |my cost - solver cost| = {np.abs(chk - true_cost).max():.4f}")
print("              (0.1 se bada ho toh cost function me galti hai, aage mat badho)\n")

def gap(pred):
    c = total_cost(pred[:, I_pg], pred[:, I_pe])
    g = (c - true_cost) / true_cost * 100
    return g.mean(), np.abs(g).mean()

# ---------- 8. Experiment ----------
pbs = [0, 0.03, 0.1, 1]
for n_tr in [200, 2400]:
    print(f"=== train size {n_tr} (3 seeds, mean) ===")
    res = {f"pb={pb}": [] for pb in pbs}
    res["NN+clip"] = []
    for seed in range(3):
        sub = np.random.RandomState(seed).permutation(tr)[:n_tr]
        for pb in pbs:
            lim = 100 if pb > 0 else 0
            pred = train(pb, lim, sub, seed=seed)
            res[f"pb={pb}"].append(gap(pred) + (metrics(pred)[0],))
            if pb == 0:
                c = pred.copy()
                c[:, I_pg] = np.clip(c[:, I_pg], pg_min.numpy(), pg_max.numpy())
                res["NN+clip"].append(gap(c) + (metrics(c)[0],))
    for k, v in res.items():
        a = np.array(v).mean(0)
        print(f"{k:<10} signed gap {a[0]:+.3f}% | |gap| {a[1]:.3f}% | MAE {a[2]:.3f} MW")
    print()