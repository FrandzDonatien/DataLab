
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export interface ControlRun {
  id: number;
  control_code: string;
  execution_date: string;
  status: string;
  total_records: number;
  conform_records: number;
  anomaly_records: number;
  started_at: string;
  finished_at: string | null;
}

export interface RunSummary {
  total_records: number;
  conform_records: number;
  anomaly_records: number;
  critical_records: number;
  high_records: number;
  medium_records: number;
  low_records: number;
}

async function apiRequest<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    cache: "force-cache",
  });

  if (!response.ok) {
    throw new Error(
      `API Error ${response.status}: ${response.statusText}`
    );
  }

  return response.json() as Promise<T>;
}

export async function getControlRuns(
  executionDate?: string
): Promise<ControlRun[]> {
  const params = executionDate
    ? `?execution_date=${encodeURIComponent(executionDate)}`
    : "";

  return apiRequest<ControlRun[]>(`/controls/runs${params}`);
}



export async function getRunAnomalies<T>(
  runId: number,
  severity?: string
): Promise<T> {
  const params = severity
    ? `?severity=${encodeURIComponent(severity)}`
    : "";

  return apiRequest<T>(
    `/controls/runs/${runId}/anomalies${params}`
  );
}

export async function getRunSummary(
  runId: number
): Promise<RunSummary> {
  return apiRequest<RunSummary>(
    `/controls/runs/${runId}/summary`
  );
}
