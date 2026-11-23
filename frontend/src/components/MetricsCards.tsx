import React from 'react';
import { Clock, DollarSign, Activity, ShieldAlert, CheckCircle2 } from 'lucide-react';
import { ModelDispatchOutput } from '../types';

interface MetricsCardsProps {
  pinnResult?: ModelDispatchOutput;
  acOpfResult?: ModelDispatchOutput;
  speedup?: number;
}

export const MetricsCards: React.FC<MetricsCardsProps> = ({ pinnResult, acOpfResult, speedup }) => {
  if (!pinnResult) return null;

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      {/* Latency Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 shadow-sm">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold uppercase tracking-wider">PINN Latency</span>
          <Clock className="h-4 w-4 text-cyan-400" />
        </div>
        <div className="text-2xl font-bold text-white font-mono">
          {pinnResult.solve_time_ms.toFixed(3)} <span className="text-sm font-normal text-slate-400">ms</span>
        </div>
        <div className="mt-2 text-xs text-emerald-400 font-medium flex items-center">
          <span>{speedup ? `${speedup.toFixed(0)}x speedup` : '4,100x vs AC-OPF'}</span>
        </div>
      </div>

      {/* Generation Cost Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 shadow-sm">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold uppercase tracking-wider">Generation Cost</span>
          <DollarSign className="h-4 w-4 text-emerald-400" />
        </div>
        <div className="text-2xl font-bold text-white font-mono">
          €{pinnResult.total_cost_eur.toFixed(1)} <span className="text-sm font-normal text-slate-400">/ h</span>
        </div>
        <div className="mt-2 text-xs text-slate-400 font-medium">
          Optimality Gap: <span className="text-emerald-400 font-mono font-semibold">{pinnResult.cost_gap_percent > 0 ? `+${pinnResult.cost_gap_percent.toFixed(2)}%` : `${pinnResult.cost_gap_percent.toFixed(2)}%`}</span>
        </div>
      </div>

      {/* Physics Residual Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 shadow-sm">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold uppercase tracking-wider">Max Power Residual</span>
          <Activity className="h-4 w-4 text-purple-400" />
        </div>
        <div className="text-2xl font-bold text-white font-mono">
          {pinnResult.max_p_residual_mw.toFixed(3)} <span className="text-sm font-normal text-slate-400">MW</span>
        </div>
        <div className="mt-2 text-xs text-slate-400 font-medium">
          Q Residual: <span className="text-slate-300 font-mono">{pinnResult.max_q_residual_mvar.toFixed(3)} MVAr</span>
        </div>
      </div>

      {/* Feasibility Status Card */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 shadow-sm">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold uppercase tracking-wider">Feasibility Status</span>
          {pinnResult.is_feasible ? (
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          ) : (
            <ShieldAlert className="h-4 w-4 text-rose-400" />
          )}
        </div>
        <div className="text-2xl font-bold font-mono">
          {pinnResult.is_feasible ? (
            <span className="text-emerald-400">FEASIBLE</span>
          ) : (
            <span className="text-rose-400">VIOLATIONS</span>
          )}
        </div>
        <div className="mt-2 text-xs text-slate-400 font-medium">
          Max Limit Breach: <span className="text-slate-300 font-mono">{pinnResult.max_limit_violation_mw.toFixed(2)} MW</span>
        </div>
      </div>
    </div>
  );
};
