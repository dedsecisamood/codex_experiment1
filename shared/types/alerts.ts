export type AlertSeverity = "INFO" | "CAUTION" | "WARNING" | "CRITICAL";

export type SafetyAlert = {
  id: string;
  severity: AlertSeverity;
  title: string;
  message: string;
  timestampMs: number;
  active: boolean;
};

