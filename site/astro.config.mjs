// @ts-check
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://qld-school-profiles.vercel.app",
  trailingSlash: "always",
  server: {
    port: 4321,
    host: "127.0.0.1",
  },
  vite: {
    assetsInclude: ["**/*.pdf"],
  },
});
