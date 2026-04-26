import { FileJson, Save } from "lucide-react";
import type { TimelineEvent } from "@renderer/store/useTelemetrySocket";
import { fmtTime } from "@renderer/components/format";

type LogFeedProps = {
  events: TimelineEvent[];
  sendCommand: (command: string, payload?: Record<string, unknown>) => boolean;
};

export function LogFeed({ events, sendCommand }: LogFeedProps) {
  return (
    <section className="panel log-feed">
      <div className="panel-header">
        <span>Timeline / Logs</span>
        <div className="header-actions">
          <button className="icon-btn" title="Export JSON" onClick={() => sendCommand("exportLog", { format: "json" })}>
            <FileJson size={17} />
          </button>
          <button className="icon-btn" title="Export CSV" onClick={() => sendCommand("exportLog", { format: "csv" })}>
            <Save size={17} />
          </button>
        </div>
      </div>
      <div className="event-list">
        {events.length === 0 ? (
          <div className="event-row muted">
            <span>--:--:--</span>
            <p>Waiting for backend events.</p>
          </div>
        ) : (
          events.map((event) => (
            <div className={`event-row level-${event.level.toLowerCase()}`} key={event.id}>
              <span>{fmtTime(event.timestampMs)}</span>
              <p>{event.message}</p>
            </div>
          ))
        )}
      </div>
    </section>
  );
}

