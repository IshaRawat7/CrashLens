
"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  Cpu,
  Database,
  RefreshCw,
  ShieldCheck,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Risk = {
  id: number;
  timestamp: string;
  risk_score: number;
  risk_level: string;
  cpu_percent: number;
  memory_percent: number;
  error_count: number;
};

export default function HealthPage() {
  const [risks, setRisks] = useState<Risk[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHealth = useCallback(async () => {
    try {
      const response = await fetch(
        `${API_URL}/api/risk-history?limit=100`,
        { cache: "no-store" }
      );

      if (!response.ok) {
        throw new Error("Could not retrieve risk history.");
      }

      const data = await response.json();
      setRisks(data.risk_history || []);
      setError("");
    } catch {
      setError("Unable to connect to CrashLens API.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  const initialLoad = window.setTimeout(() => {
    void fetchHealth();
  }, 0);

  const timer = window.setInterval(() => {
    void fetchHealth();
  }, 5000);

  return () => {
    window.clearTimeout(initialLoad);
    window.clearInterval(timer);
  };
}, [fetchHealth]);

  const latest = risks[0];

  const chartData = [...risks].reverse().map((risk) => ({
    time: new Date(risk.timestamp).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    }),
    score: risk.risk_score,
  }));

  const riskColor = (level?: string) => {
    switch (level?.toUpperCase()) {
      case "CRITICAL":
        return "text-red-400";
      case "HIGH":
        return "text-orange-400";
      case "MEDIUM":
        return "text-yellow-400";
      case "LOW":
        return "text-emerald-400";
      default:
        return "text-zinc-400";
    }
  };

  return (
    <main className="min-h-screen p-5 lg:p-8">
      <div className="mx-auto max-w-[1400px] space-y-7">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
              Monitoring / System Health
            </p>
            <h1 className="text-3xl font-bold tracking-tight">
              System Health
            </h1>
            <p className="mt-2 text-sm text-zinc-500">
              Resource utilization and historical risk assessment.
            </p>
          </div>

          <button
            onClick={fetchHealth}
            className="flex items-center gap-2 rounded-lg border border-white/10 px-4 py-2 text-sm text-zinc-300 hover:bg-white/5"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {error && (
          <div className="rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        {loading ? (
          <p className="rounded-xl border border-white/10 bg-[#101722] p-8 text-center text-sm text-zinc-400">
            Loading system health...
          </p>
        ) : (
          <>
            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <Metric
                title="CPU Utilization"
                value={latest?.cpu_percent}
                suffix="%"
                icon={<Cpu size={20} />}
              />
              <Metric
                title="Memory Utilization"
                value={latest?.memory_percent}
                suffix="%"
                icon={<Database size={20} />}
              />
              <Metric
                title="Risk Score"
                value={latest?.risk_score}
                suffix="/100"
                icon={<ShieldCheck size={20} />}
              />
              <Metric
                title="Recent Errors"
                value={latest?.error_count}
                suffix=""
                icon={<Activity size={20} />}
              />
            </section>

            <section className="grid gap-5 xl:grid-cols-3">
              <div className="rounded-2xl border border-white/[0.07] bg-[#101722] p-6 xl:col-span-1">
                <p className="text-sm text-zinc-400">
                  Current Risk Classification
                </p>

                <p
                  className={`mt-6 text-4xl font-bold ${riskColor(
                    latest?.risk_level
                  )}`}
                >
                  {latest?.risk_level || "UNKNOWN"}
                </p>

                <p className="mt-3 text-sm text-zinc-500">
                  {latest
                    ? `Latest score: ${latest.risk_score.toFixed(2)}`
                    : "No risk readings available."}
                </p>

                <div className="mt-6 border-t border-white/[0.07] pt-5">
                  <p className="text-xs text-zinc-500">
                    Recorded risk readings
                  </p>
                  <p className="mt-2 text-2xl font-bold">{risks.length}</p>
                </div>

                <p className="mt-5 text-xs text-zinc-600">
                  Risk classification is based on the existing heuristic
                  scoring engine.
                </p>
              </div>

              <div className="rounded-2xl border border-white/[0.07] bg-[#101722] p-5 xl:col-span-2">
                <h2 className="font-semibold">Risk Trend</h2>
                <p className="mt-1 text-xs text-zinc-500">
                  Historical risk scores
                </p>

                <div className="mt-5 h-[280px]">
                  {chartData.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={chartData}>
                        <defs>
                          <linearGradient
                            id="healthGradient"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="0%"
                              stopColor="#3b82f6"
                              stopOpacity={0.3}
                            />
                            <stop
                              offset="100%"
                              stopColor="#3b82f6"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>

                        <CartesianGrid
                          stroke="#ffffff0c"
                          vertical={false}
                        />
                        <XAxis
                          dataKey="time"
                          tick={{ fill: "#71717a", fontSize: 11 }}
                          axisLine={false}
                          tickLine={false}
                        />
                        <YAxis
                          domain={[0, 100]}
                          tick={{ fill: "#71717a", fontSize: 11 }}
                          axisLine={false}
                          tickLine={false}
                        />
                        <Tooltip
                          contentStyle={{
                            background: "#151e2b",
                            border: "1px solid #ffffff15",
                            borderRadius: "10px",
                            color: "#fff",
                          }}
                        />
                        <Area
                          type="monotone"
                          dataKey="score"
                          stroke="#3b82f6"
                          strokeWidth={2}
                          fill="url(#healthGradient)"
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="flex h-full items-center justify-center text-sm text-zinc-500">
                      No historical risk readings yet.
                    </div>
                  )}
                </div>
              </div>
            </section>

            <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101722]">
              <div className="border-b border-white/[0.07] p-5">
                <h2 className="font-semibold">Risk History</h2>
                <p className="mt-1 text-xs text-zinc-500">
                  Previously recorded system assessments
                </p>
              </div>

              <div className="divide-y divide-white/[0.05]">
                {risks.map((risk) => (
                  <div
                    key={risk.id}
                    className="flex flex-wrap items-center justify-between gap-4 p-5"
                  >
                    <div>
                      <p className="text-sm font-medium text-zinc-200">
                        Risk assessment #{risk.id}
                      </p>
                      <p className="mt-1 text-xs text-zinc-500">
                        {new Date(risk.timestamp).toLocaleString()}
                      </p>
                    </div>

                    <div className="flex items-center gap-6">
                      <span className={`text-sm font-semibold ${riskColor(risk.risk_level)}`}>
                        {risk.risk_level}
                      </span>
                      <span className="text-lg font-bold">
                        {risk.risk_score.toFixed(2)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </>
        )}
      </div>
    </main>
  );
}

function Metric({
  title,
  value,
  suffix,
  icon,
}: {
  title: string;
  value?: number;
  suffix: string;
  icon: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5">
      <div className="flex items-center justify-between text-zinc-400">
        <span className="text-sm">{title}</span>
        {icon}
      </div>
      <p className="mt-5 text-3xl font-bold">
        {value !== undefined ? `${value.toFixed(2)}${suffix}` : "--"}
      </p>
    </div>
  );
}
