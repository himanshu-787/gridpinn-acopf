import axios from 'axios';
import { PredictResponse, ComparisonResponse, RunSummary } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const client = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  getHealth: async () => {
    const res = await client.get('/health');
    return res.data;
  },

  predict: async (scalingFactor: number, customPd?: number[], customQd?: number[]): Promise<PredictResponse> => {
    const res = await client.post('/predict', {
      scaling_factor: scalingFactor,
      custom_pd_mw: customPd,
      custom_qd_mvar: customQd,
    });
    return res.data;
  },

  compare: async (scalingFactor: number, customPd?: number[], customQd?: number[]): Promise<ComparisonResponse> => {
    const res = await client.post('/compare', {
      scaling_factor: scalingFactor,
      custom_pd_mw: customPd,
      custom_qd_mvar: customQd,
    });
    return res.data;
  },

  getRuns: async (limit: number = 20): Promise<RunSummary[]> => {
    const res = await client.get(`/runs?limit=${limit}`);
    return res.data;
  },
};
