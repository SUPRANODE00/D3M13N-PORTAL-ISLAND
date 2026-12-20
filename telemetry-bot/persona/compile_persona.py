"""Compile D3M13N .pcl persona spec to JSON using stdlib only.
Does NOT run upstream PCL code (execution-risk check pending Erik approval).
Validates required fields + honest-state constraints, emits persona.json."""
import json, re, pathlib, sys
src = pathlib.Path(__file__).with_name("d3m13n-telemetry-bot.pcl").read_text()
def field(name):
    m = re.search(rf'{name}:\s*"([^"]+)"', src); return m.group(1) if m else None
persona = {"persona":"D3M13NTelemetryBot","name":field("name"),"description":field("description"),
 "upstream":"https://github.com/personamanagmentlayer/pcl","upstream_license":"Apache-2.0",
 "compiler":"local-stdlib (upstream PCL compiler NOT run — pending approval)",
 "external_actions_enabled":False,"human_approval_required":True,
 "telemetry_consent_required":True,"endpoint_state":"UNAVAILABLE",
 "constraints":["consent-gated telemetry","never fake LIVE","CONFIGURED_NOT_VERIFIED until verified","free only","no credentials in chat"]}
assert persona["name"] and "external_actions_enabled=false" in src and "UNAVAILABLE" in src
out = pathlib.Path(__file__).with_name("persona.json"); out.write_text(json.dumps(persona,indent=2))
print(json.dumps(persona,indent=2))
