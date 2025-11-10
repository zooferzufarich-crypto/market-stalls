import axios from "axios";
import type {
  Camera,
  HealthPayload,
  Payment,
  ReportJob,
  Session,
  SessionCharge,
  UUID,
} from "@/types/api";

const API_BASE_URL = import.meta.env.VITE_BACKEND_URL ?? "http://127.0.0.1:8000/api/v1";

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 8000,
});

export async function fetchHealth(): Promise<HealthPayload> {
  const { data } = await client.get<HealthPayload>("/health");
  return data;
}

export async function fetchCameras(): Promise<Camera[]> {
  const { data } = await client.get<Camera[]>("/cameras");
  return data;
}

export async function fetchSessions(status?: string): Promise<Session[]> {
  const { data } = await client.get<Session[]>("/sessions", {
    params: { status_filter: status },
  });
  return data;
}

export async function closeSession(
  sessionId: UUID,
): Promise<SessionCharge> {
  const { data } = await client.post<SessionCharge>(`/sessions/${sessionId}/close`, {});
  return data;
}

export async function fetchPayments(sessionId?: UUID): Promise<Payment[]> {
  const { data } = await client.get<Payment[]>("/payments", {
    params: { session_id: sessionId },
  });
  return data;
}

export async function fetchReportJobs(): Promise<ReportJob[]> {
  const { data } = await client.get<ReportJob[]>("/reports/jobs");
  return data;
}

export async function triggerReport(jobId: UUID): Promise<string> {
  const { data } = await client.post<{ status: string; task_id: string }>(
    `/reports/jobs/${jobId}/trigger`,
  );
  return data.task_id;
}
