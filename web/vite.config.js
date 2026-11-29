import { svelte } from "@sveltejs/vite-plugin-svelte";
import { defineConfig } from "vite";

// GitHub Pages serves the site from /<repository>/, so the build sets that base.
export default defineConfig({
  base: process.env.SITE_BASE ?? "/",
  plugins: [svelte()],
  test: { environment: "node" },
});
