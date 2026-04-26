type GaugeBarProps = {
  label: string;
  value?: number | null;
};

export function GaugeBar({ label, value }: GaugeBarProps) {
  const pct = Math.max(0, Math.min(100, value ?? 0));
  const tone = pct < 35 ? "critical" : pct < 60 ? "warn" : "good";

  return (
    <div className="gauge-row">
      <div className="gauge-label">
        <span>{label}</span>
        <strong>{value === null || value === undefined ? "--" : `${pct.toFixed(0)}%`}</strong>
      </div>
      <div className="gauge-track" aria-hidden="true">
        <span className={`gauge-fill tone-${tone}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

