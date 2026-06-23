"use client";

import { useEffect, useState } from "react";
import { fetchHealth, getApiBase } from "@/lib/api";

export function ApiStatus() {
  const [status, setStatus] = useState<"checking" | "online" | "offline">("checking");
  const [uptime, setUptime] = useState<number | null>(null);

  useEffect(() => {
    const check = () => {
      fetchHealth()
        .then((h) => {
          setStatus("online");
          setUptime(h.uptime_seconds);
        })
        .catch(() => setStatus("offline"));
    };
    check();
    const id = setInterval(check, 15000);
    return () => clearInterval(id);
  }, []);

  const color =
    status === "online" ? "text-green-400" : status === "offline" ? "text-red-400" : "text-yellow-400";

  return (
    <div className="flex items-center gap-2 text-xs text-slate-500">
      <span className={`inline-block h-2 w-2 rounded-full ${status === "online" ? "bg-green-400" : status === "offline" ? "bg-red-400" : "bg-yellow-400"}`} />
      <span className={color}>
        API {status}
        {uptime != null && status === "online" ? ` · ${uptime}s uptime` : ""}
      </span>
      <span className="text-slate-600">via {getApiBase()}</span>
    </div>
  );
}
