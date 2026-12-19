"""Intelligence Internet + Physical Telemetry Bot Module core.
Consent-gated, external_actions_enabled=False, no fake live.
Real ports UNAVAILABLE unless user enters own endpoint."""
import json, hashlib
EXTERNAL_ACTIONS_ENABLED=False
def default_config():
    return {"schema":"d3m13n.intelligence-internet.telemetry-bot/1.0","owner":"Erik Ivan Rivera","dba":"D3M13N 𖤐 CAPSULECRAFT","module":{"name":"Telemetry Bot","role":"own intelligence internet node + physical telemetry","consent_required":True,"external_actions_enabled":False},"intelligence_internet":{"nodes":[],"links":[],"endpoint":None,"state":"UNAVAILABLE"},"physical_telemetry":{"sensors":[],"endpoint":None,"state":"UNAVAILABLE","consent":False},"ports":{"http":None,"websocket":None,"mqtt":None,"serial":None,"ble":None,"state":"UNAVAILABLE"}}
def validate(c):
    errs=[]
    if c.get("module",{}).get("external_actions_enabled") is not False: errs.append("external_actions_enabled must be false")
    if not c.get("module",{}).get("consent_required"): errs.append("consent_required must be true")
    for sec in ("intelligence_internet","physical_telemetry"):
        s=c.get(sec,{})
        if s.get("state")=="LIVE" and not s.get("endpoint"): errs.append(f"{sec} LIVE without own endpoint")
    if c.get("physical_telemetry",{}).get("state")=="LIVE" and not c.get("physical_telemetry",{}).get("consent"): errs.append("telemetry LIVE without consent")
    return errs
def set_endpoint(c,sec,endpoint,consent=False):
    c=dict(c); import copy; c=copy.deepcopy(c)
    if not endpoint: c[sec]["endpoint"]=None; c[sec]["state"]="UNAVAILABLE"; return c
    if sec=="physical_telemetry" and not consent: raise ValueError("consent required")
    c[sec]["endpoint"]=endpoint; c[sec]["state"]="CONFIGURED_NOT_VERIFIED"
    if sec=="physical_telemetry": c[sec]["consent"]=True
    return c
def digest(c): return hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest()
