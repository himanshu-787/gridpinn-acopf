import time
import logging
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import pandapower as pp
import pandapower.networks as pn
logging.getLogger("pandapower").setLevel(logging.ERROR)
torch.manual_seed(0)

# ---------- 1. Data ----------
df = pd.read_csv("data/opf_data.csv")
in_cols = [c for c in df.columns if c.startswith(("pd_", "qd_"))]
out_cols = [c for c in df.columns if c.startswith(("pg_", "vm_"))]
X = df[in_cols].values.astype(np.float32)
Y = df[out_cols].values.astype(np.float32)
idx = np.random.RandomState(0).permutation(len(df))
tr, te = idx[: int(0.8 * len(df))], idx[int(0.8 * len(df)):]

x_mu, x_sd = X[tr].mean(0), X[tr].std(0) + 1e-8
y_mu, y_sd = Y[tr].mean(0), Y[tr].std(0) + 1e-8
Xn = torch.tensor((X - x_mu) / x_sd)
Yn = torch.tensor((Y - y_mu) / y_sd)

# ---------- 2. NN training time ----------
model = nn.Sequential(nn.Linear(X.shape[1], 128), nn.ReLU(),
                      nn.Linear(128, 128), nn.ReLU(),
                      nn.Linear(128, Y.shape[1]))
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
t0 = time.perf_counter()
for _ in range(500):
    opt.zero_grad()
    loss = nn.functional.mse_loss(model(Xn[tr]), Yn[tr])
    loss.backward()
    opt.step()
t_train = time.perf_counter() - t0
model.eval()

# ---------- 3. NN inference: single sample (batch=1) ----------
K = 50
samples = Xn[te][:K]
with torch.no_grad():
    for _ in range(20):                       # warm-up
        model(samples[:1])
    t0 = time.perf_counter()
    for i in range(K):
        model(samples[i:i + 1])
    t_nn_single = (time.perf_counter() - t0) / K

    # batched: saare test scenarios ek saath
    t0 = time.perf_counter()
    for _ in range(20):
        model(Xn[te])
    t_nn_batch = (time.perf_counter() - t0) / 20 / len(te)

# ---------- 4. Solvers: AC-OPF aur DC-OPF ----------
def time_solver(fn, name):
    net = pn.case14()
    nl = len(net.load)
    ts = []
    for x in X[te][:K]:
        net.load.p_mw = x[:nl]
        net.load.q_mvar = x[nl:]
        t0 = time.perf_counter()
        try:
            fn(net)
        except Exception:
            continue
        ts.append(time.perf_counter() - t0)
    print(f"{name}: {len(ts)}/{K} solved")
    return np.mean(ts), np.std(ts)

t_ac, s_ac = time_solver(lambda n: pp.runopp(n), "AC-OPF (pandapower)")
t_dc, s_dc = time_solver(lambda n: pp.rundcopp(n), "DC-OPF (pandapower)")

# ---------- 5. Report ----------
print("\n--- Time per scenario (CPU, single machine) ---")
print(f"AC-OPF solver         : {t_ac*1e3:8.2f} ms  (±{s_ac*1e3:.2f})")
print(f"DC-OPF solver         : {t_dc*1e3:8.2f} ms  (±{s_dc*1e3:.2f})")
print(f"NN inference (batch 1): {t_nn_single*1e3:8.3f} ms")
print(f"NN inference (batched): {t_nn_batch*1e3:8.4f} ms per scenario")
print(f"\nSpeedup vs AC-OPF: {t_ac/t_nn_single:.0f}x (batch 1), {t_ac/t_nn_batch:.0f}x (batched)")

# ---------- 6. Break-even: training ka kharcha kitni queries me wapas aata hai ----------
t_data = 3000 * t_ac                          # 3000 AC-OPF solves ka andaaza
t_total_fixed = t_data + t_train
n_even = t_total_fixed / (t_ac - t_nn_single)
print(f"\nNN training time      : {t_train:.1f} s")
print(f"Data generation (3000 AC-OPF solves, estimated): {t_data:.0f} s")
print(f"Break-even: ~{n_even:,.0f} scenarios (iske baad NN total me sasta padta hai)")