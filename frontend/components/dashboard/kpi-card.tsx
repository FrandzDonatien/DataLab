
import type { LucideIcon } from "lucide-react";

interface KpiCardProps {
  title: string;
  value: string;
  description: string;
  icon: LucideIcon;
  color: "blue" | "green" | "red" | "purple";
}

const colors = {
  blue: "kpi-blue",
  green: "kpi-green",
  red: "kpi-red",
  purple: "kpi-purple",
};

export default function KpiCard({
  title,
  value,
  description,
  icon: Icon,
  color,
}: KpiCardProps) {
  return (
    <div className="kpi-card">
      <div className="kpi-card-top">
        <span>{title}</span>
        <div className={`kpi-icon ${colors[color]}`}>
          <Icon size={19} />
        </div>
      </div>

      <div className="kpi-value">{value}</div>
      <p className="kpi-description">{description}</p>
    </div>
  );
}
