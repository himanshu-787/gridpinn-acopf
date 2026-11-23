import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { ComparisonResponse, ModelDispatchOutput } from '../types';

interface DispatchComparisonChartProps {
  comparisonData?: ComparisonResponse['results'];
  singlePinn?: ModelDispatchOutput;
}

export const DispatchComparisonChart: React.FC<DispatchComparisonChartProps> = ({
  comparisonData,
  singlePinn,
}) => {
  // Structure data for Recharts: Gen 0 (Slack), Gen 1, Gen 2, Gen 3, Gen 4
  const data = [
    {
      name: 'Slack (Bus 0)',
      PINN: singlePinn ? singlePinn.slack_p_mw : comparisonData?.pinn?.slack_p_mw || 0,
      'AC-OPF': comparisonData?.ac_opf?.slack_p_mw || 0,
      'DC-OPF': comparisonData?.dc_opf?.slack_p_mw || 0,
      'Plain NN': comparisonData?.plain_nn?.slack_p_mw || 0,
    },
    {
      name: 'Gen 1 (Bus 1)',
      PINN: singlePinn ? singlePinn.generators_p_mw[0] : comparisonData?.pinn?.generators_p_mw[0] || 0,
      'AC-OPF': comparisonData?.ac_opf?.generators_p_mw[0] || 0,
      'DC-OPF': comparisonData?.dc_opf?.generators_p_mw[0] || 0,
      'Plain NN': comparisonData?.plain_nn?.generators_p_mw[0] || 0,
    },
    {
      name: 'Gen 2 (Bus 2)',
      PINN: singlePinn ? singlePinn.generators_p_mw[1] : comparisonData?.pinn?.generators_p_mw[1] || 0,
      'AC-OPF': comparisonData?.ac_opf?.generators_p_mw[1] || 0,
      'DC-OPF': comparisonData?.dc_opf?.generators_p_mw[1] || 0,
      'Plain NN': comparisonData?.plain_nn?.generators_p_mw[1] || 0,
    },
    {
      name: 'Gen 3 (Bus 5)',
      PINN: singlePinn ? singlePinn.generators_p_mw[2] : comparisonData?.pinn?.generators_p_mw[2] || 0,
      'AC-OPF': comparisonData?.ac_opf?.generators_p_mw[2] || 0,
      'DC-OPF': comparisonData?.dc_opf?.generators_p_mw[2] || 0,
      'Plain NN': comparisonData?.plain_nn?.generators_p_mw[2] || 0,
    },
    {
      name: 'Gen 4 (Bus 8)',
      PINN: singlePinn ? singlePinn.generators_p_mw[3] : comparisonData?.pinn?.generators_p_mw[3] || 0,
      'AC-OPF': comparisonData?.ac_opf?.generators_p_mw[3] || 0,
      'DC-OPF': comparisonData?.dc_opf?.generators_p_mw[3] || 0,
      'Plain NN': comparisonData?.plain_nn?.generators_p_mw[3] || 0,
    },
  ];

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 mb-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-semibold text-white">Generator Active Power Dispatch Schedule</h3>
          <p className="text-xs text-slate-400">Comparing active power allocations (Pg in MW) across solvers</p>
        </div>
        <div className="text-xs text-slate-400">Unit: MW</div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '0.5rem', color: '#fff' }}
              itemStyle={{ fontSize: '12px' }}
            />
            <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
            <Bar dataKey="PINN" fill="#10b981" radius={[4, 4, 0, 0]} />
            {comparisonData?.ac_opf && <Bar dataKey="AC-OPF" fill="#38bdf8" radius={[4, 4, 0, 0]} />}
            {comparisonData?.dc_opf && <Bar dataKey="DC-OPF" fill="#fbbf24" radius={[4, 4, 0, 0]} />}
            {comparisonData?.plain_nn && <Bar dataKey="Plain NN" fill="#a855f7" radius={[4, 4, 0, 0]} />}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
