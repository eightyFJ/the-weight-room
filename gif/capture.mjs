// Capture a running scene as numbered JPEG frames through the Chrome DevTools Protocol.
//   node capture.mjs URL OUTDIR SECONDS FPS WIDTH HEIGHT
// Prints the real frames-per-second achieved, so the GIF plays at the true speed.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [url, out, secs = "8", fps = "12", w = "960", h = "540", fmt = "jpeg"] = process.argv.slice(2);
// BENCH_CHROME overrides (as in check_visual.py); otherwise the usual Windows install place
const CHROME = process.env.BENCH_CHROME || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const port = 9400 + Math.floor(Math.random() * 400);
const prof = mkdtempSync(join(tmpdir(), "gifprof-"));
mkdirSync(out, { recursive: true });
const chrome = spawn(CHROME, ["--headless=new", "--hide-scrollbars", "--mute-audio", "--no-first-run",
  `--user-data-dir=${prof}`, `--window-size=${w},${h}`, `--remote-debugging-port=${port}`,
  "--ignore-gpu-blocklist", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch {}
}
if (!target) { console.error("chrome did not start"); chrome.kill(); process.exit(1); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const wait = new Map();
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise((r) => { const n = ++id; wait.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });

await send("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: 1, mobile: false });
await send("Page.enable");
await send("Page.navigate", { url });
await sleep(4000); // let three.js load and the first frames settle
if (fmt === "stream") {
  // Chrome's screencast: every painted frame (JPEG q95) with its real timestamp. Writes frames.txt, an ffmpeg
  // concat list with each frame's true duration, so the video plays smoothly at the real speed.
  const got = []; let k = 0;
  ws.addEventListener("message", (e) => {
    const m = JSON.parse(e.data);
    if (m.method !== "Page.screencastFrame") return;
    const name = `f${String(k++).padStart(5, "0")}.jpg`;
    writeFileSync(join(out, name), Buffer.from(m.params.data, "base64"));
    got.push([m.params.metadata.timestamp, name]);
    ws.send(JSON.stringify({ id: ++id, method: "Page.screencastFrameAck", params: { sessionId: m.params.sessionId } }));
  });
  await send("Page.startScreencast", { format: "jpeg", quality: 95, maxWidth: +w, maxHeight: +h, everyNthFrame: 1 });
  await sleep(+secs * 1000);
  await send("Page.stopScreencast");
  let txt = "";
  for (let i = 0; i < got.length; i++) {
    const dur = i + 1 < got.length ? got[i + 1][0] - got[i][0] : 1 / +fps;
    txt += `file '${got[i][1]}'\nduration ${dur.toFixed(4)}\n`;
  }
  txt += `file '${got[got.length - 1][1]}'\n`;
  writeFileSync(join(out, "frames.txt"), txt);
  console.log((got.length / (got[got.length - 1][0] - got[0][0])).toFixed(2));
  ws.close(); chrome.kill(); await sleep(500);
  try { rmSync(prof, { recursive: true, force: true }); } catch {}
  process.exit(0);
}
const n = Math.round(+secs * +fps), step = 1000 / +fps, t0 = Date.now();
for (let i = 0; i < n; i++) {
  const due = t0 + i * step; const d = due - Date.now(); if (d > 0) await sleep(d);
  const r = await send("Page.captureScreenshot", fmt === "png" ? { format: "png" } : { format: "jpeg", quality: 88 });
  writeFileSync(join(out, `f${String(i).padStart(4, "0")}.${fmt === "png" ? "png" : "jpg"}`), Buffer.from(r.result.data, "base64"));
}
const real = n / ((Date.now() - t0) / 1000);
console.log(real.toFixed(2));
ws.close(); chrome.kill();
await sleep(500);
try { rmSync(prof, { recursive: true, force: true }); } catch {}
