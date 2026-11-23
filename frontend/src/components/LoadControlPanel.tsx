import React from 'react';
import { Sliders, Play, RefreshCw, BarChart2 } from 'lucide-react';

interface LoadControlPanelProps {
  scalingFactor: number;
  setScalingFactor: (val: number) => void;
  onPredict: () => void;
  onCompare: () => void;
  loading: boolean;
  totalActiveLoadMw: number;
}

export const LoadControlPanel: React.FC<LoadControlPanelProps> = ({
  scalingFactor,
  setScalingFactor,
  onPredict,
  onCompare,
  loading,
  totalActiveLoadMw,
}) => {
  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 mb-6 shadow-sm">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-white font-semibold text-base mb-1">
            <Sliders className="h-5 w-5 text-emerald-400" />
            <h2>Grid Operational Load Configuration</h2>
          </div>
          <p className="text-xs text-slate-400">
            Scale uniform power demand across all 11 loads on IEEE 14-bus (259 MW nominal base).
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={onPredict}
            disabled={loading}
            className="flex items-center space-x-2 bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-800 disabled:text-slate-600 text-white px-4 py-2.5 rounded-lg text-sm font-semibold transition-colors shadow-sm"
          >
            {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            <span>Run PINN Inference</span>
          </button>

          <button
            onClick={onCompare}
            disabled={loading}
            className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 px-4 py-2.5 rounded-lg text-sm font-semibold transition-colors shadow-sm"
          >
            <BarChart2 className="h-4 w-4 text-cyan-400" />
            <span>Benchmark All Solvers</span>
          </button>
        </div>
      </div>

      <div className="mt-5 pt-4 border-t border-slate-800 flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="w-full md:w-2/3">
          <div className="flex justify-between text-xs text-slate-400 mb-2 font-mono">
            <span>Light Load (0.80x)</span>
            <span className="text-emerald-400 font-bold text-sm">{scalingFactor.toFixed(2)}x Load Factor</span>
            <span>Peak Stress (1.20x)</span>
          </div>
          <input
            type="range"
            min="0.80"
            max="1.20"
            step="0.01"
            value={scalingFactor}
            onChange={(e) => setScalingFactor(parseFloat(e.target.value))}
            className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
          />
        </div>

        <div className="flex items-center space-x-6 text-sm text-slate-300">
          <div>
            <span className="text-xs text-slate-400 block">Total Active Load:</span>
            <span className="font-mono font-bold text-white text-base">
              {(totalActiveLoadMw * scalingFactor).toFixed(1)} MW
            </span>
          </div>

          <div>
            <span className="text-xs text-slate-400 block">Power Factor:</span>
            <span className="font-mono font-semibold text-slate-300">0.96 Lagging</span>
          </div>
        </div>
      </div>
    </div>
  );
};
