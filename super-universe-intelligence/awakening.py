"""Awakening protocol: UNAVAILABLE->CONFIGURED->VERIFIED->LIVE fail-closed.
by ERIK IVAN RIVERA AKA "S𖤐S" DBA "D3M13N 𖤐 CAPSULECRAFT" external_actions_enabled=False"""
import time
STATES=["UNAVAILABLE","CONFIGURED","VERIFIED","LIVE"]
class Awakening:
 def __init__(self): self.state="UNAVAILABLE"; self.consent=False; self.endpoint=None; self.last_heartbeat=None; self.verified_at=None; self.method=None
 def grant_consent(self,by="Erik"): self.consent=True; return self.snapshot()
 def revoke(self): self.consent=False; self.state="UNAVAILABLE"; self.last_heartbeat=None; return self.snapshot()
 def configure(self,endpoint):
  if not self.consent: raise PermissionError("consent required")
  if not endpoint or not str(endpoint).startswith(("http://127.0.0.1","https://","ws://127.0.0.1","wss://","ble://","serial://")): raise ValueError("own endpoint only")
  self.endpoint=endpoint; self.state="CONFIGURED"; return self.snapshot()
 def verify(self,method,proof_ok):
  if self.state!="CONFIGURED": raise RuntimeError("configure first")
  if not proof_ok: self.state="CONFIGURED"; return self.snapshot()
  self.method=method; self.verified_at=time.time(); self.state="VERIFIED"; return self.snapshot()
 def heartbeat(self,frame_ok,now=None):
  if self.state not in ("VERIFIED","LIVE"): raise RuntimeError("verify first")
  if not self.consent or not frame_ok: self.state="VERIFIED"; return self.snapshot()
  self.last_heartbeat=now or time.time(); self.state="LIVE"; return self.snapshot()
 def tick(self,now=None,max_age_s=10):
  now=now or time.time()
  if self.state=="LIVE" and (not self.last_heartbeat or now-self.last_heartbeat>max_age_s): self.state="VERIFIED"
  return self.snapshot()
 def snapshot(self): return {"state":self.state,"consent":self.consent,"endpoint_configured":bool(self.endpoint),"method":self.method,"external_actions_enabled":False}
BOOT=["1 consent gate (Erik tap)","2 configure own endpoint/sensor","3 verify handshake/proof","4 heartbeat fresh frames <10s","5 LIVE chip only then","6 stale/revoke -> VERIFIED/UNAVAILABLE"]
