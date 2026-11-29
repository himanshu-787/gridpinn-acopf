import React, { useEffect, useState } from 'react';
import { X, CheckCircle2, AlertTriangle, Cpu, Zap, Activity } from 'lucide-react';
import { api } from '../services/api';
import { RunDetail } from '../services/simulation';

interface RunDetailModalProps {
  runUuid: string | null;
  onClose: () => void;
}

export const RunDetailModal: React.FC<RunDetailModalProps> = ({ runUuid, onClose }) => {
  const [detail, setDetail] = useState<RunDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    if (!runUuid) return;
    setLoading(true);
    api.getRunDetail(runUuid).then((d) => {
      setDetail(d);
      setLoading(false);
    });
  }, [runUuid]);

  if (!runUuid) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fadeIn">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-2xl w-full p-6 shadow-2xl relative max-h-[90vh] overflow-y-auto">
        <button
          onClick={onClose}
          className="absolute top-5 right-5 text-slate-400 hover:text-white bg-slate-800 p-1.5 rounded-lg transition-colors"
        >
          <X className="h-5 w-5" />
        </button>

        <div className="flex items-center space-x-3 mb-6">
          <div className="bg-cyan-500/20 p-2.5 rounded-xl border border-cyan-500/30">
            <Activity className="h-5 w-5 text-cyan-400" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Dispatch Audit Run Details</h3>
            <p className="text-xs font-mono text-cyan-400">{runUuid}</p>
          </div>
        </div>

        {loading ? (
          <div className="py-12 text-center text-slate-400">Loading execution audit record...</div>
        ) : !detail ? (
          <div className="py-8 text-center text-slate-400">Run record details not found.</div>
        ) : (
          <div className="space-y-6">
            {/* Metadata Summary Cards */}
            <div className="grid grid-cols-3 gap-3">
              <div className="bg-slate-800/60 p-3 rounded-xl border border-slate-700/60">
                <span className="text-xs text-slate-400 block">Scaling Factor</span>
                <span className="text-base font-bold text-white font-mono">
                  {detail.scaling_factor.toFixed(2)}x
                </span>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-xl border border-slate-700/60">
                <span className="text-xs text-slate-400 block">Active Demand</span>
                <span className="text-base font-bold text-emerald-400 font-mono">
                  {detail.total_active_load_mw.toFixed(1)} MW
                </span>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-xl border border-slate-700/60">
                <span className="text-xs text-slate-400 block">Recorded At</span>
                <span className="text-xs font-medium text-slate-300 block truncate">
                  {new Date(detail.created_at).toLocaleTimeString()}
                </span>
              </div>
            </div>

            {/* Model Results */}
            {detail.results.map((res, idx) => (
              <div
                key={idx}
                className="bg-slate-800/40 border border-slate-800 rounded-xl p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Cpu className="h-4 w-4 text-cyan-400" />
                    <span className="font-semibold text-sm text-white uppercase tracking-wider">
                      {res.model_type.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs text-slate-400 font-mono">
                      Latency: {res.solve_time_ms.toFixed(3)} ms
                    </span>
                    {res.is_feasible ? (
                      <span className="inline-flex items-center space-x-1 text-xs text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">
                        <CheckCircle2 className="h-3 w-3" />
                        <span>Feasible</span>
                      </span>
                    ) : (
                      <span className="inline-flex items-center space-x-1 text-xs text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded-full border border-amber-500/20">
                        <AlertTriangle className="h-3 w-3" />
                        <span>Infeasible</span>
                      </span>
                    )}
                  </div>
                </div>

                {/* Generator Dispatches */}
                <div className="bg-slate-950/60 p-3 rounded-lg border border-slate-800/80">
                  <span className="text-xs text-slate-400 font-medium block mb-2">
                    Generator Active Dispatches (Pg):
                  </span>
                  <div className="grid grid-cols-5 gap-2 text-center">
                    <div className="bg-slate-900 p-2 rounded border border-slate-800">
                      <span className="text-[10px] text-slate-400 block">Slack (Bus 0)</span>
                      <span className="text-xs font-mono font-bold text-cyan-300">
                        {res.slack_p_mw.toFixed(1)} MW
                      </span>
                    </div>
                    {res.generators_p_mw.map((p, gIdx) => (
                      <div key={gIdx} className="bg-slate-900 p-2 rounded border border-slate-800">
                        <span className="text-[10px] text-slate-400 block">Gen {gIdx + 1}</span>
                        <span className="text-xs font-mono font-bold text-white">
                          {p.toFixed(1)} MW
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Metrics Row */}
                <div className="grid grid-cols-3 gap-2 text-xs font-mono">
                  <div className="bg-slate-900/60 px-3 py-2 rounded border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Total Fuel Cost:</span>
                    <span className="text-emerald-400 font-semibold">
                      €{res.total_cost_eur.toFixed(2)}/h
                    </span>
                  </div>
                  <div className="bg-slate-900/60 px-3 py-2 rounded border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Max P Residual:</span>
                    <span className="text-slate-200">
                      {res.max_p_residual_mw.toFixed(4)} MW
                    </span>
                  </div>
                  <div className="bg-slate-900/60 px-3 py-2 rounded border border-slate-800">
                    <span className="text-slate-400 block text-[10px]">Limit Violation:</span>
                    <span className={res.max_limit_violation_mw > 0 ? 'text-amber-400' : 'text-slate-400'}>
                      {res.max_limit_violation_mw.toFixed(3)} MW
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
