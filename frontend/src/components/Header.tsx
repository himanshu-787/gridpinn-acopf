import React, { useState } from 'react';
import { Zap, Server, Settings, Cpu } from 'lucide-react';
import { ApiSettingsModal } from './ApiSettingsModal';

interface HeaderProps {
  systemStatus: string;
  systemMode: 'live' | 'edge';
  onStatusChange: (status: string, mode: 'live' | 'edge') => void;
}

export const Header: React.FC<HeaderProps> = ({
  systemStatus,
  systemMode,
  onStatusChange,
}) => {
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  return (
    <>
      <header className="bg-slate-900 border-b border-slate-800 text-white px-6 py-4 sticky top-0 z-40 shadow-md">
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
              <p className="text-xs text-slate-400">
                Physics-Informed AC Optimal Power Flow Prediction & Benchmarking
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-3 md:space-x-5 text-sm">
            <div className="hidden sm:flex items-center space-x-2 bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700">
              <Cpu className="h-4 w-4 text-cyan-400" />
              <span className="text-slate-300 font-medium">Model:</span>
              <span className="text-white font-mono font-semibold">PINN v2.0 (PyTorch)</span>
            </div>

            <button
              onClick={() => setIsSettingsOpen(true)}
              className="flex items-center space-x-2 bg-slate-800/80 hover:bg-slate-750 hover:border-slate-600 px-3 py-1.5 rounded-lg border border-slate-700 transition-colors"
              title="Click to view connection settings"
            >
              <span
                className={`h-2.5 w-2.5 rounded-full ${
                  systemMode === 'live'
                    ? 'bg-emerald-400 animate-pulse'
                    : 'bg-cyan-400'
                }`}
              />
              <span className="text-slate-200 font-medium text-xs">
                {systemMode === 'live' ? 'Live API (Uvicorn)' : 'Edge Engine (In-Browser)'}
              </span>
              <Settings className="h-3.5 w-3.5 text-slate-400 hover:text-white ml-1 transition-colors" />
            </button>
          </div>
        </div>
      </header>

      <ApiSettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        onStatusChange={onStatusChange}
      />
    </>
  );
};
