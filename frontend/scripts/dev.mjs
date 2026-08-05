import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const projectDir = path.resolve(frontendDir, "..");
const backendDir = path.join(projectDir, "backend");
const backendUrl = process.env.VITE_API_TARGET || "http://127.0.0.1:8000";
const pythonCandidates = process.platform === "win32"
  ? [
      path.join(projectDir, ".venv", "Scripts", "python.exe"),
      path.join(backendDir, ".venv", "Scripts", "python.exe"),
    ]
  : [path.join(projectDir, ".venv", "bin", "python")];
const python = pythonCandidates.find(existsSync) || "python";
const viteCli = path.join(frontendDir, "node_modules", "vite", "bin", "vite.js");

let backendProcess = null;
let frontendProcess = null;
let stopping = false;

async function backendIsReady() {
  try {
    const response = await fetch(`${backendUrl}/api/health`, {
      signal: AbortSignal.timeout(1500),
    });
    return response.ok;
  } catch {
    return false;
  }
}

async function waitForBackend() {
  for (let attempt = 0; attempt < 60; attempt += 1) {
    if (await backendIsReady()) return;
    if (backendProcess?.exitCode !== null) {
      throw new Error(`Backend berhenti dengan kode ${backendProcess.exitCode}.`);
    }
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  throw new Error("Backend belum siap setelah 30 detik.");
}

function stopChildren(exitCode = 0) {
  if (stopping) return;
  stopping = true;
  if (frontendProcess?.exitCode === null) frontendProcess.kill();
  if (backendProcess?.exitCode === null) backendProcess.kill();
  process.exitCode = exitCode;
}

process.on("SIGINT", () => stopChildren(0));
process.on("SIGTERM", () => stopChildren(0));

try {
  if (!(await backendIsReady())) {
    console.log(`Menyalakan backend DigiAsisten di ${backendUrl} ...`);
    backendProcess = spawn(
      python,
      ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
      { cwd: backendDir, env: process.env, stdio: "inherit", windowsHide: true },
    );
    await waitForBackend();
    console.log("Backend DigiAsisten siap.");
  } else {
    console.log(`Backend DigiAsisten sudah aktif di ${backendUrl}.`);
  }

  frontendProcess = spawn(
    process.execPath,
    [viteCli, ...process.argv.slice(2)],
    { cwd: frontendDir, env: process.env, stdio: "inherit", windowsHide: true },
  );
  frontendProcess.on("exit", (code) => stopChildren(code || 0));
  backendProcess?.on("exit", (code) => {
    if (!stopping) {
      console.error(`Backend berhenti (kode ${code ?? "tidak diketahui"}).`);
      stopChildren(code || 1);
    }
  });
} catch (error) {
  console.error(`Gagal menjalankan DigiAsisten: ${error.message}`);
  stopChildren(1);
}
