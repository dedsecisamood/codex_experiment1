import { useEffect, useRef } from "react";
import type { AircraftState } from "@shared/types/aircraft";
import { fmtNumber, fmtSpeedKmh } from "@renderer/components/format";
import { MetricTile } from "@renderer/components/MetricTile";

type FlightHudProps = {
  state: AircraftState;
};

export function FlightHud({ state }: FlightHudProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const scale = window.devicePixelRatio || 1;
    canvas.width = rect.width * scale;
    canvas.height = rect.height * scale;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.scale(scale, scale);
    drawHud(ctx, rect.width, rect.height, state);
  }, [state]);

  return (
    <section className="panel hud-panel">
      <div className="panel-header">
        <span>Flight HUD</span>
        <strong>{state.connected ? "LIVE" : "STALE"}</strong>
      </div>
      <canvas ref={canvasRef} className="hud-canvas" />
      <div className="hud-metrics">
        <MetricTile label="ROLL" value={fmtNumber(state.attitude.rollDeg, 1)} unit="deg" />
        <MetricTile label="PITCH" value={fmtNumber(state.attitude.pitchDeg, 1)} unit="deg" />
        <MetricTile label="HDG" value={fmtNumber(state.position.headingDeg ?? state.attitude.yawDeg)} unit="deg" />
        <MetricTile label="SPD" value={fmtSpeedKmh(state.position.groundSpeedMps)} unit="km/h" />
        <MetricTile label="ALT" value={fmtNumber(state.position.relativeAltM)} unit="m" />
        <MetricTile label="CURR" value={fmtNumber(state.power.currentA, 1)} unit="A" />
      </div>
    </section>
  );
}

function drawHud(ctx: CanvasRenderingContext2D, width: number, height: number, state: AircraftState) {
  ctx.clearRect(0, 0, width, height);
  const cx = width / 2;
  const cy = height / 2;
  const roll = (state.attitude.rollDeg * Math.PI) / 180;
  const pitchOffset = Math.max(-90, Math.min(90, state.attitude.pitchDeg)) * 3.1;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-roll);
  ctx.translate(0, pitchOffset);

  ctx.fillStyle = "#10232a";
  ctx.fillRect(-width, -height * 2, width * 2, height * 2);
  ctx.fillStyle = "#332616";
  ctx.fillRect(-width, 0, width * 2, height * 2);

  ctx.strokeStyle = "#f5c451";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(-width, 0);
  ctx.lineTo(width, 0);
  ctx.stroke();

  ctx.strokeStyle = "rgba(238, 245, 247, 0.65)";
  ctx.lineWidth = 1;
  for (let mark = -60; mark <= 60; mark += 10) {
    if (mark === 0) continue;
    const y = -mark * 3.1;
    const span = mark % 20 === 0 ? 76 : 44;
    ctx.beginPath();
    ctx.moveTo(-span, y);
    ctx.lineTo(span, y);
    ctx.stroke();
    ctx.fillStyle = "rgba(238, 245, 247, 0.75)";
    ctx.font = "11px Inter, system-ui, sans-serif";
    ctx.fillText(String(Math.abs(mark)), span + 8, y + 4);
    ctx.fillText(String(Math.abs(mark)), -span - 24, y + 4);
  }
  ctx.restore();

  ctx.strokeStyle = "#e9f7f4";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(cx - 72, cy);
  ctx.lineTo(cx - 22, cy);
  ctx.moveTo(cx + 22, cy);
  ctx.lineTo(cx + 72, cy);
  ctx.moveTo(cx, cy - 10);
  ctx.lineTo(cx, cy + 12);
  ctx.stroke();

  ctx.strokeStyle = "#58d5c9";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.arc(cx, cy, Math.min(width, height) * 0.42, Math.PI * 1.08, Math.PI * 1.92);
  ctx.stroke();

  ctx.fillStyle = "#e9f7f4";
  ctx.font = "12px Inter, system-ui, sans-serif";
  ctx.fillText(`ROLL ${state.attitude.rollDeg.toFixed(1)}`, 16, 24);
  ctx.fillText(`PITCH ${state.attitude.pitchDeg.toFixed(1)}`, 16, 44);
  ctx.fillText(`YAW ${(state.position.headingDeg ?? state.attitude.yawDeg).toFixed(0)}`, width - 86, 24);
}

