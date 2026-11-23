import React from 'react';
import { History, Eye, Calendar, Zap } from 'lucide-react';
import { RunSummary } from '../types';

interface RunHistoryTableProps {
  runs: RunSummary[];
  onSelectRun: (runUuid: string) => void;
}

export const RunHistoryTable: React.FC<RunHistoryTableProps> = ({ runs, onSelectRun }) => {
  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <History className="h-5 w-5 text-cyan-400" />
          <h3 className="text-base font-semibold text-white">Historical Dispatch Run Log</h3>
        </div>
        <span className="text-xs text-slate-400">Persisted in PostgreSQL</span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-slate-300">
          <thead className="bg-slate-800/60 text-xs uppercase font-semibold text-slate-400 border-b border-slate-800">
            <tr>
              <th className="py-2.5 px-3">Run UUID</th>
              <th className="py-2.5 px-3">Scaling</th>
              <th className="py-2.5 px-3">Total Active Load</th>
              <th className="py-2.5 px-3">Timestamp</th>
              <th className="py-2.5 px-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {runs.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-6 text-center text-slate-500">
                  No historical dispatch runs logged yet. Execute a prediction to record an audit entry.
                </td>
              </tr>
            ) : (
              runs.map((r) => (
                <tr key={r.id} className="hover:bg-slate-800/30 transition-colors">
                  <td className="py-2.5 px-3 font-mono text-emerald-400 text-xs">{r.run_uuid}</td>
                  <td className="py-2.5 px-3 font-mono text-xs">{r.scaling_factor.toFixed(2)}x</td>
                  <td className="py-2.5 px-3 font-mono text-xs text-white font-semibold">
                    {r.total_active_load_mw.toFixed(1)} MW
                  </td>
                  <td className="py-2.5 px-3 text-xs text-slate-400 flex items-center space-x-1.5">
                    <Calendar className="h-3.5 w-3.5 text-slate-500" />
                    <span>{new Date(r.created_at).toLocaleTimeString()}</span>
                  </td>
                  <td className="py-2.5 px-3 text-right">
                    <button
                      onClick={() => onSelectRun(r.run_uuid)}
                      className="inline-flex items-center space-x-1 text-xs text-cyan-400 hover:text-cyan-300 bg-cyan-500/10 hover:bg-cyan-500/20 px-2.5 py-1 rounded transition-colors"
                    >
                      <Eye className="h-3 w-3" />
                      <span>Inspect</span>
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
