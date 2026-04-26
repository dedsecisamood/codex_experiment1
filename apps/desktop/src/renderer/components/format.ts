export function fmtNumber(value: number | null | undefined, digits = 0): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "--";
  }
  return value.toFixed(digits);
}

export function fmtSpeedKmh(valueMps: number | null | undefined): string {
  if (valueMps === null || valueMps === undefined) {
    return "--";
  }
  return (valueMps * 3.6).toFixed(0);
}

export function fmtTime(timestampMs: number | null | undefined): string {
  if (!timestampMs) {
    return "--:--:--";
  }
  return new Date(timestampMs).toLocaleTimeString([], { hour12: false });
}

export function severityRank(severity: string): number {
  if (severity === "CRITICAL") return 4;
  if (severity === "WARNING") return 3;
  if (severity === "CAUTION") return 2;
  return 1;
}

