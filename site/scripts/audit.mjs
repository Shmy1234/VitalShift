import { spawn } from "node:child_process";
import { setTimeout } from "node:timers/promises";
const server = spawn(process.execPath, ["node_modules/next/dist/bin/next", "start", "-p", "3287"], {
  stdio: "inherit",
});
try {
  for (let i = 0; i < 60; i++) {
    if (server.exitCode !== null) throw Error("Production server exited");
    if (
      await fetch("http://localhost:3287")
        .then((r) => r.ok)
        .catch(() => false)
    )
      break;
    await setTimeout(500);
  }
  await import("./lighthouse.mjs");
} finally {
  server.kill();
}
