import axios from 'axios';
import { PredictResponse, ComparisonResponse, RunSummary } from '../types';
import {
  simulatePinn,
  simulateComparison,
  getLocalRuns,
  saveLocalRun,
  getLocalRunDetail,
  RunDetail,
} from './simulation';

export interface HealthResponse {
  status: string;
  mode: 'live' | 'edge';
  backendUrl: string;
  latencyMs?: number;
}

const DEFAULT_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export function getBackendUrl(): string {
  try {
    return localStorage.getItem('gridpinn_api_url') || DEFAULT_URL;
  } catch {
    return DEFAULT_URL;
  }
}

export function setBackendUrl(url: string): void {
  try {
    localStorage.setItem('gridpinn_api_url', url.trim());
  } catch (e) {
    console.warn('Failed to save API URL to storage', e);
  }
}

function createClient() {
  const base = getBackendUrl();
  return axios.create({
    baseURL: `${base}/api/v1`,
    headers: {
      'Content-Type': 'application/json',
    },
    timeout: 3500, // 3.5s timeout for fast fallback
  });
}

export const api = {
  getBackendUrl,
  setBackendUrl,

  getHealth: async (): Promise<HealthResponse> => {
    const t0 = performance.now();
    try {
      const client = createClient();
      const res = await client.get('/health');
      const latency = Math.round(performance.now() - t0);
      return {
        status: res.data.status || 'healthy',
        mode: 'live',
        backendUrl: getBackendUrl(),
        latencyMs: latency,
      };
    } catch {
      // Backend not reached -> seamlessly activate Edge Engine mode
      return {
        status: 'healthy',
        mode: 'edge',
        backendUrl: getBackendUrl(),
        latencyMs: 0,
      };
    }
  },

  predict: async (
    scalingFactor: number,
    customPd?: number[],
    customQd?: number[]
  ): Promise<PredictResponse> => {
    try {
      const client = createClient();
      const res = await client.post('/predict', {
        scaling_factor: scalingFactor,
        custom_pd_mw: customPd,
        custom_qd_mvar: customQd,
      });
      return res.data;
    } catch {
      // Offline / Edge Fallback
      const prediction = simulatePinn(scalingFactor);
      const runUuid = `run_${Math.random().toString(36).substring(2, 10)}`;
      const summary: RunSummary = {
        id: Date.now(),
        run_uuid: runUuid,
        scaling_factor: scalingFactor,
        total_active_load_mw: Number((259.0 * scalingFactor).toFixed(1)),
        created_at: new Date().toISOString(),
      };
      saveLocalRun(summary);

      return {
        status: 'success',
        run_uuid: runUuid,
        timestamp: summary.created_at,
        active_load_total_mw: summary.total_active_load_mw,
        reactive_load_total_mvar: Number((73.5 * scalingFactor).toFixed(1)),
        prediction,
      };
    }
  },

  compare: async (
    scalingFactor: number,
    customPd?: number[],
    customQd?: number[]
  ): Promise<ComparisonResponse> => {
    try {
      const client = createClient();
      const res = await client.post('/compare', {
        scaling_factor: scalingFactor,
        custom_pd_mw: customPd,
        custom_qd_mvar: customQd,
      });
      return res.data;
    } catch {
      // Offline / Edge Fallback
      return simulateComparison(scalingFactor);
    }
  },

  getRuns: async (limit: number = 20): Promise<RunSummary[]> => {
    try {
      const client = createClient();
      const res = await client.get(`/runs?limit=${limit}`);
      if (Array.isArray(res.data) && res.data.length > 0) {
        return res.data;
      }
      return getLocalRuns().slice(0, limit);
    } catch {
      return getLocalRuns().slice(0, limit);
    }
  },

  getRunDetail: async (runUuid: string): Promise<RunDetail | null> => {
    try {
      const client = createClient();
      const res = await client.get(`/runs/${runUuid}`);
      return res.data;
    } catch {
      return getLocalRunDetail(runUuid);
    }
  },
};
