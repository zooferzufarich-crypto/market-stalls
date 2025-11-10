export type UUID = string;

export interface Camera {
  id: UUID;
  name: string;
  stream_url: string;
  is_active: boolean;
  last_heartbeat: string | null;
  location: string | null;
}

export type VehicleType = "passenger" | "truck" | "bus" | "motorcycle" | "special";

export interface Session {
  id: UUID;
  plate_number: string;
  country_code: string;
  vehicle_type: VehicleType;
  check_in_ts: string;
  check_out_ts: string | null;
  status: string;
  confidence: number;
  camera_id: UUID | null;
  tariff_id: UUID | null;
}

export interface SessionCharge {
  session: Session;
  amount: number;
  currency: string;
  tariff_id: UUID | null;
}

export type PaymentMethod = "cash" | "card" | "qr" | "integration";

export interface Payment {
  id: UUID;
  session_id: UUID;
  amount: number;
  currency: string;
  method: PaymentMethod;
  processed_at: string;
  receipt_number: string | null;
  fiscal_payload: string | null;
  status: string;
}

export type ReportChannel = "server" | "email" | "telegram";

export interface ReportJob {
  id: UUID;
  name: string;
  channel: ReportChannel;
  cron_expr: string;
  destination: string;
  enabled: boolean;
  last_run_at: string | null;
}

export interface HealthPayload {
  status: string;
  app: string;
  environment: string;
}
