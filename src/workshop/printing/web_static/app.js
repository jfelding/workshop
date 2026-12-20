// Read-only P3C page: polls /api/status, shows /stream.mjpg while the page is visible.
"use strict";
const $ = (id) => document.getElementById(id);
const cam = $("cam"), note = $("camnote"), toggle = $("toggle"), full = $("full");
let video = $("video");
let paused = false, streaming = false, startedAt = 0, gotFrame = false, retry = 1000, retryTimer = 0;

function showNote(text) { note.textContent = text; note.hidden = !text; }

function startVideo() {
  if (paused || document.hidden) return;
  clearTimeout(retryTimer);
  // A fresh element each time: it drops any half-dead connection the old one held.
  const img = document.createElement("img");
  img.id = "video"; img.alt = "Printer camera";
  img.addEventListener("load", () => { gotFrame = true; retry = 1000; showNote(""); });
  img.addEventListener("error", () => { if (streaming) scheduleRetry("Camera interrupted, reconnecting…"); });
  img.src = "/stream.mjpg?t=" + Date.now();
  stopVideo();
  video.replaceWith(img);
  video = img;
  streaming = true; startedAt = Date.now(); gotFrame = false;
  if (note.hidden) showNote("Connecting to the camera…");
}

function stopVideo() {
  // Removing src ends the request, so the server can stop the camera when nobody watches.
  streaming = false;
  video.removeAttribute("src");
}

function scheduleRetry(text) {
  stopVideo();
  showNote(text);
  clearTimeout(retryTimer);
  retryTimer = setTimeout(startVideo, retry);
  retry = Math.min(retry * 2, 15000);
}

toggle.addEventListener("click", () => {
  paused = !paused;
  toggle.textContent = paused ? "Play" : "Pause";
  if (paused) { stopVideo(); showNote("Video paused"); } else { showNote("Connecting to the camera…"); startVideo(); }
});

if (cam.requestFullscreen) {
  full.addEventListener("click", async () => {
    if (document.fullscreenElement) { await document.exitFullscreen(); return; }
    try {
      await cam.requestFullscreen({ navigationUI: "hide" });
      if (screen.orientation && screen.orientation.lock) await screen.orientation.lock("landscape").catch(() => {});
    } catch (e) { /* refused: stay as we are */ }
  });
} else {
  full.hidden = true;
}

document.addEventListener("visibilitychange", () => {
  if (document.hidden) { stopVideo(); } else { startVideo(); poll(); }
});

// ---- status ------------------------------------------------------------------------------------------
const pillClass = { RUNNING: "run", PREPARE: "run", PAUSE: "pause", FAILED: "bad" };
const fmt = (v, unit) => (v === null || v === undefined ? "–" : Math.round(v) + unit);
const pad = (n) => String(n).padStart(2, "0");

function temp(now, target) {
  return fmt(now, "°") + (target ? ` <small>/ ${Math.round(target)}°</small>` : "");
}

function render(s) {
  const st = s.state || (s.connected ? "?" : "OFFLINE");
  $("state").textContent = st;
  $("state").className = "pill " + (pillClass[st] || (s.print_error ? "bad" : ""));
  $("job").textContent = s.job || "P3C";
  document.title = s.percent != null && st === "RUNNING" ? `${s.percent} % · P3C` : "P3C";
  const pct = s.percent ?? 0;
  $("percent").textContent = s.percent != null ? pct + " %" : "–";
  $("bar").style.width = Math.max(0, Math.min(100, pct)) + "%";
  const [layer, layers] = s.layer || [];
  $("layer").textContent = layers ? `Layer ${layer} of ${layers}` : "Layer –";
  const active = ["RUNNING", "PREPARE", "PAUSE"].includes(st);
  if (active && s.remaining_min != null) {
    const m = s.remaining_min;
    $("left").textContent = (m >= 60 ? `${Math.floor(m / 60)} h ${pad(m % 60)} min` : `${m} min`) + " left";
    const end = new Date(Date.now() + m * 60000);
    const sameDay = end.toDateString() === new Date().toDateString();
    $("eta").textContent = `done ${sameDay ? "" : "tomorrow "}~${pad(end.getHours())}:${pad(end.getMinutes())}`;
  } else {
    $("left").textContent = ""; $("eta").textContent = "";
  }
  $("stage").textContent = active && s.stage ? s.stage : "";
  $("nozzle").innerHTML = temp(s.nozzle_c, s.nozzle_target_c);
  $("bed").innerHTML = temp(s.bed_c, s.bed_target_c);
  $("chamber").innerHTML = fmt(s.chamber_c, "°");
  const box = $("alerts");
  // Meanings come from a local file: textContent only, never innerHTML.
  const details = s.alert_details || [];
  box.replaceChildren(...(s.alerts || []).map((a, i) => {
    const d = document.createElement("div"), code = document.createElement("div");
    code.className = "code"; code.textContent = a; d.append(code);
    const x = details[i] && details[i].alert === a ? details[i] : null;
    if (x && x.meaning) { const m = document.createElement("p"); m.className = "meaning"; m.textContent = x.meaning; d.append(m); }
    if (x && x.verdict) {
      const v = document.createElement("p"); v.className = "verdict";
      v.textContent = "Ours: " + x.verdict + (x.note ? ". " + x.note : ""); d.append(v);
    }
    return d;
  }));
  box.hidden = !(s.alerts && s.alerts.length);
  box.className = "alerts" + (s.print_error || st === "FAILED" || st === "PAUSE" ? "" : " notice");
  const c = s.camera || {};
  const parts = [s.report_age_s != null ? `updated ${Math.round(s.report_age_s)} s ago` : "waiting for the printer"];
  if (c.running) parts.push(`camera ${c.fps} fps, ${c.viewers} watching`);
  else if (c.error) parts.push(`camera: ${c.error}`);
  $("foot").textContent = parts.join(" · ") + " · read-only";
  // Watchdog: the stream went quiet without an error event (a stalled connection). Start it again.
  if (streaming && Date.now() - startedAt > 20000 &&
      (!c.running || (c.frame_age_s != null && c.frame_age_s > 10) || !gotFrame)) {
    scheduleRetry(c.error ? `Camera: ${c.error}. Retrying…` : "Camera stalled, reconnecting…");
  }
}

let pollTimer = 0;
async function poll() {
  clearTimeout(pollTimer);
  if (document.hidden) return;
  try {
    const r = await fetch("/api/status", { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    render(await r.json());
  } catch (e) {
    $("state").textContent = "NO SERVER"; $("state").className = "pill bad";
    $("foot").textContent = "This page cannot reach its server. Retrying…";
  }
  pollTimer = setTimeout(poll, 2000);
}

poll();
startVideo();
