
import { Suspense } from "react";
import { getControlRuns } from "@/lib/api";

async function RunsData() {
  const runs = await getControlRuns();

  return (
    <div>
      <p>Nombre dexécutions : {runs.length}</p>

      {runs.map((run) => (
        <div key={run.id} style={{ marginBottom: 20 }}>
          <h3>Run #{run.id}</h3>
          <p>Date : {run.execution_date}</p>
          <p>Statut : {run.status}</p>
          <p>Services : {run.total_records}</p>
          <p>Anomalies : {run.anomaly_records}</p>
        </div>
      ))}
    </div>
  );
}

export default function ApiTestPage() {
  return (
    <main style={{ padding: 40 }}>
      <h1>RA Intelligence - API Test</h1>

      <Suspense fallback={<p>Chargement des exécutions...</p>}>
        <RunsData />
      </Suspense>
    </main>
  );
}
