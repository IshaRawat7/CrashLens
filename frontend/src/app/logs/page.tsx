
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Search,
  RefreshCw,
  FileSearch,
  Filter,
  X,
} from "lucide-react";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Event = {
  id: number;
  timestamp: string;
  level: string;
  service: string;
  message: string;
  source?: string;
};

const levels = ["ALL", "CRITICAL", "ERROR", "WARNING", "INFO", "UNKNOWN"];

export default function LogExplorerPage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [search, setSearch] = useState("");
  const [level, setLevel] = useState("ALL");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchEvents = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/events?limit=500`, {
        cache: "no-store",
      });

      if (!response.ok) {
        throw new Error("Could not retrieve logs.");
      }

      const data = await response.json();
      setEvents(data.events || []);
      setError("");
    } catch {
      setError("Unable to connect to CrashLens API.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  const initialLoad = window.setTimeout(() => {
    void fetchEvents();
  }, 0);

  const timer = window.setInterval(() => {
    void fetchEvents();
  }, 5000);

  return () => {
    window.clearTimeout(initialLoad);
    window.clearInterval(timer);
  };
}, [fetchEvents]);

  const filteredEvents = useMemo(() => {
    return events.filter((event) => {
      const matchesLevel =
        level === "ALL" || event.level.toUpperCase() === level;

      const query = search.toLowerCase();

      const matchesSearch =
        event.message.toLowerCase().includes(query) ||
        (event.service || "").toLowerCase().includes(query) ||
        (event.source || "").toLowerCase().includes(query);

      return matchesLevel && matchesSearch;
    });
  }, [events, search, level]);

  const severityStyle = (severity: string) => {
    const styles: Record<string, string> = {
      CRITICAL: "bg-red-500/10 text-red-400",
      ERROR: "bg-orange-500/10 text-orange-400",
      WARNING: "bg-yellow-500/10 text-yellow-400",
      INFO: "bg-blue-500/10 text-blue-400",
      UNKNOWN: "bg-zinc-500/10 text-zinc-400",
    };

    return styles[severity.toUpperCase()] ||
      "bg-zinc-500/10 text-zinc-400";
  };

  return (
    <main className="min-h-screen p-5 lg:p-8">
      <div className="mx-auto max-w-[1400px] space-y-7">
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
            Monitoring / Log Explorer
          </p>
          <h1 className="text-3xl font-bold tracking-tight">Log Explorer</h1>
          <p className="mt-2 text-sm text-zinc-500">
            Search, filter and investigate recorded application events.
          </p>
        </div>

        {error && (
          <div className="rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        <section className="grid gap-4 sm:grid-cols-3">
          <StatCard title="Total Logs" value={events.length} />
          <StatCard title="Filtered Results" value={filteredEvents.length} />
          <StatCard
            title="Critical Logs"
            value={
              events.filter(
                (event) => event.level.toUpperCase() === "CRITICAL"
              ).length
            }
          />
        </section>

        <section className="rounded-2xl border border-white/[0.07] bg-[#101722] p-5">
          <div className="mb-4 flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2">
              <Filter size={17} className="text-blue-400" />
              <h2 className="font-semibold">Search & Filters</h2>
            </div>

            <button
              onClick={fetchEvents}
              className="flex items-center gap-2 self-start rounded-lg border border-white/10 px-3 py-2 text-xs text-zinc-300 hover:bg-white/5"
            >
              <RefreshCw size={14} />
              Refresh
            </button>
          </div>

          <div className="grid gap-3 md:grid-cols-[1fr_220px]">
            <div className="relative">
              <Search
                size={17}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500"
              />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search message, service or source..."
                className="w-full rounded-lg border border-white/10 bg-[#090d14] py-3 pl-10 pr-10 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-blue-500/50"
              />
              {search && (
                <button
                  onClick={() => setSearch("")}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-white"
                  aria-label="Clear search"
                >
                  <X size={16} />
                </button>
              )}
            </div>

            <select
              value={level}
              onChange={(e) => setLevel(e.target.value)}
              className="rounded-lg border border-white/10 bg-[#090d14] px-3 py-3 text-sm text-zinc-300 outline-none focus:border-blue-500/50"
            >
              {levels.map((item) => (
                <option key={item} value={item}>
                  {item === "ALL" ? "All severities" : item}
                </option>
              ))}
            </select>
          </div>

          {(search || level !== "ALL") && (
            <button
              onClick={() => {
                setSearch("");
                setLevel("ALL");
              }}
              className="mt-3 text-xs text-blue-400 hover:text-blue-300"
            >
              Clear all filters
            </button>
          )}
        </section>

        <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101722]">
          <div className="flex items-center justify-between border-b border-white/[0.07] p-5">
            <div>
              <h2 className="font-semibold">Log Records</h2>
              <p className="mt-1 text-xs text-zinc-500">
                Showing {filteredEvents.length} of {events.length} records
              </p>
            </div>
            <FileSearch size={20} className="text-blue-400" />
          </div>

          {loading ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              Loading logs...
            </p>
          ) : filteredEvents.length === 0 ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              No matching log records found.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-white/[0.02] text-xs text-zinc-500">
                  <tr>
                    <th className="px-5 py-3 font-medium">Level</th>
                    <th className="px-5 py-3 font-medium">Service</th>
                    <th className="px-5 py-3 font-medium">Message</th>
                    <th className="px-5 py-3 font-medium">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/[0.05]">
                  {filteredEvents.map((event) => (
                    <tr key={event.id} className="hover:bg-white/[0.02]">
                      <td className="whitespace-nowrap px-5 py-4">
                        <span
                          className={`rounded-md px-2 py-1 text-[10px] font-semibold ${severityStyle(
                            event.level
                          )}`}
                        >
                          {event.level}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-5 py-4 text-zinc-300">
                        {event.service || "Unknown"}
                      </td>
                      <td className="min-w-[240px] max-w-[500px] px-5 py-4 text-zinc-400">
                        <p className="break-words">{event.message}</p>
                      </td>
                      <td className="whitespace-nowrap px-5 py-4 text-xs text-zinc-500">
                        {new Date(event.timestamp).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}

function StatCard({
  title,
  value,
}: {
  title: string;
  value: number;
}) {
  return (
    <div className="rounded-xl border border-white/[0.07] bg-[#101722] p-5">
      <p className="text-sm text-zinc-400">{title}</p>
      <p className="mt-4 text-3xl font-bold">{value}</p>
    </div>
  );
}
