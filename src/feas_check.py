import logging
import numpy as np
import pandapower as pp
import pandapower.networks as pn
logging.getLogger("pandapower").setLevel(logging.ERROR)

net = pn.case14()
p0, q0 = net.load.p_mw.values.copy(), net.load.q_mvar.values.copy()

# 1) Capacity check
cap = net.gen.max_p_mw.sum()
if len(net.ext_grid) and "max_p_mw" in net.ext_grid.columns:
    cap += net.ext_grid.max_p_mw.fillna(0).sum()
print(f"Total max generation: {cap:.1f} MW | base load: {p0.sum():.1f} MW "
      f"| capacity / load = {cap / p0.sum():.2f}x")

# 2) Fail hone wala load factor dhundo (bisection, 1.9 se 2.2 ke beech)
def solves(s):
    n = pn.case14()
    n.load.p_mw, n.load.q_mvar = p0 * s, q0 * s
    try:
        pp.runopp(n)
        return True
    except Exception:
        return False

lo, hi = 1.9, 2.2
for _ in range(10):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if solves(mid) else (lo, mid)
print(f"OPF fail hone ka threshold ~ {hi:.3f}x  (load = {p0.sum() * hi:.1f} MW)")