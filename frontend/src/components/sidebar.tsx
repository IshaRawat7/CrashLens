
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  AlertTriangle,
  LayoutDashboard,
  ScrollText,
  Server,
  Shield,
} from "lucide-react";

const navigation = [
  {
    name: "Overview",
    href: "/",
    icon: LayoutDashboard,
  },
  {
    name: "Live Monitoring",
    href: "/monitoring",
    icon: Activity,
  },
  {
    name: "Incidents",
    href: "/incidents",
    icon: AlertTriangle,
  },
  {
    name: "Log Explorer",
    href: "/logs",
    icon: ScrollText,
  },
  {
    name: "System Health",
    href: "/health",
    icon: Server,
  },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sticky top-0 flex h-screen w-[72px] shrink-0 flex-col border-r border-white/[0.07] bg-[#0c121c] px-2 py-5 sm:w-64 sm:px-4">
      <div className="mb-10 flex items-center gap-3 px-2">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-500/15 text-blue-400">
          <Shield size={22} />
        </div>
        <div className="hidden sm:block">
          <h1 className="font-bold tracking-tight">
            CrashLens <span className="text-blue-400">AI</span>
          </h1>
          <p className="text-[10px] tracking-widest text-zinc-500">
            MONITORING PLATFORM
          </p>
        </div>
      </div>

      <p className="mb-3 hidden px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-zinc-600 sm:block">
        Workspace
      </p>

      <nav className="flex-1 space-y-1">
        {navigation.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              title={item.name}
              className={`flex items-center justify-center gap-3 rounded-lg px-3 py-3 text-sm transition sm:justify-start ${
                active
                  ? "bg-blue-500/10 font-medium text-blue-400"
                  : "text-zinc-500 hover:bg-white/[0.04] hover:text-zinc-200"
              }`}
            >
              <Icon size={19} />
              <span className="hidden sm:block">{item.name}</span>
              {active && (
                <span className="ml-auto hidden h-1.5 w-1.5 rounded-full bg-blue-400 sm:block" />
              )}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-white/[0.07] pt-4">
        <div className="flex items-center justify-center gap-3 rounded-lg bg-white/[0.03] p-3 sm:justify-start">
          <div className="h-2 w-2 shrink-0 rounded-full bg-emerald-400" />
          <div className="hidden sm:block">
            <p className="text-xs font-medium text-zinc-300">
              Monitoring Engine
            </p>
            <p className="text-[10px] text-emerald-400">
              Local environment
            </p>
          </div>
        </div>
      </div>
    </aside>
  );
}
