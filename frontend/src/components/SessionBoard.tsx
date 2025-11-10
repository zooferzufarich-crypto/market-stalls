import { useState } from "react";
import { useBackendStore } from "@/store/useBackendStore";
import type { Session } from "@/types/api";

export function SessionBoard() {
  const sessions = useBackendStore((state) => state.sessions);
  const payAndCloseSession = useBackendStore((state) => state.payAndCloseSession);
  const loading = useBackendStore((state) => state.loading);
  const [processing, setProcessing] = useState<string | null>(null);

  const handleClose = async (session: Session) => {
    setProcessing(session.id);
    const charge = await payAndCloseSession(session.id);
    setProcessing(null);
    if (charge) {
      alert(
        `Сессия ${session.plate_number} закрыта. Сумма к оплате: ${charge.amount} ${charge.currency}`,
      );
    }
  };

  return (
    <div className="tile">
      <h2>Активные сессии</h2>
      <div className="list">
        {sessions.map((session) => (
          <div className="list-item" key={session.id}>
            <div>
              <strong>{session.plate_number}</strong>
              <div className="muted">
                {session.vehicle_type.toUpperCase()} · {new Date(session.check_in_ts).toLocaleString()}
              </div>
              <div className="muted">Уверенность: {(session.confidence * 100).toFixed(1)}%</div>
            </div>
            <button
              className="btn"
              onClick={() => handleClose(session)}
              disabled={processing === session.id || loading}
            >
              {processing === session.id ? "Обработка..." : "Закрыть"}
            </button>
          </div>
        ))}
        {sessions.length === 0 && <p className="muted">Нет активных сессий</p>}
      </div>
    </div>
  );
}
