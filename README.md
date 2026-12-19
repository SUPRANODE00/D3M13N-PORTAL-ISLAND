# D3M13N Portal Island

3D virtual window plane for players and visitors: walk through the glowing
portal onto a floating island. Built for Erik Ivan Rivera, DBA
D3M13N 𖤐 CAPSULECRAFT. `external_actions_enabled=false`.

Real connections only, per Erik's 2026-12-19 directive: simulated visitors
and circuit state were removed entirely — anything not actually connected
reads **UNAVAILABLE**, and no fake visitors or module states are ever shown.

## Architecture

- **Front page (this folder)** → GitHub Pages. Single-file `index.html`,
  canvas 3D with custom projection, no libraries, no CDN, no external assets.
- **Real presence bridge (hybrid transport)** → transport state machine to
  the shared-display server (configurable endpoint input, default
  `http://127.0.0.1:8090/events`; Connect / Disconnect buttons). It tries
  SSE first (`GET /events`, events carry a monotonic `seq`); on error it
  closes the `EventSource` and falls back to a long-poll loop
  (`GET /poll?since=<lastSeq>` → `{ok, seq, events:[{seq, type, data}]}`,
  derived from the `/events` base). Reconnects use exponential backoff
  (1s doubling to a 30s cap, jittered), a heartbeat watchdog treats 40s
  with no event/heartbeat as stale (server heartbeat comments every 15s;
  `EventSource` does not expose comment frames, so the watchdog keys off
  received events) and reconnects via the fallback, and events are
  deduplicated by `lastSeq`. Status: **LIVE** while SSE is open,
  **DEGRADED** while the poll fallback is active or the watchdog is stale,
  **UNAVAILABLE** when both transports fail or when disconnected. Visitor
  avatars on the island are drawn only from actual `pointer` events
  (`{type:"pointer", x:0..1, y:0..1, label, from}` mapped onto the island,
  expiring after 30 s without a fresh event); the connected-client count
  comes from `presence` events, the chat count from `hello` history plus
  `chat` events, and typing/screen indicators from `typing` / `screen`
  events — the exact shapes emitted by `shared-display/server.py`. The
  server allows CORS for loopback origins only, so serve this page from a
  loopback origin (port 8092 below); a non-loopback origin (e.g. GitHub
  Pages) will be blocked by the browser and honestly read UNAVAILABLE.
  Port registry: 4179 person-node, 8080 GlassMac, 8090 Shared Display,
  8091 Motherboard, 8092 Portal.
- **Empowering circuit** → private operator-motherboard repository
  (default `SUPRANODE00/D3M13N-OPERATOR-MOTHERBOARD`), read live from the
  real GitHub API only. Erik pastes a fine-grained **read-only** token to
  read `motherboard.json` in-tab via `api.github.com`; the token lives in
  tab memory only — never stored, logged, or transmitted anywhere except
  `api.github.com` — and the Clear button wipes it. Module rows show the
  status fetched from `motherboard.json`, or **UNAVAILABLE** when there is
  no token, no connection, a module is absent from the file, or the read
  fails. Each module's Connect button is a real connection attempt (a fresh
  GitHub API read), not a state toggle.
- **CoCalc bridge** → continuity / GlassMac / shared-display live in the
  CoCalc project (Rescue Mao); the island HUD links to CoCalc projects and
  the planned subdomains muse / display / glassmac / cocalc
  .houstonsataniccouncil.com (PLANNED until DNS is configured).

## Controls

- **W / ↑** walk forward, **S / ↓** back, **A / D** strafe,
  **← / →** turn, mouse/touch drag to look.
- Touch buttons appear on coarse pointers.
- Walk through the window plane (z=0, centre) → flash + **ON ISLAND**;
  walk back through → **AT WINDOW**. Reset button returns to the window.
- Other figures are real visitors from the presence bridge only; with no
  LIVE/DEGRADED connection the island is empty and presence reads UNAVAILABLE.
- Accessibility: keyboard focus on stage, aria-live status, large-text
  toggle, reduced-motion respected, high-contrast palette support.

## Run locally

```sh
cd portal-island
python3 -m http.server 8092 --bind 127.0.0.1
# open http://127.0.0.1:8092
# presence: run the shared-display server (port 8090), then Connect.
# Server CORS allows loopback origins only; SSE first, /poll fallback.
```

## Publish steps (Erik-gated)

1. Create/choose the public Pages repository; copy `index.html` +
   `projective-objective.webp` to its root (or `/docs`).
2. Enable GitHub Pages from that branch/folder; verify the live URL.
3. Keep the motherboard repository **private**; issue Erik's fine-grained
   read-only token scoped to that repo only (Contents: read).
4. Optional: point a subdomain (e.g. display.houstonsataniccouncil.com)
   at Pages after DNS approval; update the PLANNED labels.

## Honest limits

- Presence and motherboard status are real (LIVE/DEGRADED) or UNAVAILABLE —
  never invented; DEGRADED means the poll fallback or a stale watchdog,
  with real events still the only source of avatars and counts.
- Presence needs the shared-display server reachable from a loopback
  origin (server CORS is loopback-only); otherwise it stays UNAVAILABLE
  by design.
- Private-repo read needs Erik's token each session (by design).
- Canvas 3D is an emulation scene, not a game engine or VR.
- The projective-objective image is a generated illustration.
