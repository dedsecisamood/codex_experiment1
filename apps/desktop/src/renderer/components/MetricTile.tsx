type MetricTileProps = {
  label: string;
  value: string;
  unit?: string;
  tone?: "normal" | "good" | "warn" | "critical";
};

export function MetricTile({ label, value, unit, tone = "normal" }: MetricTileProps) {
  return (
    <div className={`metric-tile tone-${tone}`}>
      <span className="metric-label">{label}</span>
      <strong>{value}</strong>
      {unit ? <span className="metric-unit">{unit}</span> : null}
    </div>
  );
}

