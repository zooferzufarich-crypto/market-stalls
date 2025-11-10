import { create } from "zustand";
import { devtools } from "zustand/middleware";
import type {
  Camera,
  HealthPayload,
  Payment,
  ReportJob,
  Session,
  SessionCharge,
  UUID,
} from "@/types/api";
import {
  closeSession,
  fetchCameras,
  fetchHealth,
  fetchPayments,
  fetchReportJobs,
  fetchSessions,
  triggerReport,
} from "@/api/client";

interface BackendState {
  health: HealthPayload | null;
  cameras: Camera[];
  sessions: Session[];
  payments: Payment[];
  reportJobs: ReportJob[];
  loading: boolean;
  error: string | null;

  refreshAll: () => Promise<void>;
  refreshSessions: () => Promise<void>;
  payAndCloseSession: (sessionId: UUID) => Promise<SessionCharge | null>;
  runReportJob: (jobId: UUID) => Promise<string | null>;
}

export const useBackendStore = create<BackendState>()(
  devtools((set, get) => ({
    health: null,
    cameras: [],
    sessions: [],
    payments: [],
    reportJobs: [],
    loading: false,
    error: null,

    refreshAll: async () => {
      set({ loading: true, error: null });
      try {
        const [health, cameras, sessions, payments, reportJobs] = await Promise.all([
          fetchHealth(),
          fetchCameras(),
          fetchSessions("open"),
          fetchPayments(),
          fetchReportJobs(),
        ]);
        set({
          health,
          cameras,
          sessions,
          payments,
          reportJobs,
          loading: false,
        });
      } catch (error) {
        set({
          error: error instanceof Error ? error.message : "Ошибка загрузки",
          loading: false,
        });
      }
    },

    refreshSessions: async () => {
      try {
        const sessions = await fetchSessions("open");
        set({ sessions });
      } catch (error) {
        set({
          error: error instanceof Error ? error.message : "Не удалось обновить сессии",
        });
      }
    },

    payAndCloseSession: async (sessionId) => {
      try {
        const charge = await closeSession(sessionId);
        await get().refreshSessions();
        const payments = await fetchPayments();
        set({ payments });
        return charge;
      } catch (error) {
        set({
          error: error instanceof Error ? error.message : "Не удалось закрыть сессию",
        });
        return null;
      }
    },

    runReportJob: async (jobId) => {
      try {
        const taskId = await triggerReport(jobId);
        const reportJobs = await fetchReportJobs();
        set({ reportJobs });
        return taskId;
      } catch (error) {
        set({
          error: error instanceof Error ? error.message : "Не удалось запустить отчёт",
        });
        return null;
      }
    },
  })),
);
