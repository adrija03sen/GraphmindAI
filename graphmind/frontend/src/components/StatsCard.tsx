import type { LucideIcon } from "lucide-react";

interface StatsCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  accent?: string;
}

export default function StatsCard({ label, value, icon: Icon, accent = "text-indigo-400" }: StatsCardProps) {
  return (
    <div className="bg-surface-raised border border-surface-border rounded-xl p-4 flex items-center gap-4">
      <div className={`p-2 rounded-lg bg-surface-border ${accent}`}>
        <Icon size={18} />
      </div>
      <div>
        <p className="text-xs text-slate-500">{label}</p>
        <p className="text-xl font-semibold text-slate-100">{value}</p>
      </div>
    </div>
  );
}
