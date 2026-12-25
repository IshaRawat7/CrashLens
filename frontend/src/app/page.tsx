
"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Bell,
  CheckCircle2,
  CircleDot,
  Cpu,
  Database,
  RefreshCw,
  Server,
  ShieldCheck,
  Zap,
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

type Event = {
  id: number;
  timestamp: string;
  level: string;
  service: string;
  message: string;
};

type Overview = {
  total_events: number;
  total_alerts: number;
  severity_counts: Record<string, number>;
  current_risk: Risk | null;
};

export default function Dashboard() {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [events, setEvents] = useState<Event[]>([]);
  const [risks, setRisks] = useState<Risk[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  const fetchDashboard = useCallback(async () => {
    try {
      const [overviewRes, eventsRes, risksRes] = await Promise.all([
        fetch(`${API_URL}/api/overview`, { cache: "no-store" }),
        fetch(`${API_URL}/api/events?limit=8`, { cache: "no-store" }),
        fetch(`${API_URL}/api/risk-history?limit=20`, {
          cache: "no-store",
        }),
      ]);

      if (!overviewRes.ok || !eventsRes.ok || !risksRes.ok) {
        throw new Error("Unable to fetch monitoring data from the API.");
      }

      const overviewData = await overviewRes.json();
      const eventsData = await eventsRes.json();
      const risksData = await risksRes.json();

      setOverview(overviewData);
      setEvents(eventsData.events || []);
      setRisks(risksData.risk_history || []);
      setLastUpdated(new Date());
      setError("");
    } catch {
      setError("Cannot connect to CrashLens API. Check that FastAPI is running.");
    } finally {
      setLoading(false);
    }
  }, []);

useEffect(() => {
  const initialLoad = window.setTimeout(() => {
    void fetchDashboard();
  }, 0);

  const interval = window.setInterval(() => {
    void fetchDashboard();
  }, 5000);

  return () => {
    window.clearTimeout(initialLoad);
    window.clearInterval(interval);
  };
}, [fetchDashboard]);


  const currentRisk = overview?.current_risk;
  const riskLevel = currentRisk?.risk_level || "UNKNOWN";

  const chartData = [...risks]
    .reverse()
    .map((risk) => ({
      time: new Date(risk.timestamp).toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
      score: risk.risk_score,
    }));

  const severity = overview?.severity_counts || {};

  const formatTime = (timestamp: string) =>
    new Date(timestamp).toLocaleString();

  const severityColor = (level: string) => {
    switch (level.toUpperCase()) {
      case "CRITICAL":
        return "text-red-400 bg-red-400/10";
      case "ERROR":
        return "text-orange-400 bg-orange-400/10";
      case "WARNING":
      case "WARN":
        return "text-yellow-400 bg-yellow-400/10";
      case "INFO":
        return "text-blue-400 bg-blue-400/10";
      default:
        return "text-zinc-400 bg-zinc-400/10";
    }
  };

  return (
    <main className="min-h-screen bg-[#090d14] text-zinc-100">
      {/* Top navigation */}
      <header className="sticky top-0 z-20 border-b border-white/[0.07] bg-[#090d14]/95 backdrop-blur-xl">
        <div className="mx-auto flex max-w-[1500px] items-center justify-between px-5 py-4 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500/15 text-blue-400">
              <Activity size={22} />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">
                CrashLens<span className="text-blue-400"> AI</span>
              </h1>
              <p className="text-[11px] tracking-wider text-zinc-500">
                INTELLIGENT SYSTEM MONITORING
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5 text-xs text-emerald-400 sm:flex">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              API Connected
            </div>
            <button
              onClick={fetchDashboard}
              className="rounded-lg border border-white/10 p-2 text-zinc-400 transition hover:bg-white/5 hover:text-white"
              title="Refresh dashboard"
            >
              <RefreshCw size={17} />
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-[1500px] space-y-7 px-5 py-8 lg:px-8">
        {/* Page heading */}
        <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
              Monitoring / Overview
            </p>
            <h2 className="text-3xl font-bold tracking-tight">
              System Overview
            </h2>
            <p className="mt-2 text-sm text-zinc-500">
              Monitor system health, incidents and operational risk.
            </p>
          </div>

          <div className="text-xs text-zinc-500">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
              Auto-refresh enabled · 5 seconds
            </div>
            <p className="mt-1">
              Last updated:{" "}
              {lastUpdated ? lastUpdated.toLocaleTimeString() : "Waiting..."}
            </p>
          </div>
        </section>

        {/* Error message */}
        {error && (
          <div className="flex items-center gap-3 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
            <AlertTriangle size={18} />
            {error}
          </div>
        )}

        {loading && !overview ? (
          <div className="rounded-xl border border-white/10 bg-[#101722] p-10 text-center text-sm text-zinc-400">
            <RefreshCw className="mx-auto mb-3 animate-spin" />
            Connecting to CrashLens monitoring API...
          </div>
        ) : (
          <>
            {/* Metric cards */}
            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <MetricCard
                title="Total Log Events"
                value={overview?.total_events ?? 0}
                subtitle="Recorded in database"
                icon={<Database size={19} />}
                color="blue"
              />
              <MetricCard
                title="Total Alerts"
                value={overview?.total_alerts ?? 0}
                subtitle="Generated incidents"
                icon={<Bell size={19} />}
                color="orange"
              />
              <MetricCard
                title="Critical Events"
                value={severity.CRITICAL ?? 0}
                subtitle="Require attention"
                icon={<AlertTriangle size={19} />}
                color="red"
              />
              <MetricCard
                title="Current Risk Score"
                value={
                  currentRisk
                    ? currentRisk.risk_score.toFixed(2)
                    : "--"
                }
                subtitle={`Risk level: ${riskLevel}`}
                icon={<ShieldCheck size={19} />}
                color="emerald"
              />
            </section>

            {/* Main monitoring panels */}
            <section className="grid gap-5 xl:grid-cols-3">
              {/* Risk chart */}
              <div className="rounded-2xl border border-white/[0.07] bg-[#101722] p-5 xl:col-span-2">
                <div className="mb-6 flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold">System Risk History</h3>
                    <p className="mt-1 text-xs text-zinc-500">
                      Historical risk score from monitoring records
                    </p>
                  </div>
                  <div className="rounded-lg bg-blue-500/10 p-2 text-blue-400">
                    <Activity size={19} />
                  </div>
                </div>

                <div className="h-[260px] w-full">
                  {chartData.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={chartData}>
                        <defs>
                          <linearGradient
                            id="riskGradient"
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
                          fill="url(#riskGradient)"
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="flex h-full items-center justify-center text-sm text-zinc-500">
                      No risk history available yet.
                    </div>
                  )}
                </div>
              </div>

              {/* Severity panel */}
              <div className="rounded-2xl border border-white/[0.07] bg-[#101722] p-5">
                <div className="mb-6 flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold">Event Severity</h3>
                    <p className="mt-1 text-xs text-zinc-500">
                      Distribution of recorded logs
                    </p>
                  </div>
                  <Zap size={19} className="text-yellow-400" />
                </div>

                <div className="space-y-6">
                  {[
                    { label: "CRITICAL", color: "bg-red-400" },
                    { label: "ERROR", color: "bg-orange-400" },
                    { label: "WARNING", color: "bg-yellow-400" },
                    { label: "INFO", color: "bg-blue-400" },
                  ].map((item) => {
                    const count = severity[item.label] ?? 0;
                    const total = overview?.total_events ?? 0;
                    const percentage =
                      total > 0 ? (count / total) * 100 : 0;

                    return (
                      <div key={item.label}>
                        <div className="mb-2 flex justify-between text-xs">
                          <span className="text-zinc-400">
                            {item.label}
                          </span>
                          <span className="font-medium text-zinc-200">
                            {count}
                          </span>
                        </div>
                        <div className="h-2 overflow-hidden rounded-full bg-white/[0.06]">
                          <div
                            className={`h-full rounded-full ${item.color} transition-all`}
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div className="mt-8 border-t border-white/[0.07] pt-5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-zinc-500">
                      Total recorded events
                    </span>
                    <span className="text-lg font-bold">
                      {overview?.total_events ?? 0}
                    </span>
                  </div>
                </div>
              </div>
            </section>

            {/* System health */}
            <section className="grid gap-4 sm:grid-cols-3">
              <HealthCard
                title="CPU Utilization"
                value={currentRisk?.cpu_percent}
                icon={<Cpu size={18} />}
              />
              <HealthCard
                title="Memory Utilization"
                value={currentRisk?.memory_percent}
                icon={<Server size={18} />}
              />
              <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5">
                <div className="flex items-center gap-2 text-zinc-400">
                  <CircleDot size={18} />
                  <span className="text-sm">System Status</span>
                </div>
                <div className="mt-4 flex items-center gap-2">
                  <CheckCircle2 size={21} className="text-emerald-400" />
                  <span className="text-xl font-semibold">
                    {riskLevel === "HIGH" || riskLevel === "CRITICAL"
                      ? "Attention"
                      : "Operational"}
                  </span>
                </div>
                <p className="mt-2 text-xs text-zinc-500">
                  Based on latest recorded risk level
                </p>
              </div>
            </section>

            {/* Recent events */}
            <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101722]">
              <div className="flex items-center justify-between border-b border-white/[0.07] p-5">
                <div>
                  <h3 className="font-semibold">Recent Log Events</h3>
                  <p className="mt-1 text-xs text-zinc-500">
                    Latest events received by the monitoring engine
                  </p>
                </div>
                <Activity size={19} className="text-blue-400" />
              </div>

              {events.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="bg-white/[0.02] text-xs text-zinc-500">
                      <tr>
                        <th className="px-5 py-3 font-medium">Severity</th>
                        <th className="px-5 py-3 font-medium">Service</th>
                        <th className="px-5 py-3 font-medium">Message</th>
                        <th className="px-5 py-3 font-medium">Timestamp</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.05]">
                      {events.map((event) => (
                        <tr
                          key={event.id}
                          className="transition hover:bg-white/[0.02]"
                        >
                          <td className="whitespace-nowrap px-5 py-4">
                            <span
                              className={`rounded-md px-2 py-1 text-[10px] font-semibold ${severityColor(
                                event.level
                              )}`}
                            >
                              {event.level}
                            </span>
                          </td>
                          <td className="whitespace-nowrap px-5 py-4 text-zinc-300">
                            {event.service || "Unknown"}
                          </td>
                          <td className="min-w-[220px] max-w-[400px] px-5 py-4 text-zinc-400">
                            <p className="truncate">{event.message}</p>
                          </td>
                          <td className="whitespace-nowrap px-5 py-4 text-xs text-zinc-500">
                            {formatTime(event.timestamp)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="p-8 text-center text-sm text-zinc-500">
                  No log events recorded yet.
                </p>
              )}
            </section>
          </>
        )}

        <footer className="flex flex-col justify-between gap-2 border-t border-white/[0.07] pt-5 text-xs text-zinc-600 sm:flex-row">
          <p>CrashLens AI · Intelligent System Monitoring</p>
          <p>FastAPI · Next.js · SQLite</p>
        </footer>
      </div>
    </main>
  );
}

function MetricCard({
  title,
  value,
  subtitle,
  icon,
  color,
}: {
  title: string;
  value: string | number;
  subtitle: string;
  icon: React.ReactNode;
  color: string;
}) {
  const colors: Record<string, string> = {
    blue: "text-blue-400 bg-blue-400/10",
    orange: "text-orange-400 bg-orange-400/10",
    red: "text-red-400 bg-red-400/10",
    emerald: "text-emerald-400 bg-emerald-400/10",
  };

  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5 transition hover:border-white/15">
      <div className="flex items-center justify-between">
        <p className="text-sm text-zinc-400">{title}</p>
        <div className={`rounded-lg p-2 ${colors[color]}`}>{icon}</div>
      </div>
      <p className="mt-5 text-3xl font-bold tracking-tight">{value}</p>
      <p className="mt-2 text-xs text-zinc-500">{subtitle}</p>
    </div>
  );
}

function HealthCard({
  title,
  value,
  icon,
}: {
  title: string;
  value?: number;
  icon: React.ReactNode;
}) {
  const percentage = value ?? 0;

  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5">
      <div className="flex items-center gap-2 text-zinc-400">
        {icon}
        <span className="text-sm">{title}</span>
      </div>
      <div className="mt-4 flex items-end justify-between">
        <span className="text-2xl font-bold">
          {value !== undefined ? `${percentage.toFixed(1)}%` : "--"}
        </span>
        <span className="text-xs text-zinc-500">Latest reading</span>
      </div>
      <div className="mt-4 h-1.5 overflow-hidden rounded-full bg-white/[0.06]">
        <div
          className="h-full rounded-full bg-blue-400 transition-all"
          style={{ width: `${Math.min(100, Math.max(0, percentage))}%` }}
        />
      </div>
    </div>
  );
}
