# TelemetryStateGuard

Erik Ivan Rivera DBA D3M13N 𖤐 CAPSULECRAFT — next module from the Gemini
improvisation summary (see `../GEMINI-IMPROVISATION-REQUEST.md`).

Honest-state guard for the Telemetry Bot, stdlib only, zero network calls:

- States: `UNAVAILABLE` → `CONFIGURED_NOT_VERIFIED` → `VERIFIED` → `LIVE`,
  plus `SIMULATED` / `CACHED` side states.
- Fail-closed transitions: no `UNAVAILABLE->LIVE`, `SIMULATED->LIVE`,
  `CACHED->LIVE`, or `CONFIGURED_NOT_VERIFIED->LIVE` (must verify first).
- `LIVE`/`VERIFIED` require Erik's own endpoint + `verified_at` +
  `verification_method`; physical telemetry also requires `consent=true`.
- Frames alone can never assert `LIVE`; forbidden keys (password/token/
  raw MAC/exact coordinates/…) are rejected anywhere in config or frame.
- `external_actions_enabled=false` always. No fake LIVE.

Files: `guard.py` (validator + transitions + `TelemetryStateGuard`),
`schema.json` (JSON Schema draft 2020-12), tests in
`../tests/test_telemetry_state_guard.py`.
