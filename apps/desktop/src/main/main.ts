import { app, BrowserWindow, ipcMain } from "electron";
import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

let mainWindow: BrowserWindow | null = null;
let backendProcess: ChildProcessWithoutNullStreams | null = null;

function appRoot(): string {
  return path.resolve(__dirname, "..", "..");
}

function repoRoot(): string {
  return path.resolve(appRoot(), "..", "..");
}

function startBackend(): void {
  if (process.env.GCI_EXTERNAL_BACKEND === "true" || backendProcess) {
    return;
  }

  const root = repoRoot();
  const python = process.env.GCI_PYTHON ?? "python";
  const backendScript = path.join(root, "services", "telemetry", "server.py");
  const endpoint = process.env.GCI_MAVLINK_ENDPOINT ?? "sim";
  const port = process.env.GCI_TELEMETRY_PORT ?? "8765";

  backendProcess = spawn(
    python,
    [backendScript, "--endpoint", endpoint, "--host", "127.0.0.1", "--port", port],
    {
      cwd: root,
      env: {
        ...process.env,
        PYTHONUNBUFFERED: "1"
      }
    }
  );

  backendProcess.stdout.on("data", (chunk) => {
    console.log(`[telemetry] ${chunk.toString().trim()}`);
  });
  backendProcess.stderr.on("data", (chunk) => {
    console.error(`[telemetry] ${chunk.toString().trim()}`);
  });
  backendProcess.on("exit", () => {
    backendProcess = null;
  });
}

async function createWindow(): Promise<void> {
  mainWindow = new BrowserWindow({
    width: 1480,
    height: 930,
    minWidth: 1180,
    minHeight: 760,
    backgroundColor: "#0b0d0f",
    title: "Delta Wing GCI",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false
    }
  });

  if (process.env.VITE_DEV_SERVER_URL) {
    await mainWindow.loadURL(process.env.VITE_DEV_SERVER_URL);
    mainWindow.webContents.openDevTools({ mode: "detach" });
  } else {
    await mainWindow.loadFile(path.join(__dirname, "..", "renderer", "index.html"));
  }
}

ipcMain.handle("app-version", () => app.getVersion());
ipcMain.handle("backend-status", () => ({
  managed: process.env.GCI_EXTERNAL_BACKEND !== "true",
  running: Boolean(backendProcess),
  port: Number(process.env.GCI_TELEMETRY_PORT ?? 8765)
}));

app.whenReady().then(() => {
  startBackend();
  void createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      void createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("before-quit", () => {
  if (backendProcess) {
    backendProcess.kill();
    backendProcess = null;
  }
});

