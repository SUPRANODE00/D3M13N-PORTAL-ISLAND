#!/usr/bin/env python3
import json,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
try:
 from module_core import default_config,validate,digest
except Exception:
 sys.path.insert(0,os.path.dirname(__file__)); from module_core import default_config,validate,digest
c=default_config(); print(json.dumps({"ok":validate(c)==[],"digest":digest(c),"intelligence_internet":"UNAVAILABLE","physical_telemetry":"UNAVAILABLE","external_actions_enabled":False,"host":"CoCalc Rescue Mao (local-only, network unavailable)"},indent=2))
