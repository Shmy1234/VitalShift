import { defineConfig } from "@playwright/test";
export default defineConfig({
  testMatch: "**/*.spec.ts",
  workers: 1,
  timeout: 180000,
  use: {
    baseURL: "http://localhost:3287",
    channel: process.env.CI ? undefined : "chrome",
    reducedMotion: "reduce",
  },
  webServer: {
    command: "npm run start -- -p 3287",
    url: "http://localhost:3287",
    reuseExistingServer: false,
    env: { GUEST_DAILY_AI_LIMIT: "2" },
  },
});
