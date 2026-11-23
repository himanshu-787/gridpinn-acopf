import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceArea,
} from 'recharts';
import { ComparisonResponse, ModelDispatchOutput } from '../types';

interface VoltageProfileChartProps {
  comparisonData?: ComparisonResponse['results'];
  singlePinn?: ModelDispatchOutput;
}

export const VoltageProfileChart: React.FC<VoltageProfileChartProps> = ({
  comparisonData,
  singlePinn,
}) => {
  const vmPinn = singlePinn ? singlePinn.voltages_vm_pu : comparisonData?.pinn?.voltages_vm_pu || [];
  const vmAc = comparisonData?.ac_opf?.voltages_vm_pu || [];
  const vmPlain = comparisonData?.plain_nn?.voltages_vm_pu || [];

  const data = Array.from({ length: 14 }, (_, i) => ({
    name: `Bus ${i}`,
    PINN: vmPinn[i] || 1.0,
    ...(vmAc.length > 0 && { 'AC-OPF': vmAc[i] }),
    ...(vmPlain.length > 0 && { 'Plain NN': vmPlain[i] }),
  }));

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 mb-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-semibold text-white">Bus Voltage Magnitude Profile</h3>
          <p className="text-xs text-slate-400">Safe voltage operational band: 0.94 p.u. to 1.06 p.u.</p>
        </div>
        <div className="text-xs text-slate-400">Unit: p.u.</div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <YAxis domain={[0.92, 1.08]} stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '0.5rem', color: '#fff' }}
              itemStyle={{ fontSize: '12px' }}
            />
            <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
            <ReferenceArea y1={0.94} y2={1.06} fill="#10b981" fillOpacity={0.06} />
            <Line type="monotone" dataKey="PINN" stroke="#10b981" strokeWidth={2} dot={{ r: 3 }} />
            {vmAc.length > 0 && <Line type="monotone" dataKey="AC-OPF" stroke="#38bdf8" strokeWidth={2} dot={{ r: 3 }} />}
            {vmPlain.length > 0 && <Line type="monotone" dataKey="Plain NN" stroke="#a855f7" strokeWidth={1.5} strokeDasharray="4 4" dot={{ r: 2 }} />}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
