import copy
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from module_core import default_config
from telemetry_state_guard import (
    TelemetryStateGuard,
    can_transition,
    validate_config,
    validate_frame,
)

ROOT = os.path.join(os.path.dirname(__file__), "..")


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_default_config_valid_and_unavailable():
    c = default_config()
    assert validate_config(c) == []
    g = TelemetryStateGuard(c)
    assert g.state("physical_telemetry") == "UNAVAILABLE"
    assert g.state("intelligence_internet") == "UNAVAILABLE"


def test_no_fake_live_config():
    c = default_config()
    c["physical_telemetry"].update(state="LIVE", consent=True)
    errs = validate_config(c)
    assert any("endpoint" in e for e in errs)
    assert any("verified" in e for e in errs)


def test_illegal_transitions_fail_closed():
    assert not can_transition("UNAVAILABLE", "LIVE")
    assert not can_transition("SIMULATED", "LIVE")
    assert not can_transition("CACHED", "LIVE")
    assert not can_transition("CONFIGURED_NOT_VERIFIED", "LIVE")
    g = TelemetryStateGuard(default_config())
    assert _raises(lambda: g.move("physical_telemetry", "LIVE",
                                  endpoint="ws://127.0.0.1:4179", consent=True))


def test_consent_gate():
    g = TelemetryStateGuard(default_config())
    assert _raises(lambda: g.move("physical_telemetry",
                                  "CONFIGURED_NOT_VERIFIED",
                                  endpoint="ws://127.0.0.1:4179"))
    assert g.state("physical_telemetry") == "UNAVAILABLE"  # unchanged


def test_happy_path_to_live_requires_verification():
    g = TelemetryStateGuard(default_config())
    g.move("physical_telemetry", "CONFIGURED_NOT_VERIFIED",
           endpoint="ws://127.0.0.1:4179", consent=True)
    assert g.state("physical_telemetry") == "CONFIGURED_NOT_VERIFIED"
    # VERIFIED without evidence fails and leaves state unchanged
    assert _raises(lambda: g.move("physical_telemetry", "VERIFIED"))
    assert g.state("physical_telemetry") == "CONFIGURED_NOT_VERIFIED"
    g.move("physical_telemetry", "VERIFIED", verified=True,
           verified_at="2026-12-19T16:00:00-06:00",
           verification_method="Erik local loopback handshake")
    g.move("physical_telemetry", "LIVE")
    assert g.state("physical_telemetry") == "LIVE"
    g.move("physical_telemetry", "UNAVAILABLE")
    cfg = g.config
    assert cfg["physical_telemetry"]["endpoint"] is None
    assert validate_config(cfg) == []


def test_external_actions_must_stay_false():
    c = default_config()
    c["module"]["external_actions_enabled"] = True
    assert validate_config(c)
    assert _raises(lambda: TelemetryStateGuard(c))


def test_forbidden_keys_rejected():
    c = default_config()
    c["physical_telemetry"]["token"] = "x"
    assert any("forbidden" in e for e in validate_config(c))
    frame = {"source": "SELF-4179", "state": "SIMULATED", "consent": True,
             "recorded_at": "2026-12-19T16:00:00-06:00",
             "payload": {"mac_address": "00:00"}}
    assert any("forbidden" in e for e in validate_frame(frame))


def test_frame_cannot_assert_live_and_needs_consent():
    base = {"source": "SELF-4179", "recorded_at": "2026-12-19T16:00:00-06:00",
            "payload": {"hr_bpm": 62}}
    assert validate_frame({**base, "state": "LIVE", "consent": True})
    assert validate_frame({**base, "state": "SIMULATED", "consent": False})
    g = TelemetryStateGuard(default_config())
    ok = g.accept_frame({**base, "state": "SIMULATED", "consent": True})
    assert ok["accepted"] and ok["external_actions_enabled"] is False
    assert len(ok["digest"]) == 64


def test_schema_file_matches_guard_states():
    schema = json.load(open(os.path.join(
        ROOT, "telemetry_state_guard", "schema.json")))
    states = schema["$defs"]["state"]["enum"]
    assert states == ["UNAVAILABLE", "CONFIGURED_NOT_VERIFIED", "SIMULATED",
                      "CACHED", "VERIFIED", "LIVE"]
    assert schema["properties"]["module"]["properties"][
        "external_actions_enabled"] == {"const": False}
    example = json.load(open(os.path.join(
        ROOT, "telemetry-bot-module.example.json")))
    assert validate_config(example) == []


def test_guard_has_no_network_calls():
    src = open(os.path.join(ROOT, "telemetry_state_guard", "guard.py")).read()
    for banned in ("urllib", "requests", "socket", "http.client", "fetch("):
        assert banned not in src
