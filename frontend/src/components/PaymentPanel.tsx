import { useBackendStore } from "@/store/useBackendStore";

export function PaymentPanel() {
  const payments = useBackendStore((state) => state.payments);

  return (
    <div className="tile">
      <h2>Последние оплаты</h2>
      <div className="list">
        {payments.map((payment) => (
          <div className="list-item" key={payment.id}>
            <div>
              <strong>{payment.amount.toFixed(2)} {payment.currency}</strong>
              <div className="muted">
                {payment.method.toUpperCase()} · {new Date(payment.processed_at).toLocaleString()}
              </div>
              {payment.receipt_number && <div className="muted">Чек: {payment.receipt_number}</div>}
            </div>
            <span className={payment.status === "pending" ? "muted" : "status-ok"}>
              {payment.status.toUpperCase()}
            </span>
          </div>
        ))}
        {payments.length === 0 && <p className="muted">Пока нет оплат</p>}
      </div>
    </div>
  );
}
