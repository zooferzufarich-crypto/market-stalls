import { useEffect } from "react";
import { useBackendStore } from "@/store/useBackendStore";
import { HealthPanel } from "@/components/HealthPanel";
import { CameraList } from "@/components/CameraList";
import { SessionBoard } from "@/components/SessionBoard";
import { PaymentPanel } from "@/components/PaymentPanel";
import { ReportPanel } from "@/components/ReportPanel";
import { ErrorBanner } from "@/components/ErrorBanner";

function App() {
  const refreshAll = useBackendStore((state) => state.refreshAll);
  const loading = useBackendStore((state) => state.loading);
  const sessions = useBackendStore((state) => state.sessions);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  return (
    <div className="layout">
      <aside className="sidebar">
        <h1>Parking Console</h1>
        <p className="muted">
          Управление парковкой, мониторинг камер, тарификация и отчётность. Прототип UI.
        </p>
        <button className="btn" onClick={() => void refreshAll()} disabled={loading}>
          Обновить данные
        </button>
        <div style={{ marginTop: "2rem" }}>
          <HealthPanel />
        </div>
      </aside>
      <main className="content">
        <ErrorBanner />
        <div className="grid-2">
          <CameraList />
          <SessionBoard />
        </div>
        <div className="grid-2">
          <PaymentPanel />
          <ReportPanel />
        </div>
        <div className="tile">
          <h2>Статистика (MVP)</h2>
          <p className="muted">Активные сессии: {sessions.length}</p>
        </div>
      </main>
    </div>
  );
}

export default App;
