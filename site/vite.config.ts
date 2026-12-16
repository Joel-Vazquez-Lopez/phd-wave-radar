import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  // the matching model's runtime (~550 kB) is loaded only when someone matches interests
  build: { chunkSizeWarningLimit: 600 },
  test: { environment: "node" },
} as any);
