#pragma once
#include <Arduino.h>

// SleepGuardian G31 — Embedded Web Dashboard matching the latest Next.js + shadcn/ui design
// Served directly from ESP32-S3 Gateway Flash (:80) with zero external CDNs.

static const char GATEWAY_DASHBOARD_HTML[] PROGMEM = R"rawliteral(<!DOCTYPE html>
<html lang="en" class="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>SleepGuardian — ESP32-S3 Gateway</title>
<style>
  :root {
    --bg: #ffffff; --fg: #101828; --card: #ffffff; --surface: #f8f9fc;
    --muted: #f2f4f7; --muted-fg: #667085; --border: #e4e7ec;
    --primary: #4f46e5; --primary-fg: #ffffff; --sidebar: #f5f6fa;
    --sidebar-fg: #344054; --sidebar-active: #ffffff; --sidebar-border: #e4e7ec;
    --node1: #2a78d6; --node2: #eb6834; --node3: #1baf7a;
    --snore: #6250d6; --talk: #e87ba4; --ambient: #e6e9f0;
    --good: #0ca30c; --warn: #e5a000; --crit: #d03b3b; --grid: #eef0f3;
    --shadow: 0 1px 2px rgba(16,24,40,.04), 0 1px 3px rgba(16,24,40,.03);
  }
  .dark {
    --bg: #0b0d12; --fg: #eeeef0; --card: #12151c; --surface: #0f1219;
    --muted: #1a1e27; --muted-fg: #9a9ca6; --border: rgba(255,255,255,.08);
    --primary: #8b8ff8; --primary-fg: #0b0d12; --sidebar: #0e1016;
    --sidebar-fg: #d7d8de; --sidebar-active: #1a1e28; --sidebar-border: rgba(255,255,255,.06);
    --node1: #3987e5; --node2: #d95926; --node3: #199e70;
    --snore: #9085e9; --talk: #d55181; --ambient: #2e3340;
    --good: #22c55e; --warn: #f59e0b; --crit: #e66767; --grid: #232733;
    --shadow: none;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--fg); font-size: 13px; line-height: 1.45;
    display: flex; min-height: 100vh; -webkit-font-smoothing: antialiased;
  }
  .tabular { font-variant-numeric: tabular-nums; }
  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }

  /* Sidebar */
  aside {
    width: 232px; flex-shrink: 0; background: var(--sidebar);
    border-right: 1px solid var(--sidebar-border);
    display: flex; flex-direction: column; justify-content: space-between;
    padding: 16px 12px;
  }
  .brand { display: flex; align-items: center; gap: 10px; padding: 4px 6px 18px; }
  .logo {
    width: 32px; height: 32px; border-radius: 10px; background: var(--primary);
    color: #fff; display: grid; place-items: center; flex-shrink: 0;
  }
  .brand-title { font-weight: 600; font-size: 14px; color: var(--fg); line-height: 1.2; }
  .brand-sub { font-size: 11px; color: var(--muted-fg); }
  .nav-lbl { font-size: 11px; font-weight: 500; color: var(--muted-fg); padding: 0 10px 6px; }
  .nav-item {
    display: flex; align-items: center; justify-content: space-between;
    gap: 8px; padding: 8px 10px; border-radius: 8px; color: var(--sidebar-fg);
    cursor: pointer; font-size: 13px; font-weight: 500; margin-bottom: 2px;
    border: 1px solid transparent; transition: background .15s;
  }
  .nav-item:hover { background: var(--muted); }
  .nav-item.active {
    background: var(--sidebar-active); color: var(--fg);
    border-color: var(--border); box-shadow: var(--shadow);
  }
  .nav-left { display: flex; align-items: center; gap: 9px; }
  .nav-badge {
    font-size: 11px; font-weight: 600; min-width: 19px; height: 19px;
    border-radius: 999px; background: color-mix(in srgb, var(--talk) 22%, transparent);
    color: var(--talk); display: none; place-items: center; padding: 0 5px;
  }
  .nav-badge.show { display: grid; }
  .privacy-box {
    border: 1px solid var(--border); background: var(--card);
    border-radius: 10px; padding: 10px; font-size: 11px; color: var(--muted-fg);
    display: flex; gap: 8px; align-items: flex-start; margin-bottom: 10px;
  }
  .side-foot { font-size: 11px; color: var(--muted-fg); padding: 0 4px; display: flex; align-items: center; gap: 6px; }

  /* Main Area */
  .main { flex: 1; min-width: 0; display: flex; flex-direction: column; }
  header {
    height: 52px; border-bottom: 1px solid var(--border); padding: 0 20px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    background: var(--bg); position: sticky; top: 0; z-index: 10;
  }
  .crumb { display: flex; align-items: center; gap: 8px; font-size: 13px; }
  .crumb span { color: var(--muted-fg); }
  .crumb strong { font-weight: 600; color: var(--fg); }
  .hdr-right { display: flex; align-items: center; gap: 8px; }
  .pill {
    display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; font-weight: 500;
    padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border);
    background: var(--card); color: var(--muted-fg); white-space: nowrap;
  }
  .pill.good { color: var(--good); border-color: color-mix(in srgb, var(--good) 35%, transparent); background: color-mix(in srgb, var(--good) 10%, var(--card)); }
  .pill.warn { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 35%, transparent); background: color-mix(in srgb, var(--warn) 10%, var(--card)); }
  .pill.crit { color: var(--crit); border-color: color-mix(in srgb, var(--crit) 35%, transparent); background: color-mix(in srgb, var(--crit) 10%, var(--card)); }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--good); flex-shrink: 0; }
  .dot.pulse { animation: pulse 1.6s ease-out infinite; }
  .dot.off { background: var(--crit); animation: none; }
  @keyframes pulse {
    0% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--good) 55%, transparent); }
    100% { box-shadow: 0 0 0 7px transparent; }
  }
  button {
    font: inherit; font-size: 12px; font-weight: 500; cursor: pointer;
    padding: 6px 11px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--card); color: var(--fg); display: inline-flex;
    align-items: center; gap: 6px; transition: background .15s;
  }
  button:hover { background: var(--muted); }
  button.primary { background: var(--primary); color: var(--primary-fg); border-color: var(--primary); }
  button.primary:hover { opacity: .9; }

  .content { padding: 18px 20px; display: flex; flex-direction: column; gap: 14px; max-width: 1360px; width: 100%; margin: 0 auto; }
  .view { display: none; flex-direction: column; gap: 14px; }
  .view.active { display: flex; }

  .card {
    background: var(--card); border: 1px solid var(--border);
    border-radius: 12px; padding: 14px 16px; box-shadow: var(--shadow);
  }
  .card-hdr {
    display: flex; align-items: center; justify-content: space-between;
    gap: 8px; margin-bottom: 12px;
  }
  .card-title { font-size: 14px; font-weight: 600; color: var(--fg); display: flex; align-items: center; gap: 8px; }

  /* Pipeline strip */
  .pipe-grid { display: grid; grid-template-columns: 1fr 18px 1.25fr 18px 1.05fr 18px 0.9fr; align-items: center; gap: 4px; }
  .pipe-box {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: 11px 12px;
  }
  .pipe-top { display: flex; align-items: center; gap: 9px; margin-bottom: 10px; }
  .pipe-ico {
    width: 28px; height: 28px; border-radius: 8px;
    background: color-mix(in srgb, var(--primary) 14%, transparent);
    color: var(--primary); display: grid; place-items: center; flex-shrink: 0;
  }
  .pipe-name { font-size: 12.5px; font-weight: 600; display: flex; align-items: center; gap: 6px; }
  .pipe-sub { font-size: 11px; color: var(--muted-fg); }
  .pipe-stats { display: flex; flex-wrap: wrap; gap: 14px; }
  .st-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted-fg); }
  .st-val { font-size: 14px; font-weight: 600; color: var(--fg); }
  .pipe-conn { position: relative; height: 1px; background: var(--border); }
  .flow-dot {
    position: absolute; top: -2.5px; width: 5px; height: 5px; border-radius: 50%;
    background: var(--primary); animation: flow 1.5s linear infinite;
  }
  @keyframes flow { 0%{left:0;opacity:0} 25%{opacity:1} 75%{opacity:1} 100%{left:100%;opacity:0} }

  /* Env + Flag Row */
  .env-row { display: grid; grid-template-columns: minmax(0, 1fr) 275px; gap: 14px; }
  .env-strip {
    display: grid; grid-template-columns: repeat(5, 1fr);
    background: var(--card); border: 1px solid var(--border);
    border-radius: 12px; overflow: hidden; box-shadow: var(--shadow);
  }
  .env-cell {
    padding: 13px 14px 0; border-right: 1px solid var(--border);
    display: flex; flex-direction: column; justify-content: space-between; min-height: 124px;
  }
  .env-cell:last-child { border-right: none; }
  .env-lbl { font-size: 11.5px; color: var(--muted-fg); margin-bottom: 5px; display: flex; align-items: center; gap: 5px; }
  .env-val { font-size: 24px; font-weight: 700; letter-spacing: -0.02em; }
  .env-unit { font-size: 12px; font-weight: 500; color: var(--muted-fg); margin-left: 3px; }
  .spark { width: calc(100% + 28px); margin: 8px -14px 0; height: 42px; display: block; }

  .flag-card { display: flex; flex-direction: column; justify-content: space-between; }
  .flag-body { display: flex; align-items: center; gap: 14px; margin: 4px 0 10px; }
  .flag-svg { width: 42px; height: 42px; flex-shrink: 0; }

  /* Nodes Row */
  .nodes-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; }
  .node-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
  .node-id { display: flex; align-items: center; gap: 7px; font-weight: 600; font-size: 13.5px; }
  .tag { font-size: 10.5px; padding: 2px 7px; border-radius: 6px; border: 1px solid var(--border); color: var(--muted-fg); background: var(--surface); }
  .node-mid { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 14px; }
  .cls-lbl { display: flex; align-items: center; gap: 8px; font-size: 18px; font-weight: 600; }
  .cls-sq { width: 11px; height: 11px; border-radius: 3px; }
  .node-bot { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; padding-top: 10px; border-top: 1px solid var(--border); }
  .nb-lbl { font-size: 11px; color: var(--muted-fg); }
  .nb-val { font-size: 13px; font-weight: 600; margin-top: 2px; }

  /* Bottom 3-column Row */
  .bot-grid { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr) minmax(0, 1fr); gap: 14px; }
  .chart-svg { width: 100%; height: 118px; display: block; }
  .timeline-bar { height: 10px; border-radius: 5px; background: var(--ambient); overflow: hidden; display: flex; margin: 10px 0 8px; }
  .legend { display: flex; flex-wrap: wrap; gap: 12px; font-size: 11.5px; color: var(--muted-fg); margin-top: 6px; }
  .leg-i { display: inline-flex; align-items: center; gap: 5px; }
  .leg-dot { width: 8px; height: 8px; border-radius: 3px; }

  .evt-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 8px 0; border-bottom: 1px solid var(--border); }
  .evt-item:last-child { border-bottom: none; }
  .pkt-row {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    padding: 5px 0; border-bottom: 1px solid var(--border); font-size: 11.5px;
  }
  .pkt-row:last-child { border-bottom: none; }

  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th, td { text-align: left; padding: 9px 8px; border-bottom: 1px solid var(--border); }
  th { font-size: 11px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted-fg); font-weight: 600; }
  .empty { color: var(--muted-fg); font-size: 12px; padding: 18px 0; text-align: center; }

  @media (max-width: 1024px) {
    .pipe-grid { grid-template-columns: 1fr; gap: 8px; }
    .pipe-conn { display: none; }
    .env-row, .bot-grid { grid-template-columns: 1fr; }
    .env-strip { grid-template-columns: repeat(2, 1fr); }
  }
  @media (max-width: 720px) {
    body { flex-direction: column; }
    aside { width: 100%; border-right: none; border-bottom: 1px solid var(--sidebar-border); padding: 10px 14px; }
    .privacy-box, .side-foot, .nav-lbl { display: none; }
    nav { display: flex; gap: 4px; overflow-x: auto; }
  }
</style>
</head>
<body>
  <!-- Sidebar -->
  <aside>
    <div>
      <div class="brand">
        <div class="logo">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
        </div>
        <div>
          <div class="brand-title">SleepGuardian</div>
          <div class="brand-sub">Team G31 · ESP32-S3 gateway</div>
        </div>
      </div>
      <div class="nav-lbl">Monitor</div>
      <nav>
        <div class="nav-item active" data-view="overview" onclick="setView('overview')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
            Overview
          </span>
        </div>
        <div class="nav-item" data-view="environment" onclick="setView('environment')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>
            Environment
          </span>
        </div>
        <div class="nav-item" data-view="events" onclick="setView('events')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
            Alerts &amp; events
          </span>
          <span id="nav-alert-cnt" class="nav-badge">0</span>
        </div>
        <div class="nav-item" data-view="devices" onclick="setView('devices')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/></svg>
            Devices &amp; delivery
          </span>
        </div>
        <div class="nav-item" data-view="health" onclick="setView('health')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
            Healthcheck
          </span>
          <span id="nav-hc-badge" class="nav-badge show" style="background:color-mix(in srgb, var(--good) 18%, transparent);color:var(--good)">--</span>
        </div>
        <div class="nav-item" data-view="model3d" onclick="setView('model3d')">
          <span class="nav-left">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2 2 7l10 5 10-5-10-5z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/></svg>
            3D Room &amp; Flow
          </span>
        </div>
      </nav>
    </div>

    <div>
      <div class="privacy-box">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--good)" stroke-width="2" style="flex-shrink:0;margin-top:1px"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
        <div>Raw audio never leaves the node. Only class labels, confidence and RMS level are stored. Not a medical device.</div>
      </div>
      <div class="side-foot">
        <span>ESP32-S3 Gateway · source: live</span>
      </div>
    </div>
  </aside>

  <!-- Main -->
  <div class="main">
    <header>
      <div class="crumb">
        <span>Room 1</span><span>/</span><strong id="page-title">Room overview</strong>
      </div>
      <div class="hdr-right">
        <span class="pill"><span id="live-dot" class="dot pulse"></span><span id="live-clock" class="mono tabular">Live --:--:--</span></span>
        <button onclick="document.documentElement.classList.toggle('dark')" title="Toggle light / dark theme">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
          Theme
        </button>
      </div>
    </header>

    <div class="content">
      <!-- OVERVIEW TAB -->
      <div id="view-overview" class="view active">
        <!-- Data Pipeline -->
        <div class="card">
          <div class="card-hdr">
            <div class="card-title">Data pipeline</div>
            <div style="display:flex;gap:6px;flex-wrap:wrap">
              <span class="pill">Dual ESP32-S3</span>
              <span id="pipe-health" class="pill good">All stages healthy</span>
            </div>
          </div>
          <div class="pipe-grid">
            <div class="pipe-box">
              <div class="pipe-top">
                <div class="pipe-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/></svg></div>
                <div>
                  <div class="pipe-name">Sensor nodes <span id="d-nodes" class="dot"></span></div>
                  <div class="pipe-sub">On-MCU AI · SoftAP MQTT</div>
                </div>
              </div>
              <div class="pipe-stats">
                <div><div class="st-lbl">Online</div><div id="p-online" class="st-val tabular">0/0</div></div>
                <div><div class="st-lbl">ACK p50</div><div id="p-ackms" class="st-val tabular">-- ms</div></div>
              </div>
            </div>
            <div class="pipe-conn"><div class="flow-dot"></div></div>

            <div class="pipe-box">
              <div class="pipe-top">
                <div class="pipe-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg></div>
                <div>
                  <div class="pipe-name">ESP32-S3 gateway <span class="dot"></span></div>
                  <div class="pipe-sub">QoS 1 → dedup → LittleFS → ACK</div>
                </div>
              </div>
              <div class="pipe-stats">
                <div><div class="st-lbl">RX</div><div id="p-rx" class="st-val tabular">0</div></div>
                <div><div class="st-lbl">Commit</div><div id="p-com" class="st-val tabular">0</div></div>
                <div><div class="st-lbl">Dup</div><div id="p-dup" class="st-val tabular">0</div></div>
                <div><div class="st-lbl">ACK</div><div id="p-ack" class="st-val tabular">0</div></div>
              </div>
            </div>
            <div class="pipe-conn"><div class="flow-dot"></div></div>

            <div class="pipe-box">
              <div class="pipe-top">
                <div class="pipe-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/></svg></div>
                <div>
                  <div class="pipe-name">Cloud <span id="d-cloud" class="dot"></span></div>
                  <div class="pipe-sub">ThingSpeak TLS · Discord</div>
                </div>
              </div>
              <div class="pipe-stats">
                <div><div class="st-lbl">TS Sent</div><div id="p-ts" class="st-val tabular">0</div></div>
                <div><div class="st-lbl">Queued</div><div id="p-q" class="st-val tabular">0</div></div>
                <div><div class="st-lbl">Alerts</div><div id="p-al" class="st-val tabular">0</div></div>
              </div>
            </div>
            <div class="pipe-conn"><div class="flow-dot"></div></div>

            <div class="pipe-box">
              <div class="pipe-top">
                <div class="pipe-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg></div>
                <div>
                  <div class="pipe-name">Dashboard <span class="dot"></span></div>
                  <div class="pipe-sub">Embedded HTTP :80</div>
                </div>
              </div>
              <div class="pipe-stats">
                <div><div class="st-lbl">Poll</div><div class="st-val tabular">1.5 s</div></div>
                <div><div class="st-lbl">Open</div><div id="p-open" class="st-val tabular">0</div></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Environment Strip + SG90 Flag Card -->
        <div class="env-row">
          <div class="env-strip">
            <div class="env-cell">
              <div><div class="env-lbl">eCO₂</div><div class="env-val tabular"><span id="e-co2">--</span><span class="env-unit">ppm</span></div></div>
              <svg id="sp-co2" class="spark" viewBox="0 0 120 42" preserveAspectRatio="none"></svg>
            </div>
            <div class="env-cell">
              <div><div class="env-lbl">Temperature</div><div class="env-val tabular"><span id="e-temp">--</span><span class="env-unit">°C</span></div></div>
              <svg id="sp-temp" class="spark" viewBox="0 0 120 42" preserveAspectRatio="none"></svg>
            </div>
            <div class="env-cell">
              <div><div class="env-lbl">Humidity</div><div class="env-val tabular"><span id="e-rh">--</span><span class="env-unit">%</span></div></div>
              <svg id="sp-rh" class="spark" viewBox="0 0 120 42" preserveAspectRatio="none"></svg>
            </div>
            <div class="env-cell">
              <div><div class="env-lbl">Light</div><div class="env-val tabular"><span id="e-lux">--</span><span class="env-unit">lux</span></div></div>
              <svg id="sp-lux" class="spark" viewBox="0 0 120 42" preserveAspectRatio="none"></svg>
            </div>
            <div class="env-cell">
              <div><div class="env-lbl">TVOC</div><div class="env-val tabular"><span id="e-tvoc">--</span><span class="env-unit">ppb</span></div></div>
              <svg id="sp-tvoc" class="spark" viewBox="0 0 120 42" preserveAspectRatio="none"></svg>
            </div>
          </div>

          <div class="card flag-card">
            <div class="card-hdr" style="margin-bottom:6px">
              <div class="card-title" style="font-size:12.5px;color:var(--muted-fg);font-weight:500">Flag servo · SG90</div>
              <span id="flag-pill" class="pill good">Down</span>
            </div>
            <div class="flag-body">
              <svg class="flag-svg" viewBox="0 0 42 42" fill="none">
                <line x1="11" y1="7" x2="11" y2="36" stroke="var(--muted-fg)" stroke-width="2.5" stroke-linecap="round"/>
                <path id="flag-cloth" d="M12 9 H31 L27 16 L31 23 H12 Z" fill="var(--muted)" stroke="var(--border)" stroke-width="1.2"/>
              </svg>
              <div style="min-width:0">
                <div id="flag-reason" style="font-weight:600;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Room OK</div>
                <div id="flag-angle" class="brand-sub tabular">0° · resting</div>
              </div>
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap">
              <button class="primary" style="flex:1;justify-content:center" onclick="ackLatest()">Acknowledge</button>
              <button onclick="postFlag('up')" title="Raise flag 70°">Up</button>
              <button onclick="postFlag('down')" title="Lower flag 0°">Down</button>
            </div>
          </div>
        </div>

        <!-- Sensor Nodes -->
        <div id="nodes-grid" class="nodes-grid"></div>

        <!-- Bottom 3-Col: Audio Timeline + Events + Live Packets -->
        <div class="bot-grid">
          <div class="card">
            <div class="card-hdr">
              <div class="card-title">Recent audio &amp; sound classes</div>
              <span id="chart-sub" class="brand-sub mono"></span>
            </div>
            <svg id="main-chart" class="chart-svg" viewBox="0 0 460 118" preserveAspectRatio="none"></svg>
            <div id="cls-strip" class="timeline-bar"></div>
            <div class="legend">
              <span class="leg-i"><span class="leg-dot" style="background:var(--snore)"></span>Snore</span>
              <span class="leg-i"><span class="leg-dot" style="background:var(--talk)"></span>Talking / alarm</span>
              <span class="leg-i"><span class="leg-dot" style="background:var(--ambient)"></span>Ambient</span>
            </div>
          </div>

          <div class="card">
            <div class="card-hdr">
              <div class="card-title">Events</div>
              <a href="javascript:void(0)" onclick="setView('events')" style="font-size:12px;color:var(--primary);text-decoration:none">View all</a>
            </div>
            <div id="evt-mini"><div class="empty">No events yet</div></div>
          </div>

          <div class="card">
            <div class="card-hdr">
              <div class="card-title">Live packets <span class="dot pulse"></span></div>
              <span class="brand-sub mono">QoS 1</span>
            </div>
            <div id="pkt-list"><div class="empty">Waiting for packets...</div></div>
          </div>
        </div>
      </div>

      <!-- ENVIRONMENT TAB -->
      <div id="view-environment" class="view">
        <div class="card">
          <div class="card-hdr"><div class="card-title">Gateway I²C Environment Sensors (GPIO8 SDA / GPIO9 SCL)</div></div>
          <p class="brand-sub" style="margin-bottom:12px">Polled every 5 s by Gateway ESP32-S3 #2 (ENS160 + AHT21 + BH1750) and uploaded to ThingSpeak MQTT TLS (:8883) every 20 s.</p>
          <div id="env-table-wrap" style="overflow-x:auto"></div>
        </div>
      </div>

      <!-- EVENTS TAB -->
      <div id="view-events" class="view">
        <div class="card">
          <div class="card-hdr">
            <div class="card-title">Alerts &amp; Events (LittleFS Persisted)</div>
            <button onclick="testNotify()">Send Test Discord Alert</button>
          </div>
          <div style="overflow-x:auto">
            <table>
              <thead><tr><th>Time</th><th>Node</th><th>Class</th><th>Detail</th><th>Servo</th><th>Status</th><th></th></tr></thead>
              <tbody id="evt-full"><tr><td colspan="7" class="empty">No events yet</td></tr></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- DEVICES & DELIVERY TAB -->
      <div id="view-devices" class="view">
        <div class="card">
          <div class="card-hdr">
            <div class="card-title">Gateway Hardware &amp; E4 Delivery Metrics</div>
            <div style="display:flex;gap:6px">
              <button onclick="postFlag('up')">Test Flag 70°</button>
              <button onclick="postFlag('down')">Reset Flag 0°</button>
              <button onclick="fetch('/api/buzzer',{method:'POST'})">Test Buzzer</button>
              <button onclick="testNotify()">Test Alert</button>
            </div>
          </div>
          <div id="hw-chips" style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px"></div>
          <div id="node-hw-chips" style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px"></div>
          <div style="overflow-x:auto">
            <table>
              <thead><tr><th>Node</th><th>Status</th><th>Seq</th><th>RX</th><th>Dups</th><th>Gaps</th><th>ACK p50 / p95</th><th>RSSI</th></tr></thead>
              <tbody id="dev-table"><tr><td colspan="8" class="empty">No nodes connected yet</td></tr></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- HEALTHCHECK TAB (EVERY BOX -> EVERY MODULE) -->
      <div id="view-health" class="view">
        <div class="nodes-grid">
          <div class="card">
            <div class="node-top">
              <div class="node-id"><span class="dot" style="background:var(--node1)"></span>Box 1 · Sensor Node <span class="tag">ESP32-S3 #1</span></div>
              <span id="hc-b1-pill" class="pill">--</span>
            </div>
            <div class="brand-sub" id="hc-b1-sub">Bedside sensing · On-MCU AI · I²C GPIO2/1 · I²S GPIO6/4/5</div>
          </div>
          <div class="card">
            <div class="node-top">
              <div class="node-id"><span class="dot" style="background:var(--primary)"></span>Box 2 · Standalone Gateway <span class="tag">ESP32-S3 #2</span></div>
              <span id="hc-b2-pill" class="pill">--</span>
            </div>
            <div class="brand-sub" id="hc-b2-sub">Embedded MQTT :1883 · HTTP :80 · I²C GPIO8/9 · TLS Cloud</div>
          </div>
        </div>

        <div class="card">
          <div class="card-hdr">
            <div class="card-title">Box 1 · Sensor Node Modules (ESP32-S3 #1)</div>
            <span id="hc-b1-meta" class="brand-sub mono"></span>
          </div>
          <div style="overflow-x:auto">
            <table>
              <thead><tr><th>Module</th><th>Role</th><th>Bus / Pin / Addr</th><th>Status</th><th>Live Reading / Detail</th></tr></thead>
              <tbody id="hc-b1-body"><tr><td colspan="5" class="empty">Waiting for Sensor Node...</td></tr></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-hdr">
            <div class="card-title">Box 2 · Gateway Modules &amp; Services (ESP32-S3 #2)</div>
            <span id="hc-b2-meta" class="brand-sub mono"></span>
          </div>
          <div style="overflow-x:auto">
            <table>
              <thead><tr><th>Module / Service</th><th>Role</th><th>Bus / Pin / Port</th><th>Status</th><th>Live Reading / Detail</th></tr></thead>
              <tbody id="hc-b2-body"><tr><td colspan="5" class="empty">Loading Gateway diagnostics...</td></tr></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- 3D MODEL TAB -->
      <div id="view-model3d" class="view">
        <div class="card" style="padding:10px">
          <div class="card-hdr" style="margin-bottom:8px;padding:0 4px">
            <div class="card-title">Interactive 3D Room, Hardware &amp; Data Flow</div>
            <a href="/3d" target="_blank" style="font-size:12px;color:var(--primary);text-decoration:none">Open full screen ↗</a>
          </div>
          <iframe id="frame-3d" data-src="/3d" style="width:100%;height:74vh;min-height:540px;border:1px solid var(--border);border-radius:10px;background:var(--surface)"></iframe>
        </div>
      </div>
    </div>
  </div>

<script>
let lastEvents = [];
const TITLES = { overview: "Room overview", environment: "Environment", events: "Alerts & events", devices: "Devices & delivery", health: "Healthcheck (Box → Module)", model3d: "3D Room & Flow" };

function setView(v) {
  document.querySelectorAll(".view").forEach(el => el.classList.toggle("active", el.id === "view-" + v));
  document.querySelectorAll(".nav-item").forEach(el => el.classList.toggle("active", el.dataset.view === v));
  document.getElementById("page-title").textContent = TITLES[v] || "Room overview";
  if (v === "model3d") {
    const f = document.getElementById("frame-3d");
    if (f && !f.src) f.src = f.dataset.src;
  }
}

const fmt = (v, d=1) => (v === null || v === undefined || Number.isNaN(v)) ? "--" : Number(v).toFixed(d);
const fmtTime = ms => (!ms || ms < 1e11) ? "uptime" : new Date(ms).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit",second:"2-digit"});

async function postFlag(action) {
  await fetch("/api/flag", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({action})});
  refresh();
}
async function ackEvent(id) {
  await fetch("/api/events/" + encodeURIComponent(id) + "/ack", {method:"POST"});
  refresh();
}
async function ackLatest() {
  const open = lastEvents.find(e => e.type === "sound_alert" && !e.acked_at);
  if (open) await ackEvent(open.id); else await postFlag("down");
}
async function testNotify() {
  const r = await fetch("/api/notify/test", {method:"POST"});
  const j = await r.json();
  alert(j.ok ? "Test alert queued to Discord!" : ("Error: " + (j.error || "Discord not configured")));
}

function drawSpark(id, vals, color) {
  const svg = document.getElementById(id);
  const pts = vals.filter(v => v !== null && v !== undefined && !Number.isNaN(v));
  if (pts.length < 2) { svg.innerHTML = ""; return; }
  const mn = Math.min(...pts), mx = Math.max(...pts), span = (mx - mn) || 1;
  const W = 120, H = 42;
  const c = pts.map((v, i) => [((i/(pts.length-1))*W).toFixed(1), (H - 4 - ((v-mn)/span)*(H-12)).toFixed(1)]);
  const line = c.map(p => p.join(",")).join(" ");
  svg.innerHTML = `<polygon points="0,${H} ${line} ${W},${H}" fill="${color}" opacity=".14"/><polyline points="${line}" fill="none" stroke="${color}" stroke-width="1.6"/>`;
}

function drawMainChart(tel) {
  const svg = document.getElementById("main-chart");
  const strip = document.getElementById("cls-strip");
  const pts = (tel || []).slice(-60);
  if (pts.length < 2) {
    svg.innerHTML = '<text x="230" y="64" text-anchor="middle" fill="var(--muted-fg)" font-size="12">Waiting for audio telemetry...</text>';
    strip.innerHTML = "";
    return;
  }
  const W = 460, H = 118, pad = 10, minY = -65, maxY = 0;
  const coords = pts.map((p, i) => {
    const x = pad + (i / (pts.length - 1)) * (W - 2 * pad);
    const v = Math.max(minY, Math.min(maxY, p.rms_dbfs ?? -60));
    const y = H - pad - ((v - minY) / (maxY - minY)) * (H - 2 * pad);
    return [x.toFixed(1), y.toFixed(1)];
  });
  const line = coords.map(c => c.join(",")).join(" ");
  const last = pts[pts.length - 1];
  document.getElementById("chart-sub").textContent = `${last.node_id} · ${fmt(last.rms_dbfs,1)} dBFS`;
  svg.innerHTML =
    `<line x1="${pad}" y1="30" x2="${W-pad}" y2="30" stroke="var(--grid)" stroke-width="1"/>` +
    `<line x1="${pad}" y1="70" x2="${W-pad}" y2="70" stroke="var(--grid)" stroke-width="1"/>` +
    `<polygon points="${pad},${H-pad} ${line} ${W-pad},${H-pad}" fill="var(--node1)" opacity=".18"/>` +
    `<polyline points="${line}" fill="none" stroke="var(--node1)" stroke-width="2"/>`;
  strip.innerHTML = pts.map(p => {
    const col = p.label === "talking_alarm" ? "var(--talk)" : (p.label === "snore" ? "var(--snore)" : "var(--ambient)");
    return `<div style="flex:1;background:${col}"></div>`;
  }).join("");
}

let polling = false;
async function refresh() {
  if (polling) return;
  polling = true;
  try {
    const r = await fetch("/api/dashboard", { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const st = await r.json();

    document.getElementById("live-dot").className = "dot pulse";
    document.getElementById("live-clock").textContent = "Live " + new Date().toLocaleTimeString([], {hour:"2-digit",minute:"2-digit",second:"2-digit"});

    const nodes = st.nodes || [];
    const online = nodes.filter(n => n.status === "online");
    const pipe = st.pipeline || {};
    const cl = st.cloud || {};
    const flag = st.flag || {};

    document.getElementById("p-online").textContent = `${online.length}/${nodes.length}`;
    document.getElementById("p-ackms").textContent = nodes[0]?.ack_latency_p50_ms != null ? `${fmt(nodes[0].ack_latency_p50_ms,1)} ms` : "-- ms";
    document.getElementById("p-rx").textContent = pipe.rx ?? 0;
    document.getElementById("p-com").textContent = pipe.committed ?? 0;
    document.getElementById("p-dup").textContent = pipe.duplicates ?? 0;
    document.getElementById("p-ack").textContent = pipe.acks ?? 0;
    document.getElementById("p-ts").textContent = cl.ts_sent ?? 0;
    document.getElementById("p-q").textContent = cl.queue_depth ?? 0;
    document.getElementById("p-al").textContent = cl.notify_sent ?? 0;
    document.getElementById("p-open").textContent = st.open_alerts ?? 0;
    document.getElementById("d-cloud").className = "dot" + (cl.connected || cl.ts_sent > 0 ? "" : " off");
    document.getElementById("d-nodes").className = "dot" + (online.length ? "" : " off");

    const nb = document.getElementById("nav-alert-cnt");
    nb.textContent = st.open_alerts ?? 0;
    nb.className = "nav-badge" + ((st.open_alerts ?? 0) > 0 ? " show" : "");

    const env = st.env || {};
    document.getElementById("e-co2").textContent  = env.co2_ppm ?? "--";
    document.getElementById("e-temp").textContent = fmt(env.temp_c, 1);
    document.getElementById("e-rh").textContent   = fmt(env.rh_pct, 0);
    document.getElementById("e-lux").textContent  = fmt(env.lux, 0);
    document.getElementById("e-tvoc").textContent = env.tvoc_ppb ?? "--";

    const eh = st.env_history || [];
    drawSpark("sp-co2",  eh.map(x => x.co2_ppm),  "var(--node1)");
    drawSpark("sp-temp", eh.map(x => x.temp_c),   "var(--node1)");
    drawSpark("sp-rh",   eh.map(x => x.rh_pct),   "var(--node1)");
    drawSpark("sp-lux",  eh.map(x => x.lux),      "var(--node1)");
    drawSpark("sp-tvoc", eh.map(x => x.tvoc_ppb), "var(--node1)");

    const raised = flag.state === "raised";
    const fp = document.getElementById("flag-pill");
    fp.textContent = raised ? "Raised" : "Down";
    fp.className = "pill " + (raised ? "warn" : "good");
    document.getElementById("flag-cloth").setAttribute("fill", raised ? "#d95926" : "var(--muted)");
    document.getElementById("flag-reason").textContent = flag.reason || (raised ? "Sound event (AI)" : "Room OK");
    document.getElementById("flag-angle").textContent = `${flag.angle ?? 0}° · ${raised ? "alert active" : "resting"}`;

    const cols = ["var(--node1)", "var(--node2)", "var(--node3)"];
    document.getElementById("nodes-grid").innerHTML = nodes.length === 0
      ? '<div class="card"><div class="empty">Waiting for Sensor Node telemetry...</div></div>'
      : nodes.map((n, i) => {
          const conf = Math.round(Math.max(n.p_snore||0, n.p_talking_alarm||0, n.p_ambient||0) * 100);
          const lbl = n.muted ? "Muted" : (n.label === "talking_alarm" ? "Talking / alarm" : (n.label === "snore" ? "Snore" : "Ambient"));
          const sqCol = n.muted ? "var(--crit)" : (n.label === "talking_alarm" ? "var(--talk)" : (n.label === "snore" ? "var(--snore)" : "var(--ambient)"));
          const rx = n.packets_received || 0, gaps = n.seq_gaps || 0;
          const deliv = (rx + gaps) > 0 ? ((rx / (rx + gaps)) * 100).toFixed(1) + "%" : "100%";
          return `<div class="card">
            <div class="node-top">
              <div class="node-id"><span class="dot" style="background:${cols[i%3]}"></span>${n.node_id} <span class="tag">${n.node_id.includes("sim")?"Simulated":"Physical"}</span></div>
              <span class="pill ${n.status==="online"?"good":"warn"}">${n.status}</span>
            </div>
            <div class="node-mid">
              <div class="cls-lbl"><span class="cls-sq" style="background:${sqCol}"></span>${lbl} <span class="brand-sub tabular">${conf}%</span></div>
              <div style="text-align:right"><div class="mono tabular">seq ${n.seq}</div><div class="brand-sub">RSSI ${n.rssi_dbm ?? "--"} dBm</div></div>
            </div>
            <div class="node-bot">
              <div><div class="nb-lbl">Level</div><div class="nb-val tabular">${fmt(n.rms_dbfs,1)} dB</div></div>
              <div><div class="nb-lbl">Motion</div><div class="nb-val tabular">${n.motion_count}/s</div></div>
              <div><div class="nb-lbl">Delivery</div><div class="nb-val tabular">${deliv}</div></div>
              <div><div class="nb-lbl">Backlog</div><div class="nb-val tabular">${n.backlog ?? 0}/600</div></div>
            </div>
          </div>`;
        }).join("");

    const tel = st.telemetry || [];
    drawMainChart(tel);

    document.getElementById("pkt-list").innerHTML = tel.length === 0
      ? '<div class="empty">Waiting for packets...</div>'
      : tel.slice(-7).reverse().map(t => `<div class="pkt-row mono tabular">
            <strong>${t.node_id.replace("node-","N")}</strong>
            <span style="color:var(--muted-fg)">#${t.seq}</span>
            <span>${t.label}</span>
            <span style="color:var(--muted-fg)">${fmt(t.rms_dbfs,0)}dB</span>
            <span style="color:var(--muted-fg)">${fmtTime(t.t)}</span>
          </div>`).join("");

    lastEvents = st.events || [];
    document.getElementById("evt-mini").innerHTML = lastEvents.length === 0
      ? '<div class="empty">No events yet</div>'
      : lastEvents.slice(0, 4).map(e => {
          const isAl = e.type === "sound_alert";
          return `<div class="evt-item">
            <div>
              <div style="display:flex;align-items:center;gap:6px;font-weight:600">
                <span class="leg-dot" style="background:${isAl?"var(--talk)":"var(--snore)"}"></span>
                ${isAl ? "Talking / alarm" : "Snore"}
                <span class="tag mono">${(e.node_id||"").replace("node-","N")}</span>
              </div>
              <div class="brand-sub mono">${fmtTime(e.ts)} · ${isAl ? ("Discord: " + (e.notify_status || "queued")) : "marker"}</div>
            </div>
            <div class="mono tabular">${Math.round((e.confidence||0)*100)}%</div>
          </div>`;
        }).join("");

    document.getElementById("evt-full").innerHTML = lastEvents.length === 0
      ? '<tr><td colspan="7" class="empty">No events yet</td></tr>'
      : lastEvents.map(e => `<tr>
          <td class="mono">${fmtTime(e.ts)}</td>
          <td class="mono">${e.node_id || "--"}</td>
          <td><span class="pill ${e.type==="sound_alert"?"crit":"warn"}">${e.label}</span></td>
          <td>${e.detail || ""}</td>
          <td class="mono">${e.servo}</td>
          <td class="mono">${e.acked_at ? "acked" : (e.type==="sound_alert" ? ("OPEN · Discord " + (e.notify_status||"")) : "info")}</td>
          <td>${(e.type==="sound_alert" && !e.acked_at) ? `<button onclick="ackEvent('${e.id}')">Ack</button>` : ""}</td>
        </tr>`).join("");

    const hw = st.gateway_hw || {};
    document.getElementById("hw-chips").innerHTML = '<span class="brand-sub" style="align-self:center;margin-right:4px">Gateway #2:</span>' +
      Object.entries(hw).map(([k, v]) => {
        const ok = (v === "ok" || v === "direct_pwm");
        return `<span class="pill ${ok?"good":"warn"}">${k.toUpperCase()}: ${v}</span>`;
      }).join("");

    const n0hw = nodes[0]?.hw || null;
    document.getElementById("node-hw-chips").innerHTML = n0hw
      ? ('<span class="brand-sub" style="align-self:center;margin-right:4px">Node #1 (' + nodes[0].node_id + '):</span>' +
         Object.entries(n0hw).map(([k, v]) => {
           const cls = (v === "ok" || v === "ready") ? "good" : (v === "muted" ? "crit" : "warn");
           return `<span class="pill ${cls}">${k.toUpperCase()}: ${v}</span>`;
         }).join(""))
      : "";

    document.getElementById("dev-table").innerHTML = nodes.length === 0
      ? '<tr><td colspan="8" class="empty">No nodes connected yet</td></tr>'
      : nodes.map(n => `<tr class="mono tabular">
          <td><strong>${n.node_id}</strong></td>
          <td><span class="pill ${n.status==="online"?"good":"warn"}">${n.status}</span></td>
          <td>${n.seq}</td><td>${n.packets_received ?? 0}</td><td>${n.duplicates_dropped ?? 0}</td>
          <td>${n.seq_gaps ?? 0}</td><td>${fmt(n.ack_latency_p50_ms,1)} / ${fmt(n.ack_latency_p95_ms,1)} ms</td>
          <td>${n.rssi_dbm ?? "--"} dBm</td>
        </tr>`).join("");

    const hasAnyEnv = eh.some(r => r.temp_c != null || r.co2_ppm != null || r.lux != null);
    document.getElementById("env-table-wrap").innerHTML = !hasAnyEnv
      ? '<div class="empty">Gateway #2 is bare ESP32 right now — wire ENS160+AHT21 (0x53/0x38) &amp; BH1750 (0x23) to GPIO8 SDA / GPIO9 SCL to see live room readings.</div>'
      : `<table><thead><tr><th>Time</th><th>Temp °C</th><th>RH %</th><th>eCO₂ ppm</th><th>TVOC ppb</th><th>Lux</th></tr></thead><tbody>` +
        eh.slice(-15).reverse().map(r => `<tr class="mono tabular"><td>${fmtTime(r.t)}</td><td>${fmt(r.temp_c,1)}</td><td>${fmt(r.rh_pct,0)}</td><td>${r.co2_ppm??"--"}</td><td>${r.tvoc_ppb??"--"}</td><td>${fmt(r.lux,1)}</td></tr>`).join("") +
        `</tbody></table>`;

    // Render Healthcheck (Every Box -> Every Module)
    const stPill = (s) => {
      const ok = (s === "ok" || s === "online" || s === "working" || s === "live" || s === "direct_pwm");
      const warn = (s === "ready" || s === "standby" || s === "stale");
      const cls = ok ? "good" : (warn ? "warn" : "crit");
      return `<span class="pill ${cls}">${s}</span>`;
    };
    const n0 = nodes[0] || null;
    const nhw = n0?.hw || {};
    const b1Rows = [
      ["ESP32-S3 DevKitC-1", "Node MCU + 8 MB PSRAM", "Wi-Fi SoftAP → 192.168.4.1", n0 ? n0.status : "offline", n0 ? `fw ${n0.fw_version} · RSSI ${n0.rssi_dbm??"--"} dBm · heap ${n0.free_heap_kb??"--"} KB` : "Not connected"],
      ["INMP441 Digital Mic", "16 kHz I²S + On-MCU AI", "SCK=6 · WS=4 · SD=5 (Left)", n0 ? (nhw.inmp441 || "unknown") : "offline", n0 ? `${n0.label} · ${fmt(n0.rms_dbfs,1)} dBFS · model ${n0.model_version}` : "--"],
      ["MPU-6050 IMU", "3-Axis Bed Motion", "I²C 0x69 (SDA=2, SCL=1)", n0 ? (nhw.mpu6050 || "unknown") : "offline", n0 ? `motion ${n0.motion_count}/s · rms ${fmt(n0.motion_rms_g,3)} g` : "--"],
      ["MAX30102 PPG", "Optical HR / SpO₂", "I²C 0x57 (SDA=2, SCL=1)", n0 ? (nhw.max30102 || "unknown") : "offline", nhw.max30102 === "ok" ? "PartID 0x15 · active" : "Not detected"],
      ["DS3231 RTC", "Real-Time Clock", "I²C 0x68 (SDA=2, SCL=1)", n0 ? (nhw.ds3231 || "unknown") : "offline", nhw.ds3231 === "ok" ? "Synced via Gateway ACK" : "Not detected"],
      ["AT24C32 EEPROM", "On-module NV Storage", "I²C 0x56 (A0 bridged)", n0 ? (nhw.at24c32 || "unknown") : "offline", nhw.at24c32 === "ok" ? "Ready" : "Not detected"],
      ["HLK-LD2410C mmWave", "24 GHz Presence Radar", "UART1 RX=18 TX=21 · OUT=10", n0 ? (n0.presence ? "ok" : (nhw.mmwave || "ready")) : "offline", n0 ? `presence=${n0.presence?1:0} (requires 5V VCC)` : "--"],
      ["KY-004 Mute Key", "Privacy Mic Cutoff (E2)", "GPIO15 (FALLING ISR)", n0 ? (n0.muted ? "muted" : (nhw.ky004 || "ok")) : "offline", n0 ? (n0.muted ? "MUTED — I²S stopped" : "Unmuted · ISR armed") : "--"],
      ["KY-016 RGB LED", "Status Indicator", "GPIO11(R) · 12(G) · 13(B)", n0 ? (nhw.ky016 || "ok") : "offline", n0 ? (n0.muted ? "Solid Red" : "Active (LEDC 5 kHz)") : "--"],
    ];
    const b1Ok = b1Rows.filter(r => ["ok","online","ready"].includes(r[3])).length;
    document.getElementById("hc-b1-pill").textContent = `${b1Ok}/${b1Rows.length} healthy`;
    document.getElementById("hc-b1-pill").className = "pill " + (b1Ok >= 7 ? "good" : "warn");
    document.getElementById("hc-b1-meta").textContent = n0 ? `${n0.node_id} · seq ${n0.seq} · boot ${n0.boot_id}` : "offline";
    document.getElementById("hc-b1-body").innerHTML = b1Rows.map(r =>
      `<tr><td><strong>${r[0]}</strong></td><td>${r[1]}</td><td class="mono">${r[2]}</td><td>${stPill(r[3])}</td><td class="mono">${r[4]}</td></tr>`
    ).join("");

    const b2Rows = [
      ["ESP32-S3 DevKitC-1", "Gateway MCU + WIFI_AP_STA", `AP ${st.ap_ip||"192.168.4.1"} · STA ${st.sta_ip||"--"}`, "ok", `fw ${st.gw_fw_version||"3.0.0"} · up ${st.uptime_s||0}s · heap ${st.gw_free_heap_kb||"--"} KB`],
      ["PicoMQTT Broker", "Embedded MQTT QoS 1", "TCP :1883 (SoftAP)", "ok", `rx ${pipe.rx??0} · commit ${pipe.committed??0} · ack ${pipe.acks??0}`],
      ["ENS160 Air Quality", "eCO₂ / TVOC / AQI", "I²C 0x53 (SDA=8, SCL=9)", hw.ens160 || "unavailable", env.co2_ppm != null ? `eCO₂ ${env.co2_ppm} ppm · TVOC ${env.tvoc_ppb??"--"} ppb` : "Not wired to Board 2 yet"],
      ["AHT21 Temp / RH", "Room Climate", "I²C 0x38 (SDA=8, SCL=9)", hw.aht21 || "unavailable", env.temp_c != null ? `${fmt(env.temp_c,1)} °C · ${fmt(env.rh_pct,0)} %RH` : "Not wired to Board 2 yet"],
      ["BH1750 Light", "Ambient Illuminance", "I²C 0x23 (SDA=8, SCL=9)", hw.bh1750 || "unavailable", env.lux != null ? `${fmt(env.lux,1)} lux` : "Not wired to Board 2 yet"],
      ["SG90 Alert Flag", "Physical Actuator (M2)", "GPIO2 (LEDC 50 Hz PWM)", hw.sg90 || "ok", `state=${flag.state||"down"} (${flag.angle??0}°) · 600 ms PWM release`],
      ["Gateway RGB LED", "Status Indicator", "GPIO4(R) · 5(G) · 6(B)", hw.rgb_led || "ok", flag.state === "raised" ? "Alert Blink (Red/Amber)" : (st.sta_ip ? "Solid Green (Online)" : "Blue Pulse (SoftAP)")],
      ["Gateway Buzzer", "Audible Alert", "GPIO1 (LEDC 2.4 kHz)", hw.buzzer || "ok", "2× beep on alert · /api/buzzer"],
      ["LittleFS + PSRAM", "Local Persistence (E4)", `Flash + ${st.gw_psram_kb||8192} KB PSRAM`, "ok", `${lastEvents.length} events · outbox ${cl.queue_depth??0}`],
      ["ThingSpeak TLS", "Cloud Storage (M5 / E5)", "mqtt3.thingspeak.com:8883", (cl.connected || cl.ts_sent > 0) ? "live" : (cl.configured ? "standby" : "unavailable"), `CA-verified TLS · ${cl.ts_sent??0} snapshots sent`],
      ["Discord Bot API", "User Notifications (M6)", "discord.com:443 (HTTPS)", cl.notify_channel === "discord" ? "live" : "unavailable", `CA-verified HTTPS · ${cl.notify_sent??0} alerts sent`],
    ];
    const b2Ok = b2Rows.filter(r => ["ok","live","direct_pwm"].includes(r[3])).length;
    document.getElementById("hc-b2-pill").textContent = `${b2Ok}/${b2Rows.length} healthy`;
    document.getElementById("hc-b2-pill").className = "pill " + (b2Ok === b2Rows.length ? "good" : "warn");
    document.getElementById("hc-b2-meta").textContent = `STA ${st.sta_ip||"offline"} · AP ${st.ap_ip||"192.168.4.1"}`;
    document.getElementById("hc-b2-body").innerHTML = b2Rows.map(r =>
      `<tr><td><strong>${r[0]}</strong></td><td>${r[1]}</td><td class="mono">${r[2]}</td><td>${stPill(r[3])}</td><td class="mono">${r[4]}</td></tr>`
    ).join("");

    const totOk = b1Ok + b2Ok, totAll = b1Rows.length + b2Rows.length;
    document.getElementById("nav-hc-badge").textContent = `${totOk}/${totAll}`;
  } catch (err) {
    document.getElementById("live-dot").className = "dot off";
  } finally {
    polling = false;
  }
}

refresh();
setInterval(refresh, 1500);
</script>
</body>
</html>
)rawliteral";
