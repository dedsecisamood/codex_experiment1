export type MissionCommand = "WAYPOINT" | "TAKEOFF" | "LOITER" | "RTL" | "LAND" | "PAYLOAD";

export type PayloadAction = "ARM_PAYLOAD" | "RELEASE_PAYLOAD";

export type MissionWaypoint = {
  id: string;
  seq: number;
  command: MissionCommand;
  lat?: number;
  lon?: number;
  altM?: number;
  holdSec?: number;
  payloadAction?: PayloadAction;
};

