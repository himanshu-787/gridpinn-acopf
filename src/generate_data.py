import numpy as np
import pandas as pd
import pandapower as pp
import pandapower.networks as pn

np.random.seed(42)
N = 3000                      # kitne scenarios

net = pn.case14()
base_p = net.load.p_mw.values.copy()
base_q = net.load.q_mvar.values.copy()

rows = []
for i in range(N):
    # har load ko 80% se 120% ke beech random badlo
    scale = np.random.uniform(0.8, 1.2, size=len(base_p))
    net.load.p_mw = base_p * scale
    net.load.q_mvar = base_q * scale

    try:
        pp.runopp(net)
    except Exception:
        continue                # jahan solver fail ho, skip karo

    row = {}
    for j, v in enumerate(net.load.p_mw.values):
        row[f"pd_{j}"] = v
    for j, v in enumerate(net.load.q_mvar.values):
        row[f"qd_{j}"] = v
    for j, v in enumerate(net.res_gen.p_mw.values):
        row[f"pg_{j}"] = v
    for j, v in enumerate(net.res_bus.vm_pu.values):
        row[f"vm_{j}"] = v
    for j, v in enumerate(net.res_gen.q_mvar.values):
        row[f"qg_{j}"] = v
    for j, v in enumerate(net.res_bus.va_degree.values):
        row[f"va_{j}"] = v  
    for j, v in enumerate(net.res_ext_grid.p_mw.values):
        row[f"pgext_{j}"] = v
    for j, v in enumerate(net.res_ext_grid.q_mvar.values):
        row[f"qgext_{j}"] = v  
    row["cost"] = net.res_cost
    rows.append(row)

df = pd.DataFrame(rows)
df.to_csv("data/opf_data.csv", index=False)
print("Saved", len(df), "scenarios")