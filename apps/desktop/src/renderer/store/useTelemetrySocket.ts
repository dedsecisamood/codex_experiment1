import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { AircraftState, CommandAck } from "@shared/types/aircraft";
import { EMPTY_AIRCRAFT_STATE } from "@shared/types/aircraft";

export type TimelineEvent = {
  id: string;
  timestampMs: number;
  level: "INFO" | "CAUTION" | "WARNING" | "CRITICAL";
  message: string;
};

type BackendMessage =
  | { type: "telemetry"; state: AircraftState }
  | CommandAck
  | { type: "backend"; status: string }
  | { type: "statustext"; timestampMs: number; severity?: number; message: string }
  | { type: "event"; timestampMs: number; level: TimelineEvent["level"]; message: string };

const MAX_EVENTS = 80;
const BARISHAL = { lat: 22.701, lon: 90.3535 };

export function useTelemetrySocket() {
  const [state, setState] = useState<AircraftState>(EMPTY_AIRCRAFT_STATE);
  const [backendConnected, setBackendConnected] = useState(false);
  const [demoMode, setDemoMode] = useState(false);
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const socketRef = useRef<WebSocket | null>(null);
  const demoNoticeShown = useRef(false);

  const pushEvent = useCallback((event: Omit<TimelineEvent, "id">) => {
    setEvents((current) => [
      {
        ...event,
        id: `${event.timestampMs}-${Math.random().toString(16).slice(2)}`
      },
      ...current
    ].slice(0, MAX_EVENTS));
  }, []);

  useEffect(() => {
    let disposed = false;
    let retry: number | undefined;
    const port = import.meta.env.VITE_GCI_TELEMETRY_PORT ?? "8765";

    const connect = () => {
      const ws = new WebSocket(`ws://127.0.0.1:${port}/telemetry`);
      socketRef.current = ws;

      ws.onopen = () => {
        setBackendConnected(true);
        setDemoMode(false);
        pushEvent({ timestampMs: Date.now(), level: "INFO", message: "Backend WebSocket connected." });
      };

      ws.onmessage = (event) => {
        const message = JSON.parse(event.data) as BackendMessage;
        if (message.type === "telemetry") {
          setState(message.state);
          return;
        }
        if (message.type === "commandAck") {
          pushEvent({
            timestampMs: message.timestampMs ?? Date.now(),
            level: message.accepted ? "INFO" : "WARNING",
            message: `${message.command}: ${message.message}`
          });
          return;
        }
        if (message.type === "statustext" || message.type === "event") {
          pushEvent({
            timestampMs: message.timestampMs,
            level: message.type === "event" ? message.level : "INFO",
            message: message.message
          });
          return;
        }
        if (message.type === "backend") {
          pushEvent({ timestampMs: Date.now(), level: "INFO", message: `Backend status: ${message.status}.` });
        }
      };

      ws.onclose = () => {
        setBackendConnected(false);
        setState((current) => ({ ...current, connected: false }));
        if (!disposed) {
          setDemoMode(true);
          pushEvent({ timestampMs: Date.now(), level: "WARNING", message: "Backend offline. Showing browser demo telemetry." });
          retry = window.setTimeout(connect, 1500);
        }
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    connect();

    return () => {
      disposed = true;
      if (retry) {
        window.clearTimeout(retry);
      }
      socketRef.current?.close();
    };
  }, [pushEvent]);

  useEffect(() => {
    if (!demoMode || backendConnected) {
      return undefined;
    }

    if (!demoNoticeShown.current) {
      demoNoticeShown.current = true;
      pushEvent({
        timestampMs: Date.now(),
        level: "CAUTION",
        message: "Demo mode is visual-only. Start the Python backend for real MAVLink commands."
      });
    }

    const startedAt = Date.now();
    const timer = window.setInterval(() => {
      setState(createDemoAircraftState((Date.now() - startedAt) / 1000));
    }, 100);

    return () => window.clearInterval(timer);
  }, [backendConnected, demoMode, pushEvent]);

  const sendCommand = useCallback((command: string, payload: Record<string, unknown> = {}) => {
    const socket = socketRef.current;
    if (!socket || socket.readyState !== WebSocket.OPEN) {
      pushEvent({ timestampMs: Date.now(), level: "WARNING", message: `${command} not sent. Backend is offline or demo mode is active.` });
      return false;
    }
    socket.send(JSON.stringify({ type: "command", command, payload }));
    return true;
  }, [pushEvent]);

  return useMemo(
    () => ({
      state,
      backendConnected,
      demoMode,
      events,
      sendCommand
    }),
    [backendConnected, demoMode, events, sendCommand, state]
  );
}

function createDemoAircraftState(seconds: number): AircraftState {
  const orbit = seconds / 38;
  const radius = 0.012;
  const lat = BARISHAL.lat + Math.sin(orbit) * radius;
  const lon = BARISHAL.lon + Math.cos(orbit) * radius;
  const heading = (Math.atan2(Math.cos(orbit), -Math.sin(orbit)) * 180 / Math.PI + 360) % 360;
  const battery = Math.max(78, 96 - seconds * 0.01);
  const now = Date.now();

  return {
    connected: true,
    armed: true,
    mode: "DEMO AUTO",
    timestampMs: now,
    attitude: {
      rollDeg: Math.sin(seconds / 3.2) * 22,
      pitchDeg: Math.sin(seconds / 5.4) * 7,
      yawDeg: heading
    },
    position: {
      lat,
      lon,
      relativeAltM: 185 + Math.sin(seconds / 8) * 18,
      headingDeg: heading,
      groundSpeedMps: 62 + Math.sin(seconds / 4.7) * 8
    },
    power: {
      voltageV: 22.2 * (battery / 100),
      currentA: 42 + Math.sin(seconds / 2.9) * 6,
      remainingPct: battery
    },
    gps: {
      primaryFix: 4,
      primarySatellites: 15,
      primaryHdop: 0.7,
      secondaryFix: 4,
      secondarySatellites: 12,
      secondaryHdop: 1.0
    },
    links: {
      telemetryRssi: 88 + Math.sin(seconds / 3) * 4,
      rcRssi: 93 + Math.cos(seconds / 4) * 3,
      fpvRssi: 82 + Math.sin(seconds / 5) * 6,
      packetLossPct: Math.max(0, 1.8 + Math.sin(seconds / 6) * 1.3),
      lastHeartbeatMs: now,
      latencyMs: 38 + Math.sin(seconds / 2) * 7,
      activeEndpoint: "browser-demo"
    },
    alerts: []
  };
}
