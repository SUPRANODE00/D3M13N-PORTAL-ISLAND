# D3M13N Telemetry Bot — Intelligence Internet Module Builder

Erik Ivan Rivera DBA D3M13N 𖤐 CAPSULECRAFT

Open `index.html` in any browser. Build your own intelligence internet + physical telemetry bot module, export JSON config.

## Honest states
- Ports/endpoints **UNAVAILABLE** unless you enter your own endpoint.
- Entering an endpoint = `CONFIGURED_NOT_VERIFIED`, never LIVE until a real connection is verified by you.
- Physical telemetry requires your consent checkbox.
- `external_actions_enabled=false` always in exported config. No fake live, no network calls from this page.

## Files
- `index.html` — builder UI
- `module_core.py` — validation core
- `telemetry_bot.py` — local bot skeleton (reads exported JSON, refuses external actions)
- `tests/test_module.py`
