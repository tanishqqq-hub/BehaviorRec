"use client";

import { useState } from "react";
import { fetchRank, type RankResponse } from "@/lib/api";

export default function SandboxPage() {
  const [userId, setUserId] = useState("257597");
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<RankResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetchRank(parseInt(userId, 10), query || undefined);
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Request failed");
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Recommendation Sandbox</h1>
        <p className="mt-2 text-slate-400">
          Test recommendations with score breakdown and retrieval candidates
        </p>
      </div>

      <div className="card flex flex-wrap items-end gap-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">User ID</label>
          <input className="input max-w-xs" value={userId} onChange={(e) => setUserId(e.target.value)} />
        </div>
        <div>
          <label className="mb-1 block text-sm text-slate-400">Search Query (optional)</label>
          <input className="input max-w-md" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Simulated search intent" />
        </div>
        <button className="btn" onClick={run} disabled={loading}>
          {loading ? "Ranking..." : "Get Recommendations"}
        </button>
      </div>

      {error && <div className="card border-red-800 text-red-300">{error}</div>}

      {result && (
        <>
          <div className="card">
            <h2 className="text-lg font-semibold">Intent</h2>
            <p className="mt-2 text-slate-300">
              Query: <span className="text-white">{result.query || "—"}</span>
            </p>
            <p className="text-slate-400">
              Type: {result.intent_type} | Confidence: {result.confidence}
            </p>
          </div>

          <div className="card">
            <h2 className="mb-4 text-lg font-semibold">Ranked Recommendations</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-700 text-slate-400">
                  <tr>
                    <th className="pb-2 pr-4">Item ID</th>
                    <th className="pb-2 pr-4">Score</th>
                    <th className="pb-2 pr-4">Content</th>
                    <th className="pb-2 pr-4">CF</th>
                    <th className="pb-2 pr-4">Popularity</th>
                    <th className="pb-2 pr-4">Affinity</th>
                    <th className="pb-2">Sources</th>
                  </tr>
                </thead>
                <tbody>
                  {result.recommendations.map((r) => (
                    <tr key={r.item_id} className="border-b border-slate-800">
                      <td className="py-2 pr-4 font-mono">{r.item_id}</td>
                      <td className="py-2 pr-4 text-brand-500">{r.score.toFixed(4)}</td>
                      <td className="py-2 pr-4">{r.breakdown.content.toFixed(3)}</td>
                      <td className="py-2 pr-4">{r.breakdown.collaborative.toFixed(3)}</td>
                      <td className="py-2 pr-4">{r.breakdown.popularity.toFixed(3)}</td>
                      <td className="py-2 pr-4">{r.breakdown.affinity.toFixed(3)}</td>
                      <td className="py-2 text-xs text-slate-500">{r.sources.join(", ")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <h2 className="mb-4 text-lg font-semibold">Retrieval Candidates (top 20)</h2>
            <div className="flex flex-wrap gap-2">
              {result.candidates.slice(0, 20).map((c) => (
                <span
                  key={c.item_id}
                  className="rounded bg-slate-800 px-2 py-1 font-mono text-xs"
                  title={c.sources.join(", ")}
                >
                  {c.item_id}
                </span>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
