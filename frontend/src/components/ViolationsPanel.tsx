import React from 'react';
import { AlertTriangle, CheckCircle, Shield } from 'lucide-react';
import { ModelDispatchOutput } from '../types';

interface ViolationsPanelProps {
  modelResult?: ModelDispatchOutput;
}

export const ViolationsPanel: React.FC<ViolationsPanelProps> = ({ modelResult }) => {
  if (!modelResult) return null;

  const violations = modelResult.violations || [];

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 mb-6 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Shield className="h-5 w-5 text-emerald-400" />
          <h3 className="text-base font-semibold text-white">Physical Invariant & Safety Guardrails</h3>
        </div>
        <span
          className={`text-xs px-2.5 py-1 rounded-full font-semibold border ${
            modelResult.is_feasible
              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
              : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
          }`}
        >
          {modelResult.is_feasible ? 'All Safety Invariants Met' : `${violations.length} Limit Breach(es)`}
        </span>
      </div>

      {violations.length === 0 ? (
        <div className="flex items-center space-x-3 bg-slate-800/40 border border-slate-800 rounded-lg p-3 text-sm text-slate-300">
          <CheckCircle className="h-4 w-4 text-emerald-400 flex-shrink-0" />
          <span>Zero generator thermal overload or bus voltage violations detected on IEEE 14-bus network.</span>
        </div>
      ) : (
        <div className="space-y-2">
          {violations.map((v, idx) => (
            <div
              key={idx}
              className="flex items-center justify-between bg-rose-500/10 border border-rose-500/20 rounded-lg p-3 text-sm text-rose-300"
            >
              <div className="flex items-center space-x-2">
                <AlertTriangle className="h-4 w-4 text-rose-400 flex-shrink-0" />
                <span className="font-semibold">{v.element}</span>
                <span className="text-xs text-rose-400/80">({v.type})</span>
              </div>
              <div className="text-xs font-mono">
                Breach: <span className="font-bold">{v.magnitude_mw?.toFixed(3) || v.magnitude_pu?.toFixed(4)}</span> | Predicted:{' '}
                {v.predicted_mw?.toFixed(2) || v.predicted_pu?.toFixed(3)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
