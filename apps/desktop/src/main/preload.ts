import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("gci", {
  getAppVersion: () => ipcRenderer.invoke("app-version"),
  getBackendStatus: () => ipcRenderer.invoke("backend-status")
});

