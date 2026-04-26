/// <reference types="vite/client" />

interface Window {
  gci?: {
    getAppVersion: () => Promise<string>;
    getBackendStatus: () => Promise<{ managed: boolean; running: boolean; port: number }>;
  };
}

