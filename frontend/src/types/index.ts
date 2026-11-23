export interface ViolationDetail {
  type: string;
  element: string;
  magnitude_mw?: number;
  magnitude_pu?: number;
  min_limit_mw?: number;
  max_limit_mw?: number;
  predicted_mw?: number;
  min_limit_pu?: number;
  max_limit_pu?: number;
  predicted_pu?: number;
}

export interface ModelDispatchOutput {
  model_name: string;
  generators_p_mw: number[];
  generators_q_mvar: number[];
  slack_p_mw: number;
  slack_q_mvar: number;
  voltages_vm_pu: number[];
  voltages_va_degree: number[];
  total_cost_eur: number;
  cost_gap_percent: number;
  max_p_residual_mw: number;
  max_q_residual_mvar: number;
  max_limit_violation_mw: number;
  is_feasible: boolean;
  solve_time_ms: number;
  violations: ViolationDetail[];
}

export interface PredictResponse {
  status: string;
  run_uuid: string;
  timestamp: string;
  active_load_total_mw: number;
  reactive_load_total_mvar: number;
  prediction: ModelDispatchOutput;
}

export interface ComparisonResponse {
  status: string;
  run_uuid: string;
  timestamp: string;
  active_load_total_mw: number;
  reactive_load_total_mvar: number;
  results: {
    ac_opf?: ModelDispatchOutput;
    pinn?: ModelDispatchOutput;
    plain_nn?: ModelDispatchOutput;
    dc_opf?: ModelDispatchOutput;
  };
  speedup_vs_acopf: {
    pinn_vs_acopf?: number;
    dcopf_vs_acopf?: number;
  };
}

export interface RunSummary {
  id: number;
  run_uuid: string;
  scaling_factor: number;
  total_active_load_mw: number;
  created_at: string;
}
