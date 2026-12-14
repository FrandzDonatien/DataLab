
import {
  LayoutDashboard,
  Database,
  ShieldCheck,
  Activity,
  AlertTriangle,
  BrainCircuit,
  FileBarChart,
  Settings,
  ChevronLeft,
  Layers
} from "lucide-react";

const navigation = [
  {
    title: "WORKSPACE",
    items: [
      { label: "Overview", icon: LayoutDashboard, active: true },
      { label: "Data Sources", icon: Database },
      { label: "Data Quality", icon: ShieldCheck },
    ],
  },
  {
    title: "REVENUE ASSURANCE",
    items: [
      { label: "RA Controls", icon: Layers },
      { label: "Anomaly Management", icon: AlertTriangle },
      { label: "Monitoring", icon: Activity },
    ],
  },
  {
    title: "INTELLIGENCE",
    items: [
      { label: "RA AI Assistant", icon: BrainCircuit },
      { label: "Reports", icon: FileBarChart },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Activity size={23} />
        </div>
        <div>
          <h2>RA INTELLIGENCE</h2>
          <span>REVENUE ASSURANCE</span>
        </div>
      </div>

      <div className="workspace-selector">
        <div className="workspace-avatar">RA</div>
        <div className="workspace-info">
          <strong>Workspace</strong>
          <span>Enterprise Edition</span>
        </div>
        <ChevronLeft size={16} />
      </div>

      <nav className="sidebar-navigation">
        {navigation.map((group) => (
          <div key={group.title} className="nav-group">
            <p className="nav-group-title">{group.title}</p>

            {group.items.map((item) => {
              const Icon = item.icon;

              return (
                <div
                  key={item.label}
                  className={`nav-item ${item.active ? "active" : ""}`}
                >
                  <Icon size={18} strokeWidth={1.8} />
                  <span>{item.label}</span>
                </div>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="nav-item">
          <Settings size={18} />
          <span>Settings</span>
        </div>

        <div className="sidebar-version">
          <span className="status-dot" />
          System operational
          <small>v1.0.0</small>
        </div>
      </div>
    </aside>
  );
}
