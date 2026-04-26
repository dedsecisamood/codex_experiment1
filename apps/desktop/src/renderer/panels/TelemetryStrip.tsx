import type { AircraftState } from "@shared/types/aircraft";
import { GaugeBar } from "@renderer/components/GaugeBar";
import { fmtNumber } from "@renderer/components/format";

type TelemetryStripProps = {
  state: AircraftState;
};

export function TelemetryStrip({ state }: TelemetryStripProps) {
  return (
    <section className="panel telemetry-strip">
      <div className="panel-header">
        <span>Telemetry</span>
        <strong>{state.links.activeEndpoint ?? "sim"}</strong>
      </div>
      <GaugeBar label="RC" value={state.links.rcRssi} />
      <GaugeBar label="Telemetry" value={state.links.telemetryRssi} />
      <GaugeBar label="FPV" value={state.links.fpvRssi} />
      <div className="link-stats">
        <span>Packet loss</span>
        <strong>{fmtNumber(state.links.packetLossPct, 1)}%</strong>
      </div>
      <div className="link-stats">
        <span>Latency</span>
        <strong>{fmtNumber(state.links.latencyMs, 0)} ms</strong>
      </div>
    </section>
  );
}

