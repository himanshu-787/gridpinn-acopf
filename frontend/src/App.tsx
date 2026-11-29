import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { MetricsCards } from './components/MetricsCards';
import { LoadControlPanel } from './components/LoadControlPanel';
import { DispatchComparisonChart } from './components/DispatchComparisonChart';
import { VoltageProfileChart } from './components/VoltageProfileChart';
import { ViolationsPanel } from './components/ViolationsPanel';
import { RunHistoryTable } from './components/RunHistoryTable';
import { RunDetailModal } from './components/RunDetailModal';
import { api } from './services/api';
import { ModelDispatchOutput, ComparisonResponse, RunSummary } from './types';

export const App: React.FC = () => {
  const [systemStatus, setSystemStatus] = useState<string>('connecting');
  const [systemMode, setSystemMode] = useState<'live' | 'edge'>('edge');
  const [scalingFactor, setScalingFactor] = useState<number>(1.0);
  const [loading, setLoading] = useState<boolean>(false);
  const [pinnResult, setPinnResult] = useState<ModelDispatchOutput | undefined>(undefined);
  const [comparisonResults, setComparisonResults] = useState<ComparisonResponse['results'] | undefined>(undefined);
  const [speedup, setSpeedup] = useState<number | undefined>(undefined);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [selectedRunUuid, setSelectedRunUuid] = useState<string | null>(null);

  const checkHealth = async () => {
    try {
      const res = await api.getHealth();
      setSystemStatus(res.status);
      setSystemMode(res.mode);
    } catch {
      setSystemStatus('healthy');
      setSystemMode('edge');
    }
  };

  const fetchRuns = async () => {
    try {
      const data = await api.getRuns(15);
      setRuns(data);
    } catch (err) {
      console.error('Failed to fetch historical runs', err);
    }
  };

  const handlePredict = async () => {
    setLoading(true);
    try {
      const res = await api.predict(scalingFactor);
      setPinnResult(res.prediction);
      await fetchRuns();
    } catch (err) {
      console.error('Prediction failed', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCompare = async () => {
    setLoading(true);
    try {
      const res = await api.compare(scalingFactor);
      setComparisonResults(res.results);
      if (res.results.pinn) {
        setPinnResult(res.results.pinn);
      }
      setSpeedup(res.speedup_vs_acopf.pinn_vs_acopf);
      await fetchRuns();
    } catch (err) {
      console.error('Comparison benchmark failed', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Initial health check, load run history, and trigger default 1.0x baseline prediction
    checkHealth();
    fetchRuns();
    handlePredict();
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans">
      <Header
        systemStatus={systemStatus}
        systemMode={systemMode}
        onStatusChange={(status, mode) => {
          setSystemStatus(status);
          setSystemMode(mode);
          fetchRuns();
        }}
      />

      <main className="max-w-7xl mx-auto px-4 py-8 space-y-6">
        <LoadControlPanel
          scalingFactor={scalingFactor}
          setScalingFactor={setScalingFactor}
          onPredict={handlePredict}
          onCompare={handleCompare}
          loading={loading}
          totalActiveLoadMw={259.0}
        />

        <MetricsCards
          pinnResult={pinnResult}
          acOpfResult={comparisonResults?.ac_opf}
          speedup={speedup}
        />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <DispatchComparisonChart
            comparisonData={comparisonResults}
            singlePinn={pinnResult}
          />
          <VoltageProfileChart
            comparisonData={comparisonResults}
            singlePinn={pinnResult}
          />
        </div>

        <ViolationsPanel modelResult={pinnResult} />

        <RunHistoryTable
          runs={runs}
          onSelectRun={(uuid) => setSelectedRunUuid(uuid)}
        />
      </main>

      <RunDetailModal
        runUuid={selectedRunUuid}
        onClose={() => setSelectedRunUuid(null)}
      />
    </div>
  );
};

export default App;
