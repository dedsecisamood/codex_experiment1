import { useMemo, useState } from "react";
import type { MissionWaypoint } from "@shared/types/mission";
import { FlightHud } from "./panels/FlightHud";
import { LogFeed } from "./panels/LogFeed";
import { MissionControl } from "./panels/MissionControl";
import { MissionMap } from "./panels/MissionMap";
import { PayloadPanel } from "./panels/PayloadPanel";
import { SafetyConsole } from "./panels/SafetyConsole";
import { TelemetryStrip } from "./panels/TelemetryStrip";
import { TopStatusBar } from "./panels/TopStatusBar";
import { useTelemetrySocket } from "./store/useTelemetrySocket";

const BARISHAL: [number, number] = [22.701, 90.3535];

export function App() {
  const { state, backendConnected, events, sendCommand } = useTelemetrySocket();
  const [waypoints, setWaypoints] = useState<MissionWaypoint[]>(() => seedMission());

  const emergencyLocked = useMemo(
    () => state.alerts.some((alert) => alert.severity === "CRITICAL"),
    [state.alerts]
  );

  const addWaypoint = (lat: number, lon: number) => {
    setWaypoints((current) => [
      ...current,
      {
        id: crypto.randomUUID(),
        seq: current.length,
        command: "WAYPOINT",
        lat,
        lon,
        altM: 120
      }
    ]);
  };

  const addNearAircraft = () => {
    const lat = state.position.lat ?? BARISHAL[0];
    const lon = state.position.lon ?? BARISHAL[1];
    addWaypoint(lat + 0.001, lon + 0.001);
  };

  const moveWaypoint = (id: string, lat: number, lon: number) => {
    setWaypoints((current) => current.map((wp) => (wp.id === id ? { ...wp, lat, lon } : wp)));
  };

  return (
    <main className="app-shell">
      <TopStatusBar state={state} backendConnected={backendConnected} />
      <div className="dashboard-grid">
        <FlightHud state={state} />
        <MissionMap
          state={state}
          waypoints={waypoints}
          locked={emergencyLocked}
          onAddWaypoint={addWaypoint}
          onMoveWaypoint={moveWaypoint}
        />
        <SafetyConsole state={state} sendCommand={sendCommand} />
        <TelemetryStrip state={state} />
        <MissionControl
          state={state}
          waypoints={waypoints}
          sendCommand={sendCommand}
          onAddNearAircraft={addNearAircraft}
          onDeleteLast={() => setWaypoints((current) => current.slice(0, -1))}
          onClear={() => setWaypoints([])}
        />
        <PayloadPanel state={state} sendCommand={sendCommand} />
        <LogFeed events={events} sendCommand={sendCommand} />
      </div>
    </main>
  );
}

function seedMission(): MissionWaypoint[] {
  return [
    {
      id: "takeoff",
      seq: 0,
      command: "TAKEOFF",
      lat: BARISHAL[0],
      lon: BARISHAL[1],
      altM: 80
    },
    {
      id: "survey-1",
      seq: 1,
      command: "WAYPOINT",
      lat: 22.704,
      lon: 90.357,
      altM: 140
    },
    {
      id: "survey-2",
      seq: 2,
      command: "WAYPOINT",
      lat: 22.698,
      lon: 90.358,
      altM: 150
    },
    {
      id: "rtl",
      seq: 3,
      command: "RTL"
    }
  ];
}
