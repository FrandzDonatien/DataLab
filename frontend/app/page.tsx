
import {
  Activity,
  CheckCircle2,
  AlertTriangle,
  Target,
  ArrowUpRight,
  CalendarDays,
} from "lucide-react";

import MainLayout from "@/components/layout/main-layout";
import KpiCard from "@/components/dashboard/kpi-card";
import AnomalyChart from "@/components/dashboard/anomaly-chart";
import AnomalyTrend from "@/components/dashboard/anomaly-trend";

export default function Home() {
  return (
    <MainLayout>
      <div className="page-heading">
        <div>
          <span className="eyebrow">REVENUE ASSURANCE PLATFORM</span>
          <h1>Overview</h1>
          <p>
            Monitor your revenue assurance activities and operational performance.
          </p>
        </div>

        <div className="page-date">
          <span className="status-dot" />
          All systems operational
        </div>
      </div>

      <section className="overview-section">
        <div className="section-heading">
          <div>
            <h2>Performance overview</h2>
            <p>Key indicators from your latest control execution.</p>
          </div>

          <button className="date-filter">
            <CalendarDays size={16} />
            Latest execution
          </button>
        </div>

        <div className="kpi-grid">
          <KpiCard
            title="Services controlled"
            value="4"
            description="Total services analyzed"
            icon={Activity}
            color="blue"
          />

          <KpiCard
            title="Conform services"
            value="1"
            description="Successfully validated"
            icon={CheckCircle2}
            color="green"
          />

          <KpiCard
            title="Detected anomalies"
            value="3"
            description="Require investigation"
            icon={AlertTriangle}
            color="red"
          />

          <KpiCard
            title="Compliance rate"
            value="25.0%"
            description="Conform services / total"
            icon={Target}
            color="purple"
          />
        </div>
      </section>

      <section className="charts-grid">
        <AnomalyChart />
        <AnomalyTrend />
      </section>

      <section className="welcome-panel overview-banner">
        <div>
          <span className="eyebrow">RA INTELLIGENCE INSIGHTS</span>
          <h2>Your revenue assurance command center.</h2>
          <p>
            Detect discrepancies, monitor control performance and
            identify potential revenue leakage through intelligent
            data analysis.
          </p>
        </div>

        <div className="banner-icon">
          <ArrowUpRight size={42} />
        </div>
      </section>
    </MainLayout>
  );
}
