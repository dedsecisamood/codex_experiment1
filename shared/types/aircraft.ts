import type { SafetyAlert } from "./alerts";

export type AircraftState = {
  connected: boolean;
  armed: boolean;
  mode: string;
  timestampMs: number;
  attitude: {
    rollDeg: number;
    pitchDeg: number;
    yawDeg: number;
  };
  position: {
    lat: number | null;
    lon: number | null;
    relativeAltM: number | null;
    headingDeg: number | null;
    groundSpeedMps: number | null;
  };
  power: {
    voltageV: number | null;
    currentA: number | null;
    remainingPct: number | null;
  };
  gps: {
    primaryFix: number | null;
    primarySatellites: number | null;
    primaryHdop: number | null;
    secondaryFix?: number | null;
    secondarySatellites?: number | null;
    secondaryHdop?: number | null;
  };
  links: {
    telemetryRssi?: number | null;
    rcRssi?: number | null;
    fpvRssi?: number | null;
    packetLossPct: number;
    lastHeartbeatMs: number;
    latencyMs?: number | null;
    activeEndpoint?: string | null;
  };
  alerts: SafetyAlert[];
};

export type CommandAck = {
  type: "commandAck";
  accepted: boolean;
  command: string;
  message: string;
  timestampMs?: number;
  path?: string;
};

export const EMPTY_AIRCRAFT_STATE: AircraftState = {
  connected: false,
  armed: false,
  mode: "UNKNOWN",
  timestampMs: 0,
  attitude: { rollDeg: 0, pitchDeg: 0, yawDeg: 0 },
  position: {
    lat: null,
    lon: null,
    relativeAltM: null,
    headingDeg: null,
    groundSpeedMps: null,
  },
  power: {
    voltageV: null,
    currentA: null,
    remainingPct: null,
  },
  gps: {
    primaryFix: null,
    primarySatellites: null,
    primaryHdop: null,
    secondaryFix: null,
    secondarySatellites: null,
    secondaryHdop: null,
  },
  links: {
    telemetryRssi: null,
    rcRssi: null,
    fpvRssi: null,
    packetLossPct: 0,
    lastHeartbeatMs: 0,
    latencyMs: null,
    activeEndpoint: null,
  },
  alerts: [],
};

