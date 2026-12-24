import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:5173";

export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.ts",
  workers: 1,
  use: {
    baseURL,
    viewport: { width: 1280, height: 900 },
    launchOptions: { executablePath: process.env.CHROME_PATH, args: ["--use-angle=gl", "--ignore-gpu-blocklist"] },
  },
  // The site, and the island drawn live for the test of its flights.
  webServer: ([["dev", 5173], ["dev:island", 5174]] as const).map(([script, port]) => ({
    command: `npm run ${script} -- --host 127.0.0.1 --port ${port} --strictPort`,
    url: `http://127.0.0.1:${port}`,
    reuseExistingServer: !process.env.CI,
  })),
});
