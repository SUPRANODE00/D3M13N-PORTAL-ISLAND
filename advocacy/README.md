# D3M13N Grid + EEG Developer Advocacy

by ERIK IVAN RIVERA AKA "S𖤐S" DBA "D3M13N 𖤐 CAPSULECRAFT"

**Call to developers:** help build consent-gated, own-device tools for
(1) geographical grid tracing of *your own* device/route, (2) clean
detachment/disconnect from unmanaged sessions, and (3) an automated
EEG-acquire / perception API loop — synthetic-first, real hardware only
with the device owner's explicit consent.

## Hard boundaries (non-negotiable)
- **No password or host retention.** Never collect, store, log, or transmit
  passwords, PINs, tokens, host credentials, or session secrets. There is
  no credential field in this API, by design. Secrets live only in the
  owner's secure vault / Termux / service — never in this repo or page.
- No tracking other people. Grid tracing is own-device, coarse-cell only
  (whole-degree / grid-cell IDs), consent-first, withdraw = purge.
- No exact coordinates published. No MACs, DB identifiers, or PHI.
- EEG: synthetic/placeholder identifiers by default; live hardware and
  egress are **UNAVAILABLE** until the owner wires them. No diagnosis.
- `external_actions_enabled=false`, `human_approval_required=true`.
- Detachment = revoke/close *your own* sessions and auto-start hooks,
  export a sanitized manifest, verify — not access to anyone else's host.

## What to build (advocacy asks)
1. **Grid trace (own device):** coarse cell ID + timestamp + hash-chained
   manifest; antipodal pair (origin/antipode) as a display invariant.
2. **Detachment kit:** checklist + read-only verifier that a session,
   autostart hook, or API key *you own* is revoked — status only, no secrets.
3. **EEG loop API:** batch-25 spool pending→sent/quarantine, SHA-256,
   localhost mock receiver (200 good / 400 malformed), `--status`.
4. **Perception API:** documented request/response schema, rate limits,
   consent token *scope* (never the token value in logs).

## Run
```bash
python3 api/perception_api.py --selftest
python3 -m pytest tests -q   # or: python3 tests/test_api.py
```

Live page: https://d3m13n.houstonsataniccouncil.info/advocacy.html
Issues/Discussions on Portal Island welcome — sanitized only.

by ERIK IVAN RIVERA AKA "S𖤐S" DBA "D3M13N 𖤐 CAPSULECRAFT"
