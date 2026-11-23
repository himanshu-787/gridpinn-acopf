"""
Power flow network loader and admittance matrix precomputation for IEEE 14-bus.
"""

from typing import Dict, Any, Tuple
import numpy as np
import torch
import pandapower as pp
import pandapower.networks as pn


class GridNetwork:
    """Encapsulates the IEEE 14-bus power grid configuration and Ybus matrix."""

    def __init__(self, case_name: str = "case14"):
        self.case_name = case_name
        self.net = pn.case14()
        
        # Run power flow once to initialize internal PPC and Ybus
        pp.runpp(self.net)
        ppc = self.net._ppc
        
        self.base_mva = float(ppc["baseMVA"])
        ybus_complex = ppc["internal"]["Ybus"].toarray()
        
        # Map pandapower bus indices to internal PPC indices
        lookup = self.net._pd2ppc_lookups["bus"]
        ppc_idx = lookup[self.net.bus.index.values]
        self.ybus = ybus_complex[np.ix_(ppc_idx, ppc_idx)]
        self.ybus_tensor = torch.tensor(self.ybus, dtype=torch.complex64)
        
        self.nb = len(self.net.bus)
        self.pos = {b: i for i, b in enumerate(self.net.bus.index)}
        
        # Incidence matrices: map generators, ext_grid, loads to buses
        self.Mg = self._incidence(self.net.gen.bus.values)
        self.Me = self._incidence(self.net.ext_grid.bus.values)
        self.Ml = self._incidence(self.net.load.bus.values)
        
        # Operational equipment limits
        self.pg_min = torch.tensor(self.net.gen.min_p_mw.values, dtype=torch.float32)
        self.pg_max = torch.tensor(self.net.gen.max_p_mw.values, dtype=torch.float32)
        self.vm_min = torch.tensor(self.net.bus.min_vm_pu.values, dtype=torch.float32)
        self.vm_max = torch.tensor(self.net.bus.max_vm_pu.values, dtype=torch.float32)
        
        # Base loads (nominal operating point)
        self.base_p_mw = self.net.load.p_mw.values.copy()
        self.base_q_mvar = self.net.load.q_mvar.values.copy()
        
        # Polynomial fuel cost coefficients
        self.poly_cost = self.net.poly_cost.copy()
        self.gen_pos = {g: i for i, g in enumerate(self.net.gen.index)}
        self.ext_pos = {g: i for i, g in enumerate(self.net.ext_grid.index)}

    def _incidence(self, buses: np.ndarray) -> torch.Tensor:
        M = np.zeros((self.nb, len(buses)), dtype=np.float32)
        for j, b in enumerate(buses):
            M[self.pos[b], j] = 1.0
        return torch.tensor(M)

    def calculate_cost(self, pg: np.ndarray, p_ext: np.ndarray) -> np.ndarray:
        """Computes quadratic fuel cost sum(c2*P^2 + c1*P + c0) in EUR/h or $/h."""
        if pg.ndim == 1:
            pg = pg[None, :]
        if p_ext.ndim == 1:
            p_ext = p_ext[None, :]
            
        cost = np.zeros(len(pg), dtype=np.float64)
        for _, r in self.poly_cost.iterrows():
            if r["et"] == "gen":
                p = pg[:, self.gen_pos[r["element"]]]
            elif r["et"] == "ext_grid":
                p = p_ext[:, self.ext_pos[r["element"]]]
            else:
                continue
            cost += r["cp0_eur"] + r["cp1_eur_per_mw"] * p + r["cp2_eur_per_mw2"] * (p ** 2)
        return cost


# Global singleton instance
_network_instance = None

def get_grid_network() -> GridNetwork:
    global _network_instance
    if _network_instance is None:
        _network_instance = GridNetwork("case14")
    return _network_instance
