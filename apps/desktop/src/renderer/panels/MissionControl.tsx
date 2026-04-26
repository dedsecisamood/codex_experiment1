import { Download, Pause, Play, Plus, Send, Trash2, Upload } from "lucide-react";
import type { AircraftState } from "@shared/types/aircraft";
import type { MissionWaypoint } from "@shared/types/mission";

type MissionControlProps = {
  state: AircraftState;
  waypoints: MissionWaypoint[];
  sendCommand: (command: string, payload?: Record<string, unknown>) => boolean;
  onAddNearAircraft: () => void;
  onDeleteLast: () => void;
  onClear: () => void;
};

export function MissionControl({
  state,
  waypoints,
  sendCommand,
  onAddNearAircraft,
  onDeleteLast,
  onClear
}: MissionControlProps) {
  return (
    <section className="panel mission-control">
      <div className="panel-header">
        <span>Mission Control</span>
        <strong>{waypoints.length} ITEMS</strong>
      </div>
      <div className="mission-actions">
        <button className="tool-btn" onClick={onAddNearAircraft} title="Add waypoint near aircraft">
          <Plus size={18} />
          <span>Add</span>
        </button>
        <button className="tool-btn" onClick={() => sendCommand("uploadMission", { mission: normalizeMission(waypoints) })} title="Upload mission">
          <Upload size={18} />
          <span>Upload</span>
        </button>
        <button className="tool-btn" onClick={() => sendCommand("downloadMission")} title="Download mission">
          <Download size={18} />
          <span>Download</span>
        </button>
        <button className="tool-btn" onClick={() => sendCommand("startMission")} title="Start mission">
          <Play size={18} />
          <span>Start</span>
        </button>
        <button className="tool-btn" onClick={() => sendCommand("pauseMission")} title="Pause mission">
          <Pause size={18} />
          <span>Pause</span>
        </button>
        <button className="tool-btn" onClick={onDeleteLast} title="Delete last waypoint">
          <Trash2 size={18} />
          <span>Last</span>
        </button>
        <button className="tool-btn danger" onClick={onClear} title="Clear local mission">
          <Trash2 size={18} />
          <span>Clear</span>
        </button>
      </div>
      <div className="mode-row">
        {["MANUAL", "FBWA", "AUTO", "LOITER", "RTL"].map((mode) => (
          <button
            key={mode}
            className={`mode-chip ${state.mode === mode ? "active" : ""}`}
            onClick={() => sendCommand("setFlightMode", { mode })}
          >
            <Send size={14} />
            {mode}
          </button>
        ))}
      </div>
      <div className="waypoint-table">
        {waypoints.map((wp, index) => (
          <div className="waypoint-row" key={wp.id}>
            <span>{index + 1}</span>
            <strong>{wp.command}</strong>
            <em>{wp.altM ?? "--"} m</em>
          </div>
        ))}
      </div>
    </section>
  );
}

function normalizeMission(waypoints: MissionWaypoint[]) {
  return waypoints.map((waypoint, index) => ({
    ...waypoint,
    seq: index
  }));
}

