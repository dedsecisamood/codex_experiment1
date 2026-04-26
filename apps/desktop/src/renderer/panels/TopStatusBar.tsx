import { AlertTriangle, BatteryCharging, CircleDot, Navigation, RadioTower, Satellite } from "lucide-react";
import type { AircraftState } from "@shared/types/aircraft";
import { fmtNumber, fmtSpeedKmh, fmtTime } from "@renderer/components/format";

type TopStatusBarProps = {
  state: AircraftState;
  backendConnected: boolean;
};

export function TopStatusBar({ state, backendConnected }: TopStatusBarProps) {
  const critical = state.alerts.some((alert) => alert.severity === "CRITICAL");
  const warning = state.alerts.some((alert) => alert.severity === "WARNING");
  const alertTone = critical ? "critical" : warning ? "warn" : "good";
  const demoMode = state.links.activeEndpoint === "browser-demo";
  const linkOnline = backendConnected && state.connected;

  return (
    <header className="top-status">
      <div className="status-brand">
        <strong>JINX GCI</strong>
        <span>BARISHAL / BANGLADESH</span>
      </div>
      <div className={`status-block ${state.armed ? "armed" : ""}`}>
        <CircleDot size={18} />
        <span>{state.armed ? "ARMED" : "SAFE"}</span>
      </div>
      <div className="status-block">
        <Navigation size={18} />
        <span>{state.mode}</span>
      </div>
      <div className={`status-block ${linkOnline ? "online" : demoMode ? "demo" : "offline"}`}>
        <RadioTower size={18} />
        <span>{linkOnline ? "LINK" : demoMode ? "DEMO" : "NO LINK"}</span>
      </div>
      <div className="status-block">
        <Satellite size={18} />
        <span>GPS1 {state.gps.primaryFix ?? "--"} / {state.gps.primarySatellites ?? "--"}</span>
      </div>
      <div className="status-block">
        <Satellite size={18} />
        <span>GPS2 {state.gps.secondaryFix ?? "--"} / {state.gps.secondarySatellites ?? "--"}</span>
      </div>
      <div className="status-block">
        <BatteryCharging size={18} />
        <span>{fmtNumber(state.power.remainingPct)}%</span>
      </div>
      <div className="status-block">
        <span>AIRSPEED</span>
        <strong>{fmtSpeedKmh(state.position.groundSpeedMps)} km/h</strong>
      </div>
      <div className="status-block">
        <span>ALT</span>
        <strong>{fmtNumber(state.position.relativeAltM)} m</strong>
      </div>
      <div className={`status-block tone-${alertTone}`}>
        <AlertTriangle size={18} />
        <span>{state.alerts.length} ALERTS</span>
      </div>
      <div className="status-clock">{fmtTime(state.timestampMs)}</div>
    </header>
  );
}
