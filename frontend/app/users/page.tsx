"use client";

import { useState } from "react";
import { fetchUserProfile, type UserProfile } from "@/lib/api";

export default function UsersPage() {
  const [userId, setUserId] = useState("257597");
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const loadProfile = async () => {
    setLoading(true);
    setError(null);
    try {
      const p = await fetchUserProfile(parseInt(userId, 10));
      setProfile(p);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load profile");
      setProfile(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">User Intelligence</h1>
        <p className="mt-2 text-slate-400">User profile visualization and category affinity</p>
      </div>

      <div className="card flex flex-wrap items-end gap-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">User ID</label>
          <input
            className="input max-w-xs"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            placeholder="visitorid"
          />
        </div>
        <button className="btn" onClick={loadProfile} disabled={loading}>
          {loading ? "Loading..." : "Load Profile"}
        </button>
      </div>

      {error && <div className="card border-red-800 text-red-300">{error}</div>}

      {profile && (
        <div className="grid gap-6 md:grid-cols-2">
          <div className="card">
            <h2 className="text-lg font-semibold">Profile Summary</h2>
            <dl className="mt-4 space-y-3 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-400">User ID</dt>
                <dd>{profile.user_id}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-400">Interactions</dt>
                <dd>{profile.interaction_count}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-400">Activity Level</dt>
                <dd className="capitalize">{profile.activity_level}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-400">Preferred Event</dt>
                <dd>{profile.preferred_event}</dd>
              </div>
            </dl>
          </div>

          <div className="card">
            <h2 className="text-lg font-semibold">Category Affinity</h2>
            <div className="mt-4 space-y-2">
              {Object.entries(profile.top_categories).map(([cat, weight]) => (
                <div key={cat}>
                  <div className="flex justify-between text-sm">
                    <span>Category {cat}</span>
                    <span>{(weight * 100).toFixed(1)}%</span>
                  </div>
                  <div className="mt-1 h-2 rounded-full bg-slate-800">
                    <div
                      className="h-2 rounded-full bg-brand-500"
                      style={{ width: `${weight * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card md:col-span-2">
            <h2 className="text-lg font-semibold">Interests</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {profile.interests.map((i) => (
                <span key={i} className="rounded-full bg-slate-800 px-3 py-1 text-sm">
                  {i}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
