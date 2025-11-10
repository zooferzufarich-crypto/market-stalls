import { useBackendStore } from "@/store/useBackendStore";

export function CameraList() {
  const cameras = useBackendStore((state) => state.cameras);

  return (
    <div className="tile">
      <h2>Камеры</h2>
      <div className="list">
        {cameras.map((camera) => (
          <div className="list-item" key={camera.id}>
            <div>
              <strong>{camera.name}</strong>
              <div className="muted">{camera.location ?? "Без локации"}</div>
            </div>
            <span className={camera.is_active ? "status-ok" : "status-fail"}>
              {camera.is_active ? "ONLINE" : "OFFLINE"}
            </span>
          </div>
        ))}
        {cameras.length === 0 && <p className="muted">Нет зарегистрированных камер</p>}
      </div>
    </div>
  );
}
