"""
Dispatch service orchestrating PINN inference, solver benchmarks, and database persistence.
"""

import os
import time
import uuid
import json
from typing import Dict, Any, Tuple, Optional
import numpy as np
import torch
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.prediction_run import PredictionRun
from backend.app.models.run_result import RunResult
from backend.app.models.constraint_violation import ConstraintViolation
from solvers.power_flow.grid_loader import get_grid_network
from solvers.validation.physics_engine import PhysicsEngine
from solvers.acopf.pandapower_ac import ACOPFRunner
from solvers.dcopf.dc_solver import DCOPFRunner
from solvers.socp.jabr_socp import SOCPRunner
from ml.models.pinn_model import OPFNet, OPFModelWrapper


class DispatchService:
    """Core domain service managing neural predictions and solver comparisons."""

    def __init__(self):
        self.grid = get_grid_network()
        self.physics = PhysicsEngine(self.grid)
        self.ac_solver = ACOPFRunner()
        self.dc_solver = DCOPFRunner()

        # Load scalers and weights
        self.pinn_wrapper: Optional[OPFModelWrapper] = None
        self.plain_wrapper: Optional[OPFModelWrapper] = None
        self._load_models()

    def _load_models(self):
        scalers_path = os.path.join(settings.ARTIFACTS_DIR, "scalers.pt")
        pinn_path = os.path.join(settings.ARTIFACTS_DIR, "pinn_v2.pt")
        plain_path = os.path.join(settings.ARTIFACTS_DIR, "plain_nn.pt")

        if os.path.exists(scalers_path):
            scalers = torch.load(scalers_path, map_location="cpu", weights_only=False)
            x_mean, x_std = scalers["x_mean"], scalers["x_std"]
            y_mean, y_std = scalers["y_mean"], scalers["y_std"]
            out_cols = scalers["out_cols"]
            in_dim = len(scalers["in_cols"])
            out_dim = len(out_cols)

            if os.path.exists(pinn_path):
                pinn_net = OPFNet(in_features=in_dim, out_features=out_dim)
                pinn_net.load_state_dict(torch.load(pinn_path, map_location="cpu", weights_only=False))
                self.pinn_wrapper = OPFModelWrapper(pinn_net, x_mean, x_std, y_mean, y_std, out_cols)

            if os.path.exists(plain_path):
                plain_net = OPFNet(in_features=in_dim, out_features=out_dim)
                plain_net.load_state_dict(torch.load(plain_path, map_location="cpu", weights_only=False))
                self.plain_wrapper = OPFModelWrapper(plain_net, x_mean, x_std, y_mean, y_std, out_cols)

    def prepare_loads(
        self,
        scaling_factor: float = 1.0,
        custom_pd: Optional[list] = None,
        custom_qd: Optional[list] = None,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Returns active and reactive load vectors in MW/MVAr."""
        if custom_pd and len(custom_pd) == len(self.grid.base_p_mw):
            pd = np.array(custom_pd, dtype=np.float32)
        else:
            pd = (self.grid.base_p_mw * scaling_factor).astype(np.float32)

        if custom_qd and len(custom_qd) == len(self.grid.base_q_mvar):
            qd = np.array(custom_qd, dtype=np.float32)
        else:
            qd = (self.grid.base_q_mvar * scaling_factor).astype(np.float32)

        return pd, qd

    def predict_pinn(
        self,
        pd: np.ndarray,
        qd: np.ndarray,
        db: Optional[Session] = None,
        user_id: Optional[int] = None,
        scaling_factor: float = 1.0,
    ) -> Dict[str, Any]:
        """Runs fast PINN inference, validates physics residuals, and optionally persists run."""
        t0 = time.perf_counter()
        preds = self.pinn_wrapper.predict(pd, qd)
        inf_time_ms = (time.perf_counter() - t0) * 1e3

        pg = preds["generators_p_mw"][0]
        qg = preds["generators_q_mvar"][0]
        pe = preds["slack_p_mw"][0]
        qe = preds["slack_q_mvar"][0]
        vm = preds["voltages_vm_pu"][0]
        va = preds["voltages_va_degree"][0]

        # Calculate generation fuel cost
        cost = float(self.grid.calculate_cost(pg, pe)[0])

        # Evaluate power-balance residuals via Ybus
        rp, rq = self.physics.compute_residuals(pg, qg, pe, qe, vm, va, pd, qd)
        max_rp = float(np.max(np.abs(rp)))
        max_rq = float(np.max(np.abs(rq)))

        # Evaluate equipment constraints
        limits = self.physics.evaluate_constraints(pg, vm)

        result_dict = {
            "model_name": "PINN (Physics-Informed)",
            "generators_p_mw": pg.tolist(),
            "generators_q_mvar": qg.tolist(),
            "slack_p_mw": float(pe[0]),
            "slack_q_mvar": float(qe[0]),
            "voltages_vm_pu": vm.tolist(),
            "voltages_va_degree": va.tolist(),
            "total_cost_eur": cost,
            "cost_gap_percent": 0.0,
            "max_p_residual_mw": max_rp,
            "max_q_residual_mvar": max_rq,
            "max_limit_violation_mw": limits["max_pg_violation_mw"],
            "is_feasible": limits["is_feasible"],
            "solve_time_ms": inf_time_ms,
            "violations": limits["violations"],
        }

        run_uuid = f"run_{uuid.uuid4().hex[:12]}"

        # Persist if DB session provided
        if db:
            run_rec = PredictionRun(
                run_uuid=run_uuid,
                user_id=user_id,
                scaling_factor=scaling_factor,
                raw_loads_json=json.dumps({"pd_mw": pd.tolist(), "qd_mvar": qd.tolist()}),
                total_active_load_mw=float(np.sum(pd)),
                total_reactive_load_mvar=float(np.sum(qd)),
            )
            db.add(run_rec)
            db.flush()

            res_rec = RunResult(
                run_id=run_rec.id,
                model_type="pinn",
                generators_p_json=json.dumps(pg.tolist()),
                generators_q_json=json.dumps(qg.tolist()),
                slack_p_mw=float(pe[0]),
                slack_q_mvar=float(qe[0]),
                voltages_vm_json=json.dumps(vm.tolist()),
                voltages_va_json=json.dumps(va.tolist()),
                total_cost_eur=cost,
                cost_gap_percent=0.0,
                max_p_residual_mw=max_rp,
                max_q_residual_mvar=max_rq,
                max_limit_violation_mw=limits["max_pg_violation_mw"],
                solve_time_ms=inf_time_ms,
                is_feasible=limits["is_feasible"],
            )
            db.add(res_rec)
            db.commit()

        return {"run_uuid": run_uuid, "result": result_dict}

    def compare_all(
        self,
        pd: np.ndarray,
        qd: np.ndarray,
        db: Optional[Session] = None,
        user_id: Optional[int] = None,
        scaling_factor: float = 1.0,
    ) -> Dict[str, Any]:
        """Runs side-by-side comparison: PINN vs Plain NN vs DC-OPF vs AC-OPF."""
        results = {}

        # 1. AC-OPF Ground Truth Reference
        ac_res = self.ac_solver.solve(pd, qd)
        if ac_res["converged"]:
            pg_ac = np.array(ac_res["generators_p_mw"])
            qg_ac = np.array(ac_res["generators_q_mvar"])
            pe_ac = np.array(ac_res["slack_p_mw"])
            qe_ac = np.array(ac_res["slack_q_mvar"])
            vm_ac = np.array(ac_res["voltages_vm_pu"])
            va_ac = np.array(ac_res["voltages_va_degree"])

            rp_ac, rq_ac = self.physics.compute_residuals(pg_ac, qg_ac, pe_ac, qe_ac, vm_ac, va_ac, pd, qd)
            lim_ac = self.physics.evaluate_constraints(pg_ac, vm_ac)

            results["ac_opf"] = {
                "model_name": "AC-OPF (Exact Numerical Solver)",
                "generators_p_mw": ac_res["generators_p_mw"],
                "generators_q_mvar": ac_res["generators_q_mvar"],
                "slack_p_mw": float(pe_ac[0]),
                "slack_q_mvar": float(qe_ac[0]),
                "voltages_vm_pu": ac_res["voltages_vm_pu"],
                "voltages_va_degree": ac_res["voltages_va_degree"],
                "total_cost_eur": ac_res["total_cost"],
                "cost_gap_percent": 0.0,
                "max_p_residual_mw": float(np.max(np.abs(rp_ac))),
                "max_q_residual_mvar": float(np.max(np.abs(rq_ac))),
                "max_limit_violation_mw": lim_ac["max_pg_violation_mw"],
                "is_feasible": lim_ac["is_feasible"],
                "solve_time_ms": ac_res["solve_time_ms"],
                "violations": lim_ac["violations"],
            }
            ac_cost = ac_res["total_cost"]
            ac_time = ac_res["solve_time_ms"]
        else:
            ac_cost = None
            ac_time = 235.0

        # 2. PINN Prediction
        pinn_dict = self.predict_pinn(pd, qd, db=None)["result"]
        if ac_cost:
            pinn_dict["cost_gap_percent"] = (pinn_dict["total_cost_eur"] - ac_cost) / ac_cost * 100.0
        results["pinn"] = pinn_dict

        # 3. Plain NN Baseline
        if self.plain_wrapper:
            t0 = time.perf_counter()
            preds_nn = self.plain_wrapper.predict(pd, qd)
            inf_time = (time.perf_counter() - t0) * 1e3
            pg_nn = preds_nn["generators_p_mw"][0]
            qg_nn = preds_nn["generators_q_mvar"][0]
            pe_nn = preds_nn["slack_p_mw"][0]
            qe_nn = preds_nn["slack_q_mvar"][0]
            vm_nn = preds_nn["voltages_vm_pu"][0]
            va_nn = preds_nn["voltages_va_degree"][0]

            cost_nn = float(self.grid.calculate_cost(pg_nn, pe_nn)[0])
            rp_nn, rq_nn = self.physics.compute_residuals(pg_nn, qg_nn, pe_nn, qe_nn, vm_nn, va_nn, pd, qd)
            lim_nn = self.physics.evaluate_constraints(pg_nn, vm_nn)

            results["plain_nn"] = {
                "model_name": "Plain NN (Data-Driven Baseline)",
                "generators_p_mw": pg_nn.tolist(),
                "generators_q_mvar": qg_nn.tolist(),
                "slack_p_mw": float(pe_nn[0]),
                "slack_q_mvar": float(qe_nn[0]),
                "voltages_vm_pu": vm_nn.tolist(),
                "voltages_va_degree": va_nn.tolist(),
                "total_cost_eur": cost_nn,
                "cost_gap_percent": ((cost_nn - ac_cost) / ac_cost * 100.0) if ac_cost else 0.0,
                "max_p_residual_mw": float(np.max(np.abs(rp_nn))),
                "max_q_residual_mvar": float(np.max(np.abs(rq_nn))),
                "max_limit_violation_mw": lim_nn["max_pg_violation_mw"],
                "is_feasible": lim_nn["is_feasible"],
                "solve_time_ms": inf_time,
                "violations": lim_nn["violations"],
            }

        # 4. DC-OPF Linearized Convex Baseline
        dc_res = self.dc_solver.solve(pd, qd)
        if dc_res["converged"]:
            pg_dc = np.array(dc_res["generators_p_mw"])
            qg_dc = np.array(dc_res["generators_q_mvar"])
            pe_dc = np.array(dc_res["slack_p_mw"])
            qe_dc = np.array(dc_res["slack_q_mvar"])
            vm_dc = np.array(dc_res["voltages_vm_pu"])
            va_dc = np.array(dc_res["voltages_va_degree"])

            rp_dc, rq_dc = self.physics.compute_residuals(pg_dc, qg_dc, pe_dc, qe_dc, vm_dc, va_dc, pd, qd)
            lim_dc = self.physics.evaluate_constraints(pg_dc, vm_dc)

            results["dc_opf"] = {
                "model_name": "DC-OPF (Convex Linearized Baseline)",
                "generators_p_mw": dc_res["generators_p_mw"],
                "generators_q_mvar": dc_res["generators_q_mvar"],
                "slack_p_mw": float(pe_dc[0]),
                "slack_q_mvar": float(qe_dc[0]),
                "voltages_vm_pu": dc_res["voltages_vm_pu"],
                "voltages_va_degree": dc_res["voltages_va_degree"],
                "total_cost_eur": dc_res["total_cost"],
                "cost_gap_percent": ((dc_res["total_cost"] - ac_cost) / ac_cost * 100.0) if ac_cost else 0.0,
                "max_p_residual_mw": float(np.max(np.abs(rp_dc))),
                "max_q_residual_mvar": float(np.max(np.abs(rq_dc))),
                "max_limit_violation_mw": lim_dc["max_pg_violation_mw"],
                "is_feasible": False,  # DC-OPF is AC-infeasible by definition (lossless)
                "solve_time_ms": dc_res["solve_time_ms"],
                "violations": lim_dc["violations"],
            }

        speedup_dict = {
            "pinn_vs_acopf": float(ac_time / max(pinn_dict["solve_time_ms"], 1e-4)),
            "dcopf_vs_acopf": float(ac_time / max(results.get("dc_opf", {}).get("solve_time_ms", 30.0), 1e-4)),
        }

        run_uuid = f"run_{uuid.uuid4().hex[:12]}"
        return {"run_uuid": run_uuid, "results": results, "speedup": speedup_dict}


# Singleton service instance
_dispatch_service = None

def get_dispatch_service() -> DispatchService:
    global _dispatch_service
    if _dispatch_service is None:
        _dispatch_service = DispatchService()
    return _dispatch_service
