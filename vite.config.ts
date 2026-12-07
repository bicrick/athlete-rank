import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// GitHub Pages project sites need /athlete-rank/; Vercel/root deploys use /.
const base = process.env.VITE_BASE || "/";

export default defineConfig({
  plugins: [react()],
  base,
});
