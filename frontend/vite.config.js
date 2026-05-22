import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      "/research": "http://localhost:8000",
      "/status": "http://localhost:8000",
      "/health": "http://localhost:8000",
    },
  },
  build: {
    // Default local build: outputs into app/static so FastAPI serves it directly.
    // Override with VITE_OUT_DIR env var for Docker multi-stage build.
    outDir: process.env.VITE_OUT_DIR ?? "../backend/app/static",
    emptyOutDir: true,
  },
});
