"use client";

import { useEffect, useState } from "react";
import { fetchHealth, fetchMetrics, type MetricsResponse } from "@/lib/api";

export default function DashboardPage() {
  const [health, setHealth] = useState<{ status: string; uptime_seconds: number } | null>(null);
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchHealth(), fetchMetrics()])
      .then(([h, m]) => { setHealth(h); setMetrics(m); })
      .catch((e) => setError(e.message));
  }, []);

  const evalMetrics = metrics?.evaluation_metrics || {};

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Executive Dashboard</h1>
        <p className="mt-2 text-slate-400">System health, evaluation metrics, and model status</p>
      </div>

      {error && (
        <div className="card border-red-800 bg-red-950/40 text-red-300">
          <p>API unavailable: {error}</p>
          <p className="mt-2 text-sm text-slate-400">
            Start backend: <code>python scripts/run_api.py</code> then restart frontend
            (<code>npm run dev</code>) to pick up the /backend proxy.
          </p>
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-3">
        <div className="card">
          <h2 className="text-sm font-medium text-slate-400">System Health</h2>
          <p className="mt-2 text-2xl font-bold text-green-400">
            {health?.status || metrics?.system_health || "—"}
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Uptime: {health?.uptime_seconds ?? 0}s
          </p>
        </div>
        <div className="card">
          <h2 className="text-sm font-medium text-slate-400">Users Evaluated</h2>
          <p className="mt-2 text-2xl font-bold">
            {(evalMetrics.num_users_evaluated as number) ?? "—"}
          </p>
        </div>
        <div className="card">
          <h2 className="text-sm font-medium text-slate-400">Catalog Coverage</h2>
          <p className="mt-2 text-2xl font-bold">
            {evalMetrics.coverage != null
              ? `${((evalMetrics.coverage as number) * 100).toFixed(2)}%`
              : "—"}
          </p>
        </div>
      </div>

      <div className="card">
        <h2 className="mb-4 text-lg font-semibold">Evaluation Metrics</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {["precision_at_k", "recall_at_k", "map_at_k", "ndcg_at_k"].map((key) => (
            <div key={key} className="rounded-lg bg-slate-800/50 p-4">
              <h3 className="text-xs uppercase text-slate-500">{key.replace(/_/g, " ")}</h3>
              <pre className="mt-2 text-sm text-brand-500">
                {evalMetrics[key]
                  ? JSON.stringify(evalMetrics[key], null, 2)
                  : "Not available"}
              </pre>
            </div>
          ))}
        </div>
        <p className="mt-4 text-sm text-slate-500">
          Diversity: {evalMetrics.diversity ?? "—"}
        </p>
      </div>

      <div className="card">
        <h2 className="mb-4 text-lg font-semibold">Model Artifacts</h2>
        <ul className="space-y-2 text-sm text-slate-400">
          {metrics?.model_artifacts
            ? Object.entries(metrics.model_artifacts).map(([k, v]) => (
                <li key={k}><span className="text-slate-200">{k}</span>: {v}</li>
              ))
            : <li>No artifacts loaded</li>}
        </ul>
      </div>
    </div>
  );
}
