import React, { useState } from 'react';
import { X, Server, CheckCircle2, AlertCircle, RefreshCw, Terminal, Globe } from 'lucide-react';
import { api, getBackendUrl, setBackendUrl } from '../services/api';

interface ApiSettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  onStatusChange: (status: string, mode: 'live' | 'edge') => void;
}

export const ApiSettingsModal: React.FC<ApiSettingsModalProps> = ({
  isOpen,
  onClose,
  onStatusChange,
}) => {
  const [url, setUrl] = useState<string>(getBackendUrl());
  const [testing, setTesting] = useState<boolean>(false);
  const [testResult, setTestResult] = useState<{
    success: boolean;
    message: string;
    latency?: number;
  } | null>(null);

  if (!isOpen) return null;

  const handleTestConnection = async () => {
    setTesting(true);
    setTestResult(null);
    setBackendUrl(url);

    try {
      const res = await api.getHealth();
      if (res.mode === 'live') {
        setTestResult({
          success: true,
          message: `Connected successfully to FastAPI backend! Latency: ${res.latencyMs} ms`,
          latency: res.latencyMs,
        });
        onStatusChange('healthy', 'live');
      } else {
        setTestResult({
          success: false,
          message: `Backend at ${url} is unreachable. Operating in High-Fidelity Edge Simulation Mode.`,
        });
        onStatusChange('healthy', 'edge');
      }
    } catch {
      setTestResult({
        success: false,
        message: `Failed to connect to ${url}. Ensure the backend is running.`,
      });
      onStatusChange('healthy', 'edge');
    } finally {
      setTesting(false);
    }
  };

  const handleSave = () => {
    setBackendUrl(url);
    handleTestConnection();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fadeIn">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl relative">
        <button
          onClick={onClose}
          className="absolute top-5 right-5 text-slate-400 hover:text-white bg-slate-800 p-1.5 rounded-lg transition-colors"
        >
          <X className="h-5 w-5" />
        </button>

        <div className="flex items-center space-x-3 mb-5">
          <div className="bg-emerald-500/20 p-2.5 rounded-xl border border-emerald-500/30">
            <Server className="h-5 w-5 text-emerald-400" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Backend Connection Settings</h3>
            <p className="text-xs text-slate-400">Configure API endpoint for live PyTorch inference</p>
          </div>
        </div>

        <div className="space-y-4">
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1.5">
              FastAPI Backend Endpoint URL
            </label>
            <div className="flex space-x-2">
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="http://localhost:8000"
                className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2 text-sm text-white font-mono focus:outline-none focus:border-cyan-500 transition-colors"
              />
              <button
                onClick={handleTestConnection}
                disabled={testing}
                className="inline-flex items-center space-x-1.5 bg-slate-800 hover:bg-slate-700 text-white text-xs px-3.5 py-2 rounded-lg font-medium transition-colors border border-slate-700 disabled:opacity-50"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${testing ? 'animate-spin' : ''}`} />
                <span>{testing ? 'Pinging...' : 'Test'}</span>
              </button>
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              Default is <code className="text-slate-400">http://localhost:8000</code> for local execution, or enter a cloud URL.
            </p>
          </div>

          {testResult && (
            <div
              className={`p-3 rounded-xl border text-xs flex items-start space-x-2.5 ${
                testResult.success
                  ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
                  : 'bg-amber-500/10 border-amber-500/30 text-amber-300'
              }`}
            >
              {testResult.success ? (
                <CheckCircle2 className="h-4 w-4 mt-0.5 flex-shrink-0 text-emerald-400" />
              ) : (
                <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-amber-400" />
              )}
              <div>
                <p className="font-semibold">{testResult.success ? 'Backend Connected' : 'Edge Mode Active'}</p>
                <p className="opacity-90">{testResult.message}</p>
              </div>
            </div>
          )}

          {/* Quick Terminal Guide */}
          <div className="bg-slate-950 p-3.5 rounded-xl border border-slate-800/80 space-y-2">
            <div className="flex items-center space-x-2 text-slate-400 text-xs font-semibold">
              <Terminal className="h-3.5 w-3.5 text-cyan-400" />
              <span>How to Run Local Backend:</span>
            </div>
            <pre className="bg-slate-900 p-2.5 rounded-lg text-xs font-mono text-cyan-300 overflow-x-auto border border-slate-800">
              python run_backend.py
            </pre>
            <p className="text-[11px] text-slate-400 leading-relaxed">
              Launches FastAPI + Uvicorn server on port 8000, loads PyTorch weights (<code className="text-slate-300">pinn_v2.pt</code>), and initializes the SQLite/PostgreSQL database.
            </p>
          </div>

          <div className="flex justify-end space-x-2 pt-2">
            <button
              onClick={onClose}
              className="px-4 py-2 text-xs font-medium text-slate-400 hover:text-white transition-colors"
            >
              Close
            </button>
            <button
              onClick={handleSave}
              className="px-4 py-2 text-xs font-semibold text-white bg-cyan-600 hover:bg-cyan-500 rounded-lg transition-colors shadow-sm"
            >
              Save & Reconnect
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
