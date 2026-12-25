
"use client";

import { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Layers,
  RefreshCw,
  ShieldAlert,
} from "lucide-react";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Incident = {
  message: string;
  service: string;
  count: number;
  severity: string;
  first_seen: string;
  last_seen: string;
  fingerprint: string;
};

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchIncidents = useCallback(async () => {
    try {
      const response = await fetch(
        `${API_URL}/api/incidents?limit=500`,
        { cache: "no-store" }
      );

      if (!response.ok) {
        throw new Error("Failed to retrieve incidents.");
      }

      const data = await response.json();
      setIncidents(data.incidents || []);
      setError("");
    } catch {
      setError("Unable to connect to CrashLens API.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const initialLoad = window.setTimeout(() => {
      void fetchIncidents();
    }, 0);

    const timer = window.setInterval(() => {
      void fetchIncidents();
    }, 5000);

    return () => {
      window.clearTimeout(initialLoad);
      window.clearInterval(timer);
    };
  }, [fetchIncidents]);

  const high = incidents.filter(
    (incident) => incident.severity.toUpperCase() === "HIGH"
  ).length;

  const medium = incidents.filter(
    (incident) => incident.severity.toUpperCase() === "MEDIUM"
  ).length;

  const severityStyle = (severity: string) => {
    switch (severity.toUpperCase()) {
      case "HIGH":
        return "bg-red-500/10 text-red-400 border-red-500/20";
      case "MEDIUM":
        return "bg-yellow-500/10 text-yellow-400 border-yellow-500/20";
      default:
        return "bg-blue-500/10 text-blue-400 border-blue-500/20";
    }
  };

  return (
    <main className="min-h-screen p-5 lg:p-8">
      <div className="mx-auto max-w-[1400px] space-y-7">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-blue-400">
              Monitoring / Incidents
            </p>
            <h1 className="text-3xl font-bold tracking-tight">
              Incidents
            </h1>
            <p className="mt-2 text-sm text-zinc-500">
              Grouped application errors and critical events.
            </p>
          </div>

          <button
            onClick={() => void fetchIncidents()}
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

        <section className="grid gap-4 sm:grid-cols-3">
          <StatCard
            title="Grouped Incidents"
            value={incidents.length}
            icon={<Layers size={20} />}
          />
          <StatCard
            title="High Severity"
            value={high}
            icon={<ShieldAlert size={20} />}
          />
          <StatCard
            title="Medium Severity"
            value={medium}
            icon={<AlertTriangle size={20} />}
          />
        </section>

        <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101722]">
          <div className="border-b border-white/[0.07] p-5">
            <h2 className="font-semibold">Incident History</h2>
            <p className="mt-1 text-xs text-zinc-500">
              Similar errors grouped by service and message fingerprint.
            </p>
          </div>

          {loading ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              Loading incidents...
            </p>
          ) : incidents.length === 0 ? (
            <p className="p-8 text-center text-sm text-zinc-500">
              No incidents recorded yet.
            </p>
          ) : (
            <div className="divide-y divide-white/[0.05]">
              {incidents.map((incident) => (
                <article
                  key={`${incident.service}-${incident.fingerprint}`}
                  className="flex flex-col gap-4 p-5 transition hover:bg-white/[0.02] sm:flex-row sm:items-start"
                >
                  <div className="rounded-xl bg-red-500/10 p-3 text-red-400">
                    <AlertTriangle size={20} />
                  </div>

                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="font-semibold text-zinc-200">
                        {incident.message}
                      </h3>
                      <span
                        className={`rounded-md border px-2 py-1 text-[10px] font-semibold ${severityStyle(
                          incident.severity
                        )}`}
                      >
                        {incident.severity}
                      </span>
                    </div>

                    <p className="mt-2 text-sm text-zinc-400">
                      Service: {incident.service}
                    </p>

                    <div className="mt-3 flex flex-wrap gap-4 text-xs text-zinc-500">
                      <span>
                        Occurrences:{" "}
                        <strong className="text-zinc-300">
                          {incident.count}
                        </strong>
                      </span>
                      <span>
                        First seen: {incident.first_seen}
                      </span>
                      <span>
                        Last seen: {incident.last_seen}
                      </span>
                    </div>
                  </div>
                </article>
              ))}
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
