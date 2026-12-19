import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from module_core import *
def test_default_unavailable():
 c=default_config(); assert c['ports']['state']=='UNAVAILABLE' and c['intelligence_internet']['state']=='UNAVAILABLE' and validate(c)==[]
def test_no_fake_live():
 c=default_config(); c['physical_telemetry']['state']='LIVE'; assert validate(c)
def test_consent_required():
 c=default_config()
 try: set_endpoint(c,'physical_telemetry','ws://127.0.0.1:4179',False); assert False
 except ValueError: pass
 c=set_endpoint(c,'physical_telemetry','ws://127.0.0.1:4179',True); assert c['physical_telemetry']['state']=='CONFIGURED_NOT_VERIFIED'
def test_external_false():
 c=default_config(); c['module']['external_actions_enabled']=True; assert validate(c)
def test_html_honest():
 h=open(os.path.join(os.path.dirname(__file__),'..','index.html')).read()
 assert 'UNAVAILABLE' in h and 'external_actions_enabled' in h and 'fetch(' not in h
