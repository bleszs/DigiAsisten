import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://127.0.0.1:5174",
    browserName: "chromium",
    channel: "msedge",
    screenshot: "only-on-failure",
  },
  webServer: [
    {
      command: "..\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8011",
      cwd: "../backend",
      url: "http://127.0.0.1:8011/api/health",
      reuseExistingServer: true,
      env: {
        JWT_SECRET: "e2e-secret-that-is-longer-than-thirty-two-characters",
        ADMIN_PASSWORD: "admin-password-aman",
        EMPLOYEE_PASSWORD: "employee-password-aman",
        DATABASE_URL: "sqlite:///./data/e2e-ui.db",
        ALLOWED_ORIGINS: "http://127.0.0.1:5174",
      },
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5174",
      url: "http://127.0.0.1:5174",
      reuseExistingServer: true,
      env: {
        VITE_API_TARGET: "http://127.0.0.1:8011",
      },
    },
  ],
});
