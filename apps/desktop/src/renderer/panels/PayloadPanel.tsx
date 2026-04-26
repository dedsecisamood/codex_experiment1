import { Lock, PackageCheck, PackageOpen } from "lucide-react";
import type { AircraftState } from "@shared/types/aircraft";

type PayloadPanelProps = {
  state: AircraftState;
  sendCommand: (command: string, payload?: Record<string, unknown>) => boolean;
};

export function PayloadPanel({ state, sendCommand }: PayloadPanelProps) {
  const gpsOk = (state.gps.primaryFix ?? 0) >= 3;
  const altitudeOk = (state.position.relativeAltM ?? 0) >= 40;
  const ready = state.armed && gpsOk && altitudeOk;

  const triggerPayload = () => {
    const token = window.prompt("Confirmation token");
    sendCommand("triggerPayload", {
      confirmToken: token,
      missionContext: {
        lat: state.position.lat,
        lon: state.position.lon,
        altM: state.position.relativeAltM
      }
    });
  };

  return (
    <section className="panel payload-panel">
      <div className="panel-header">
        <span>Payload</span>
        <strong>{ready ? "READY" : "LOCKED"}</strong>
      </div>
      <div className={`payload-status ${ready ? "ready" : ""}`}>
        {ready ? <PackageCheck size={30} /> : <Lock size={30} />}
        <div>
          <strong>{ready ? "Research payload gate clear" : "Payload gate locked"}</strong>
          <span>ARM {state.armed ? "OK" : "NO"} / GPS {gpsOk ? "OK" : "NO"} / ALT {altitudeOk ? "OK" : "NO"}</span>
        </div>
      </div>
      <button className="payload-trigger" disabled={!ready} onClick={triggerPayload}>
        <PackageOpen size={18} />
        <span>Trigger Event</span>
      </button>
    </section>
  );
}

