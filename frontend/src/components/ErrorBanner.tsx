import { useBackendStore } from "@/store/useBackendStore";

export function ErrorBanner() {
  const error = useBackendStore((state) => state.error);

  if (!error) {
    return null;
  }

  return (
    <div className="tile" style={{ borderColor: "rgba(248, 113, 113, 0.6)" }}>
      <h2>Ошибка</h2>
      <p className="status-fail">{error}</p>
    </div>
  );
}
