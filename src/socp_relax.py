import logging
import numpy as np
import cvxpy as cp
import networkx as nx
import pandapower as pp
import pandapower.networks as pn

logging.getLogger("pandapower").setLevel(logging.ERROR)

# ---------- 1. Grid data ----------
net = pn.case14()
pp.runpp(net)                                    # Ybus nikalne ke liye
base = float(net._ppc["baseMVA"])
Ybus = net._ppc["internal"]["Ybus"].toarray()
idx = net._pd2ppc_lookups["bus"][net.bus.index.values]
Y = Ybus[np.ix_(idx, idx)]
G, B = Y.real, Y.imag
nb = len(net.bus)
pos = {b: i for i, b in enumerate(net.bus.index)}

p0 = net.load.p_mw.values.copy()
q0 = net.load.q_mvar.values.copy()

# Voltage limits wahi lo jo AC solver ne use ki
pp.runopp(net)
idx2 = net._pd2ppc_lookups["bus"][net.bus.index.values]
vmax = net._ppc["bus"][idx2, 11]
vmin = net._ppc["bus"][idx2, 12]
print("Voltage limits (min/max):", vmin.min(), vmax.max())


def incidence(buses):
    M = np.zeros((nb, len(buses)))
    for j, b in enumerate(buses):
        M[pos[b], j] = 1.0
    return M


Mg = incidence(net.gen.bus.values)
Me = incidence(net.ext_grid.bus.values)
Ml = incidence(net.load.bus.values)
ng, ne = len(net.gen), len(net.ext_grid)


def lim(df, col, default):
    v = df[col].values.astype(float) if col in df.columns else np.full(len(df), np.nan)
    return np.where(np.isnan(v), default, v)


g_pmin, g_pmax = lim(net.gen, "min_p_mw", -1e4), lim(net.gen, "max_p_mw", 1e4)
g_qmin, g_qmax = lim(net.gen, "min_q_mvar", -1e4), lim(net.gen, "max_q_mvar", 1e4)
e_pmin, e_pmax = lim(net.ext_grid, "min_p_mw", -1e4), lim(net.ext_grid, "max_p_mw", 1e4)
e_qmin, e_qmax = lim(net.ext_grid, "min_q_mvar", -1e4), lim(net.ext_grid, "max_q_mvar", 1e4)

gen_pos = {g: i for i, g in enumerate(net.gen.index)}
ext_pos = {g: i for i, g in enumerate(net.ext_grid.index)}
pc = net.poly_cost
edges = [(i, k) for i in range(nb) for k in range(i + 1, nb) if abs(Y[i, k]) > 1e-9]

# Graph ek baar hi banao (cycle basis har case me same rahega)
Gx = nx.Graph()
Gx.add_edges_from(edges)
cycles = nx.cycle_basis(Gx)


# ---------- 2. SOCP relaxation ----------
def socp(pd_mw, qd_mvar):
    w = cp.Variable(nb)                                   # |V_i|^2
    wr = {e: cp.Variable() for e in edges}                # Re(V_i V_k*)
    wi = {e: cp.Variable() for e in edges}                # Im(V_i V_k*)
    pg, qg = cp.Variable(ng), cp.Variable(ng)
    pe, qe = cp.Variable(ne), cp.Variable(ne)

    P = [G[i, i] * w[i] for i in range(nb)]
    Q = [-B[i, i] * w[i] for i in range(nb)]
    for (i, k) in edges:
        P[i] += G[i, k] * wr[(i, k)] + B[i, k] * wi[(i, k)]
        Q[i] += G[i, k] * wi[(i, k)] - B[i, k] * wr[(i, k)]
        P[k] += G[k, i] * wr[(i, k)] - B[k, i] * wi[(i, k)]
        Q[k] += -G[k, i] * wi[(i, k)] - B[k, i] * wr[(i, k)]

    cons = [
        cp.hstack(P) == (Mg @ pg + Me @ pe - Ml @ pd_mw) / base,
        cp.hstack(Q) == (Mg @ qg + Me @ qe - Ml @ qd_mvar) / base,
        w >= vmin ** 2, w <= vmax ** 2,
        pg >= g_pmin, pg <= g_pmax, qg >= g_qmin, qg <= g_qmax,
        pe >= e_pmin, pe <= e_pmax, qe >= e_qmin, qe <= e_qmax,
    ]
    for (i, k) in edges:      # |W_ik|^2 <= W_ii W_kk  (rotated SOC)
        cons.append(cp.norm(cp.hstack([2 * wr[(i, k)], 2 * wi[(i, k)], w[i] - w[k]]), 2)
                    <= w[i] + w[k])

    cost = 0
    for _, r in pc.iterrows():
        if r["et"] == "gen":
            p = pg[gen_pos[r["element"]]]
        elif r["et"] == "ext_grid":
            p = pe[ext_pos[r["element"]]]
        else:
            continue
        cost += r["cp0_eur"] + r["cp1_eur_per_mw"] * p + r["cp2_eur_per_mw2"] * cp.square(p)

    prob = cp.Problem(cp.Minimize(cost), cons)
    prob.solve()
    if prob.status not in ("optimal", "optimal_inaccurate"):
        return None, prob.status, None, None

    # rank-1 se kitna door: 0 matlab bilkul exact
    wv = w.value
    slack = max(1 - (wr[e].value ** 2 + wi[e].value ** 2) / (wv[e[0]] * wv[e[1]])
                for e in edges)

    # cycle angle mismatch (loop ke angles ka sum 0 hona chahiye)
    th = {e: np.arctan2(wi[e].value, wr[e].value) for e in edges}
    mism = 0.0
    for cyc in cycles:
        s = 0.0
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            s += th[(a, b)] if (a, b) in th else -th[(b, a)]
        s = np.angle(np.exp(1j * s))          # [-pi, pi] me wrap
        mism = max(mism, abs(s))
    return prob.value, prob.status, slack, mism


def ac_cost(pd_, qd_):
    n = pn.case14()
    n.load["p_mw"] = pd_
    n.load["q_mvar"] = qd_
    try:
        pp.runopp(n)
        return n.res_cost
    except Exception:
        return None


# ---------- 3. Experiment ----------
rng = np.random.RandomState(1)
cases = [("rand", p0 * s, q0 * s)
         for s in [rng.uniform(0.8, 1.2, len(p0)) for _ in range(30)]]
cases += [(f"x{f}", p0 * f, q0 * f) for f in [1.0, 1.5, 1.9]]

rand_gaps, rand_slacks, rand_misms = [], [], []
print(f"\n{'case':<8}{'AC cost':>12}{'SOCP cost':>12}{'gap %':>10}"
      f"{'rank-1 slack':>14}{'cyc mism':>12}")
for name, pd_, qd_ in cases:
    ac = ac_cost(pd_, qd_)
    sc, status, slack, mism = socp(pd_, qd_)
    if ac is None or sc is None:
        print(f"{name:<8}  AC={ac}  SOCP status={status}")
        continue
    gap = (ac - sc) / ac * 100
    if name == "rand":
        rand_gaps.append(gap)
        rand_slacks.append(slack)
        rand_misms.append(mism)
    else:
        print(f"{name:<8}{ac:>12.3f}{sc:>12.3f}{gap:>10.4f}{slack:>14.2e}{mism:>12.2e}")

if rand_gaps:
    g = np.array(rand_gaps)
    print(f"\nRandom scenarios (n={len(g)}): mean gap {g.mean():.4f}% | "
          f"max gap {g.max():.4f}% | min gap {g.min():.4f}%")
    print(f"Max rank-1 slack: {max(rand_slacks):.2e}")
    print(f"Max cycle angle mismatch: {max(rand_misms):.2e} rad")
    print("Agar min gap -0.01% se zyada negative hai, toh limits/cost mismatch hai "
          "(relaxation lower bound hona chahiye).")
else:
    print("\nKoi random scenario solve nahi hua.")