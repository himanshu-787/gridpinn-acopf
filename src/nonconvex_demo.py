import logging
import numpy as np
import pandapower as pp
import pandapower.networks as pn
logging.getLogger("pandapower").setLevel(logging.ERROR)   # warnings chup

base = pn.case14()
p0, q0 = base.load.p_mw.values.copy(), base.load.q_mvar.values.copy()

print(f"{'load x':<8}{'flat':>12}{'pf':>12}{'warm(from x0.8)':>18}")
for s in [1.0, 1.3, 1.6, 1.9, 2.2, 2.5]:
    out = []
    # 1) flat start, 2) power-flow start
    for init in ["flat", "pf"]:
        net = pn.case14()
        net.load.p_mw, net.load.q_mvar = p0 * s, q0 * s
        try:
            pp.runopp(net, init=init)
            out.append(f"{net.res_cost:.3f}")
        except Exception:
            out.append("FAIL")
    # 3) warm start: pehle halka load solve karo, phir uske result se shuru
    net = pn.case14()
    try:
        net.load.p_mw, net.load.q_mvar = p0 * 0.8, q0 * 0.8
        pp.runopp(net)
        net.load.p_mw, net.load.q_mvar = p0 * s, q0 * s
        pp.runopp(net, init="results")
        out.append(f"{net.res_cost:.3f}")
    except Exception:
        out.append("FAIL")
    print(f"{s:<8}{out[0]:>12}{out[1]:>12}{out[2]:>18}")