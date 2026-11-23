import React from 'react';
import { Zap, ShieldCheck, Activity, Cpu } from 'lucide-react';

interface HeaderProps {
  systemStatus: string;
}

export const Header: React.FC<HeaderProps> = ({ systemStatus }) => {
  return (
    <header className="bg-slate-900 border-b border-slate-800 text-white px-6 py-4 sticky top-0 z-50 shadow-md">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="bg-emerald-500/20 p-2.5 rounded-xl border border-emerald-500/30">
            <Zap className="h-6 w-6 text-emerald-400" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-bold tracking-tight text-white">GridPINN</h1>
              <span className="bg-emerald-500/10 text-emerald-400 text-xs px-2.5 py-0.5 rounded-full font-semibold border border-emerald-500/20">
                IEEE 14-Bus
              </span>
            </div>
            <p className="text-xs text-slate-400">Physics-Informed AC Optimal Power Flow Prediction & Benchmarking</p>
          </div>
        </div>

        <div className="flex items-center space-x-6 text-sm">
          <div className="flex items-center space-x-2 bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700">
            <Cpu className="h-4 w-4 text-cyan-400" />
            <span className="text-slate-300 font-medium">Model:</span>
            <span className="text-white font-mono font-semibold">PINN v2.0 (PyTorch)</span>
          </div>

          <div className="flex items-center space-x-2 bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700">
            <span className={`h-2.5 w-2.5 rounded-full ${systemStatus === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
            <span className="text-slate-300 font-medium capitalize">{systemStatus}</span>
          </div>
        </div>
      </div>
    </header>
  );
};
