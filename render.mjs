// Render scene.html frame by frame with headless Chromium (DevTools protocol, virtual time).
// Usage: node render.mjs <seconds> <fps> <out dir> [only-times comma separated]
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const seconds = Number(process.argv[2]);
const fps = Number(process.argv[3]);
const out = process.argv[4];
const only = process.argv[5] ? process.argv[5].split(",").map(Number) : null;
mkdirSync(out, { recursive: true });

const port = 9333;
const chrome = spawn("chromium", [
  "--headless=new", `--remote-debugging-port=${port}`, "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
  "--force-device-scale-factor=1", "--window-size=1280,720", "--user-data-dir=" + join(here, "chrome-profile"), "about:blank",
], { stdio: "ignore" });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let target;
for (let i = 0; i < 50 && !target; i++) {
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch { await sleep(200); }
}
if (!target) { chrome.kill(); throw new Error("no page target"); }

const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const pending = new Map();
const waiters = [];
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  else if (msg.method) waiters.filter((w) => w.method === msg.method).forEach((w) => w.resolve(msg));
};
const send = (method, params = {}) => new Promise((resolve) => { const i = ++id; pending.set(i, resolve); ws.send(JSON.stringify({ id: i, method, params })); });
const waitFor = (method) => new Promise((resolve) => { const w = { method, resolve: (m) => { waiters.splice(waiters.indexOf(w), 1); resolve(m); } }; waiters.push(w); });

await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
const loaded = waitFor("Page.loadEventFired");
await send("Page.navigate", { url: "file://" + join(here, "scene.html") });
await loaded;
await sleep(300);

const step = 1000 / fps;
const frames = Math.round(seconds * fps);
for (let i = 0; i < frames; i++) {
  const t = i / fps;
  await send("Runtime.evaluate", { expression: `render(${t})` });
  await send("Runtime.evaluate", { expression: "new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))", awaitPromise: true });
  if (only && !only.some((x) => Math.abs(x - t) < 0.5 / fps)) continue;
  const shot = await send("Page.captureScreenshot", { format: "png" });
  writeFileSync(join(out, `f${String(i).padStart(4, "0")}.png`), Buffer.from(shot.result.data, "base64"));
  if (i % 20 === 0) console.error("frame", i, new Date().toISOString().slice(11, 19));
}
chrome.kill();
ws.close();
console.log(`rendered ${frames} frames (${only ? "selected" : "all"})`);
