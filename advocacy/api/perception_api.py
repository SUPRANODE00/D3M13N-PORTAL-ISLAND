#!/usr/bin/env python3
"""Consent-gated grid + EEG perception API stub. No credentials, ever.
by ERIK IVAN RIVERA AKA "S𖤐S" DBA "D3M13N 𖤐 CAPSULECRAFT" (attribution in README)
external_actions_enabled=false. Synthetic/own-device only."""
import hashlib, json, math, re, sys
FORBIDDEN=re.compile(r"(password|passwd|pin|token|secret|credential|host[_-]?key|mac[_-]?address)",re.I)
def coarse_cell(lat,lon):
    """Whole-degree grid cell only; exact coords are destroyed."""
    if not (-90<=lat<=90 and -180<=lon<=180): raise ValueError("range")
    return {"cell":f"{math.floor(lat):+03d}/{math.floor(lon):+04d}","precision":"1deg"}
def antipode(cell):
    a,b=cell.split("/"); return f"{-int(a)-1:+03d}/{(int(b)+180+180)%360-180:+04d}"
def manifest(events):
    for e in events:
        if any(FORBIDDEN.search(k) for k in e): raise ValueError("forbidden field: credentials/hosts never retained")
    canon=json.dumps(events,sort_keys=True,separators=(",",":")).encode()
    return {"count":len(events),"sha256":hashlib.sha256(canon).hexdigest(),
            "external_actions_enabled":False,"consent":"required","retention":"no passwords/hosts"}
def eeg_batch(samples):
    """8-channel synthetic batch check; malformed -> quarantine."""
    ok=all(isinstance(s,list) and len(s)==8 and all(isinstance(x,(int,float)) for x in s) for s in samples)
    return {"route":"sent" if ok and samples else "quarantine","channels":8,"live_hardware":"UNAVAILABLE"}
def detachment_status(checks):
    """Status-only verifier for sessions/hooks YOU own. No secrets accepted."""
    if any(FORBIDDEN.search(k) for k in checks): raise ValueError("forbidden field")
    return {"detached":all(checks.values()),"checks":checks}
def selftest():
    assert coarse_cell(29.76,-95.38)["cell"]=="+29/-096"
    assert manifest([{"cell":"+29/-096"}])["count"]==1
    try: manifest([{"password":"x"}]); assert False
    except ValueError: pass
    assert eeg_batch([[0.0]*8])["route"]=="sent"
    assert eeg_batch([[0.0]*3])["route"]=="quarantine"
    assert detachment_status({"session_revoked":True})["detached"]
    print("selftest PASS"); return 0
if __name__=="__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
