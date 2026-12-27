import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  // Relative asset paths keep the SPA portable when served from the application root.
  base: "./",
  plugins: [react()],
  server: { host: "0.0.0.0", proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: true } } },
  preview: { host: "0.0.0.0" },
});
