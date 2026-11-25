// @ts-check
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "http://localhost:4321",
  trailingSlash: "always",
  server: {
    port: 4321,
    host: "127.0.0.1",
  },
  vite: {
    assetsInclude: ["**/*.pdf"],
  },
});
