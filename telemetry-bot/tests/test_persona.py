import json, pathlib, subprocess, sys
base=pathlib.Path(__file__).resolve().parent.parent/"persona"
def test_compile():
    subprocess.run([sys.executable,str(base/"compile_persona.py")],check=True,capture_output=True)
    d=json.loads((base/"persona.json").read_text())
    assert d["external_actions_enabled"] is False and d["endpoint_state"]=="UNAVAILABLE"
    assert d["upstream_license"]=="Apache-2.0"
def test_spec():
    s=(base/"d3m13n-telemetry-bot.pcl").read_text()
    assert "persona D3M13NTelemetryBot" in s and "consent" in s.lower()
