
"use client";

import { useCallback, useEffect, useState } from "react";
import { Activity, RefreshCw, Radio, AlertTriangle } from "lucide-react";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Event = {
  id: number;
  timestamp: string;
  level: string;
  service: string;
  message: string;
};

export default function MonitoringPage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updated, setUpdated] = useState<Date | null>(null);

  const loadEvents = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/events?limit=100`, {
        cache: "no-store",
      });

      if (!response.ok) {
        throw new Error("Unable to retrieve log events.");
      }

      const data = await response.json();
      setEvents(data.events || []);
      setUpdated(new Date());
      setError("");
    } catch {
      setError("Unable to connect to CrashLens API.");
    } finally {
      setLoading(false);
    }
  }, []);

useEffect(() => {
  const initialLoad = window.setTimeout(() => {
    void loadEvents();
  }, 0);

  const timer = window.setInterval(() => {
    void loadEvents();
  }, 5000);

  return () => {
    window.clearTimeout(initialLoad);
    window.clearInterval(timer);
  };
}, [loadEvents]);

  const critical = events.filter(
    (event) => event.level.toUpperCase() === "CRITICAL"
  ).length;

  const errors = events.filter(
    (event) => event.level.toUpperCase() === "ERROR"
  ).length;

  const badgeStyle = (level: string) => {
    const styles: Record<string, string> = {
      CRITICAL: "bg-red-500/10 text-red-400 border-red-500/20",
      ERROR: "bg-orange-500/10 text-orange-400 border-orange-500/20",
      WARNING: "bg-yellow-500/10 text-yellow-400 border-yellow-500/20",
      INFO: "bg-blue-500/10 text-blue-400 border-blue-500/20",
    };

    return styles[level.toUpperCase()] ||
      "bg-zinc-500/10 text-zinc-400 border-zinc-500/20";
  };

  return (
    <main className="min-h-screen p-5 lg:p-8">
      <div className="mx-auto max-w-[1400px] space-y-7">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
              Monitoring / Live Events
            </p>
            <h1 className="text-3xl font-bold tracking-tight">
              Live Monitoring
            </h1>
            <p className="mt-2 text-sm text-zinc-500">
              Real-time view of events recorded by the monitoring engine.
            </p>
          </div>

          <button
            onClick={loadEvents}
            className="flex items-center gap-2 self-start rounded-lg border border-white/10 px-4 py-2 text-sm text-zinc-300 transition hover:bg-white/5"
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

        <div className="grid gap-4 sm:grid-cols-3">
          <StatCard
            title="Total Events"
            value={events.length}
            icon={<Activity size={20} />}
          />
          <StatCard
            title="Critical Events"
            value={critical}
            icon={<AlertTriangle size={20} />}
          />
          <StatCard
            title="Error Events"
            value={errors}
            icon={<Radio size={20} />}
          />
        </div>

        <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101722]">
          <div className="flex flex-col justify-between gap-3 border-b border-white/[0.07] p-5 sm:flex-row sm:items-center">
            <div>
              <h2 className="font-semibold">Event Stream</h2>
              <p className="mt-1 text-xs text-zinc-500">
                Latest 100 recorded events
              </p>
            </div>

            <div className="flex items-center gap-2 text-xs text-emerald-400">
              <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
              Auto-refresh · 5 seconds
            </div>
          </div>

          {loading ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              Loading events...
            </p>
          ) : events.length === 0 ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              No events recorded yet.
            </p>
          ) : (
            <div className="divide-y divide-white/[0.05]">
              {events.map((event) => (
                <div
                  key={event.id}
                  className="flex flex-col gap-3 p-5 transition hover:bg-white/[0.02] sm:flex-row sm:items-center"
                >
                  <div className="w-28 shrink-0">
                    <span
                      className={`inline-flex rounded-md border px-2 py-1 text-[10px] font-semibold ${badgeStyle(
                        event.level
                      )}`}
                    >
                      {event.level}
                    </span>
                  </div>

                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-zinc-200">
                      {event.service || "Unknown service"}
                    </p>
                    <p className="mt-1 break-words text-sm text-zinc-500">
                      {event.message}
                    </p>
                  </div>

                  <p className="shrink-0 text-xs text-zinc-600">
                    {new Date(event.timestamp).toLocaleString()}
                  </p>
                </div>
              ))}
            </div>
          )}
        </section>

        <p className="text-xs text-zinc-600">
          Last updated: {updated ? updated.toLocaleTimeString() : "Waiting..."}
        </p>
      </div>
    </main>
  );
}

function StatCard({
  title,
  value,
  icon,
}: {
  title: string;
  value: number;
  icon: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5">
      <div className="flex items-center justify-between text-zinc-400">
        <span className="text-sm">{title}</span>
        {icon}
      </div>
      <p className="mt-5 text-3xl font-bold">{value}</p>
    </div>
  );
}
