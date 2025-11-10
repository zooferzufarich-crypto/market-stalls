import { useBackendStore } from "@/store/useBackendStore";

export function HealthPanel() {
  const health = useBackendStore((state) => state.health);
  const loading = useBackendStore((state) => state.loading);

  return (
    <div className="tile">
      <h2>Состояние Backend</h2>
      {loading && <p className="muted">Загрузка...</p>}
      {!loading && health && (
        <div>
          <p>
            Статус:{" "}
            <span className={health.status === "ok" ? "status-ok" : "status-fail"}>
              {health.status.toUpperCase()}
            </span>
          </p>
          <p className="muted">{health.app}</p>
          <p className="muted">Среда: {health.environment}</p>
        </div>
      )}
      {!loading && !health && <p className="status-fail">Backend недоступен</p>}
    </div>
  );
}
