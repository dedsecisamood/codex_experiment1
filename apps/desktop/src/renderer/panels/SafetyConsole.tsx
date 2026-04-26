import { Hand, Home, Octagon, ShieldAlert } from "lucide-react";
import type { AircraftState } from "@shared/types/aircraft";
import { severityRank } from "@renderer/components/format";

type SafetyConsoleProps = {
  state: AircraftState;
  sendCommand: (command: string, payload?: Record<string, unknown>) => boolean;
};

export function SafetyConsole({ state, sendCommand }: SafetyConsoleProps) {
  const alerts = [...state.alerts].sort((a, b) => severityRank(b.severity) - severityRank(a.severity));

  const guardedDisarm = () => {
    if (window.confirm("Type DISARM in the next confirmation only after the vehicle is safe.")) {
      const token = window.prompt("Confirmation token");
      sendCommand("disarmVehicle", { confirmToken: token });
    }
  };

  return (
    <section className="panel safety-panel">
      <div className="panel-header">
        <span>Safety Console</span>
        <strong>{alerts.length ? alerts[0].severity : "CLEAR"}</strong>
      </div>
      <div className="emergency-actions">
        <button className="action-btn rth" onClick={() => sendCommand("returnToHome")}>
          <Home size={18} />
          <span>RTH</span>
        </button>
        <button className="action-btn hold" onClick={() => sendCommand("holdPosition")}>
          <Hand size={18} />
          <span>HOLD</span>
        </button>
        <button className="action-btn kill" onClick={guardedDisarm}>
          <Octagon size={18} />
          <span>DISARM</span>
        </button>
      </div>
      <div className="alert-list">
        {alerts.length === 0 ? (
          <div className="empty-alert">
            <ShieldAlert size={18} />
            <span>No active safety alerts</span>
          </div>
        ) : (
          alerts.map((alert) => (
            <article key={alert.id} className={`alert-card severity-${alert.severity.toLowerCase()}`}>
              <strong>{alert.title}</strong>
              <p>{alert.message}</p>
            </article>
          ))
        )}
      </div>
    </section>
  );
}

