import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  build: { outDir: "../src/practice_tracker/static", emptyOutDir: true },
  // `npm run dev` expects `practice-tracker start` to be running too.
  server: { proxy: { "/api": "http://127.0.0.1:8420" } },
});
