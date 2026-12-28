// @ts-check
import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";

export default defineConfig({
  site: "https://qld-school-profiles.vercel.app",
  trailingSlash: "always",
  integrations: [
    // The thanks page only makes sense after sending a report.
    sitemap({ filter: (page) => !page.endsWith("/report/thanks/") }),
  ],
  server: {
    port: 4321,
    host: "127.0.0.1",
  },
  vite: {
    assetsInclude: ["**/*.pdf"],
  },
});
