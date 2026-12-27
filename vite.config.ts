import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  // Relative asset paths work on the stable GitHub Pages project URL and local previews.
  base: "./",
  plugins: [react()],
  server: { host: "0.0.0.0", proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: true } } },
  preview: { host: "0.0.0.0" },
});
