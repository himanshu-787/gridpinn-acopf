import logging
import numpy as np
import pandapower as pp
import pandapower.networks as pn
logging.getLogger("pandapower").setLevel(logging.ERROR)

S = 1.96   # fail hone wale threshold ke theek upar

def fresh():
    n = pn.case14()
    n.load.p_mw = n.load.p_mw.values * S
    n.load.q_mvar = n.load.q_mvar.values * S
    return n

def try_opf(n):
    try:
        pp.runopp(n)
        return f"SOLVED (cost {n.res_cost:.1f})"
    except Exception:
        return "FAIL"

print("Baseline          :", try_opf(fresh()))

n = fresh()
if "max_loading_percent" in n.line.columns:
    n.line["max_loading_percent"] = 1e4
if len(n.trafo) and "max_loading_percent" in n.trafo.columns:
    n.trafo["max_loading_percent"] = 1e4
print("Line limits hata  :", try_opf(n))

n = fresh()
n.bus["min_vm_pu"], n.bus["max_vm_pu"] = 0.5, 1.5
print("Voltage limits dheeli:", try_opf(n))

n = fresh()
n.gen["min_q_mvar"], n.gen["max_q_mvar"] = -1e4, 1e4
if len(n.ext_grid):
    n.ext_grid["min_q_mvar"], n.ext_grid["max_q_mvar"] = -1e4, 1e4
print("Q limits dheeli   :", try_opf(n))

n = fresh()
try:
    pp.runpp(n)
    print(f"Plain power flow  : converged | min V {n.res_bus.vm_pu.min():.3f} pu | "
          f"max line loading {n.res_line.loading_percent.max():.0f}%")
except Exception:
    print("Plain power flow  : DIVERGED (grid is load pe bhi physically solvable nahi)")