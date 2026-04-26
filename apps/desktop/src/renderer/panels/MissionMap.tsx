import L from "leaflet";
import { useEffect, useState } from "react";
import { Circle, MapContainer, Marker, Polyline, TileLayer, useMap, useMapEvents } from "react-leaflet";
import type { AircraftState } from "@shared/types/aircraft";
import type { MissionWaypoint } from "@shared/types/mission";

const BARISHAL_CENTER: [number, number] = [22.701, 90.3535];
const BANGLADESH_CENTER: [number, number] = [23.685, 90.3563];
const MAP_LAYERS = {
  street: {
    label: "Street",
    url: "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    attribution: "&copy; OpenStreetMap contributors"
  },
  satellite: {
    label: "Satellite",
    url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attribution: "Tiles &copy; Esri, Maxar, Earthstar Geographics"
  }
} as const;

type MissionMapProps = {
  state: AircraftState;
  waypoints: MissionWaypoint[];
  locked: boolean;
  onAddWaypoint: (lat: number, lon: number) => void;
  onMoveWaypoint: (id: string, lat: number, lon: number) => void;
};

const vehicleIcon = L.divIcon({
  className: "vehicle-marker",
  html: "<div class=\"vehicle-arrow\"></div>",
  iconSize: [34, 34],
  iconAnchor: [17, 17]
});

const barishalIcon = L.divIcon({
  className: "barishal-marker",
  html: "<div class=\"barishal-pin\"><i></i><span>BARISHAL</span><small>22.7010 N / 90.3535 E</small></div>",
  iconSize: [188, 58],
  iconAnchor: [20, 48]
});

function waypointIcon(seq: number) {
  return L.divIcon({
    className: "waypoint-marker",
    html: `<span>${seq + 1}</span>`,
    iconSize: [26, 26],
    iconAnchor: [13, 13]
  });
}

function WaypointCapture({ locked, onAddWaypoint }: Pick<MissionMapProps, "locked" | "onAddWaypoint">) {
  useMapEvents({
    click(event) {
      if (!locked) {
        onAddWaypoint(event.latlng.lat, event.latlng.lng);
      }
    }
  });
  return null;
}

function FocusController({ focusNonce }: { focusNonce: number }) {
  const map = useMap();

  useEffect(() => {
    if (focusNonce > 0) {
      map.flyTo(BARISHAL_CENTER, 12, { duration: 0.7 });
    }
  }, [focusNonce, map]);

  return null;
}

export function MissionMap({ state, waypoints, locked, onAddWaypoint, onMoveWaypoint }: MissionMapProps) {
  const [layer, setLayer] = useState<keyof typeof MAP_LAYERS>("street");
  const [focusNonce, setFocusNonce] = useState(0);
  const aircraftPosition: [number, number] =
    state.position.lat !== null && state.position.lon !== null
      ? [state.position.lat, state.position.lon]
      : BARISHAL_CENTER;
  const activeLayer = MAP_LAYERS[layer];
  const path = waypoints
    .filter((wp) => wp.lat !== undefined && wp.lon !== undefined)
    .map((wp) => [wp.lat as number, wp.lon as number] as [number, number]);

  return (
    <section className="panel map-panel">
      <div className="panel-header">
        <span>Bangladesh Map / Mission</span>
        <strong>{locked ? "LOCKED" : `BARISHAL / ${waypoints.length} WP`}</strong>
      </div>
      <div className="map-frame">
        <MapContainer center={BANGLADESH_CENTER} zoom={7} minZoom={6} maxZoom={19} scrollWheelZoom className="mission-map">
          <TileLayer
            key={layer}
            attribution={activeLayer.attribution}
            url={activeLayer.url}
            errorTileUrl="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=="
          />
          <FocusController focusNonce={focusNonce} />
          <WaypointCapture locked={locked} onAddWaypoint={onAddWaypoint} />
          <Circle
            center={BARISHAL_CENTER}
            radius={1300}
            pathOptions={{ color: "#ff5e57", fillColor: "#ff5e57", fillOpacity: 0.08, weight: 2 }}
          />
          <Marker position={BARISHAL_CENTER} icon={barishalIcon} zIndexOffset={1200} />
          <Marker position={aircraftPosition} icon={vehicleIcon} zIndexOffset={1000} />
          {path.length > 1 ? <Polyline positions={path} pathOptions={{ color: "#58d5c9", weight: 3 }} /> : null}
          {waypoints.map((wp, index) =>
            wp.lat !== undefined && wp.lon !== undefined ? (
              <Marker
                key={wp.id}
                position={[wp.lat, wp.lon]}
                icon={waypointIcon(index)}
                draggable={!locked}
                eventHandlers={{
                  dragend(event) {
                    const pos = event.target.getLatLng();
                    onMoveWaypoint(wp.id, pos.lat, pos.lng);
                  }
                }}
              />
            ) : null
          )}
        </MapContainer>
        <div className="map-toolbar">
          <div className="layer-switch" aria-label="Map layer">
            {(Object.keys(MAP_LAYERS) as Array<keyof typeof MAP_LAYERS>).map((key) => (
              <button className={layer === key ? "active" : ""} key={key} onClick={() => setLayer(key)}>
                {MAP_LAYERS[key].label}
              </button>
            ))}
          </div>
          <button className="map-focus" onClick={() => setFocusNonce((value) => value + 1)}>
            Focus Barishal
          </button>
        </div>
        <div className="map-coordinate-card">
          <strong>BARISHAL</strong>
          <span>Bangladesh operations reference</span>
          <em>22.7010 N / 90.3535 E</em>
        </div>
      </div>
    </section>
  );
}
