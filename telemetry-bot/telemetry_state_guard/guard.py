"""TelemetryStateGuard — honest-state guard for D3M13N Telemetry Bot.

Erik Ivan Rivera DBA D3M13N 𖤐 CAPSULECRAFT.
Free / stdlib only. Consent-gated. external_actions_enabled=false.
Never fake LIVE: LIVE requires Erik's own endpoint + consent + a recorded
verification (verified_at + verification_method). No network calls here;
this module only validates configs, frames, and state transitions.
"""
from __future__ import annotations

import copy
import hashlib
import json

EXTERNAL_ACTIONS_ENABLED = False

STATES = (
    "UNAVAILABLE",
    "CONFIGURED_NOT_VERIFIED",
    "SIMULATED",
    "CACHED",
    "VERIFIED",
    "LIVE",
)

# Allowed transitions. Notably absent (fail-closed):
# UNAVAILABLE->LIVE, SIMULATED->LIVE, CACHED->LIVE, CONFIGURED_NOT_VERIFIED->LIVE
# (must pass through VERIFIED first), anything->VERIFIED except CONFIGURED_NOT_VERIFIED.
ALLOWED_TRANSITIONS = {
    "UNAVAILABLE": {"UNAVAILABLE", "CONFIGURED_NOT_VERIFIED", "SIMULATED"},
    "CONFIGURED_NOT_VERIFIED": {
        "CONFIGURED_NOT_VERIFIED", "VERIFIED", "UNAVAILABLE", "SIMULATED",
    },
    "SIMULATED": {"SIMULATED", "UNAVAILABLE", "CONFIGURED_NOT_VERIFIED"},
    "CACHED": {"CACHED", "UNAVAILABLE", "CONFIGURED_NOT_VERIFIED"},
    "VERIFIED": {"VERIFIED", "LIVE", "UNAVAILABLE", "CACHED"},
    "LIVE": {"LIVE", "UNAVAILABLE", "CACHED"},
}

SECTIONS = ("intelligence_internet", "physical_telemetry")

# Keys that must never ride in a telemetry config/frame export.
FORBIDDEN_KEYS = {
    "password", "passwd", "token", "access_token", "api_key", "secret",
    "private_key", "mac_address", "raw_mac", "exact_latitude",
    "exact_longitude", "ssn", "date_of_birth",
}


def _forbidden_paths(obj, path=""):
    hits = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f"{path}.{key}" if path else str(key)
            if str(key).lower() in FORBIDDEN_KEYS:
                hits.append(here)
            hits.extend(_forbidden_paths(value, here))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            hits.extend(_forbidden_paths(value, f"{path}[{i}]"))
    return hits


def validate_section(name, section):
    """Return list of error strings for one section dict (empty = valid)."""
    errs = []
    if not isinstance(section, dict):
        return [f"{name} must be an object"]
    state = section.get("state")
    if state not in STATES:
        errs.append(f"{name}.state must be one of {list(STATES)}")
        return errs
    endpoint = section.get("endpoint")
    consent = section.get("consent") is True
    verified = section.get("verified") is True

    if name == "physical_telemetry" and state != "UNAVAILABLE" and not consent:
        errs.append("physical_telemetry non-UNAVAILABLE requires consent=true")
    if state == "UNAVAILABLE" and endpoint:
        errs.append(f"{name} UNAVAILABLE must not carry an endpoint")
    if state in ("CONFIGURED_NOT_VERIFIED", "VERIFIED", "LIVE") and not endpoint:
        errs.append(f"{name} {state} requires Erik's own endpoint")
    if state == "CONFIGURED_NOT_VERIFIED" and verified:
        errs.append(f"{name} CONFIGURED_NOT_VERIFIED must not claim verified=true")
    if state in ("VERIFIED", "LIVE"):
        if not verified:
            errs.append(f"{name} {state} requires verified=true")
        if not section.get("verified_at"):
            errs.append(f"{name} {state} requires verified_at")
        if not section.get("verification_method"):
            errs.append(f"{name} {state} requires verification_method")
    if state == "LIVE" and name == "physical_telemetry" and not consent:
        errs.append("physical_telemetry LIVE requires consent=true")
    if state in ("SIMULATED", "CACHED") and verified:
        errs.append(f"{name} {state} must not claim verified=true")
    return errs


def validate_config(config):
    """Validate a whole telemetry-bot module config. Empty list = valid."""
    if not isinstance(config, dict):
        return ["config must be an object"]
    errs = []
    module = config.get("module", {})
    if module.get("external_actions_enabled") is not False:
        errs.append("module.external_actions_enabled must be false")
    if module.get("consent_required") is not True:
        errs.append("module.consent_required must be true")
    for name in SECTIONS:
        if name not in config:
            errs.append(f"missing section {name}")
        else:
            errs.extend(validate_section(name, config[name]))
    ports = config.get("ports", {})
    if isinstance(ports, dict) and ports.get("state") == "LIVE":
        errs.append("ports.state LIVE is never asserted by config alone")
    for hit in _forbidden_paths(config):
        errs.append(f"forbidden key in config: {hit}")
    return errs


def can_transition(current, target):
    return target in ALLOWED_TRANSITIONS.get(current, set())


def transition(section, target, **updates):
    """Return a new section dict moved to `target`, or raise ValueError.

    Fail-closed: illegal jumps (e.g. UNAVAILABLE->LIVE, SIMULATED->LIVE)
    raise, and the resulting section must still validate.
    """
    if target not in STATES:
        raise ValueError(f"unknown state {target!r}")
    current = section.get("state")
    if not can_transition(current, target):
        raise ValueError(f"illegal transition {current} -> {target}")
    new = copy.deepcopy(section)
    new.update(updates)
    new["state"] = target
    if target == "UNAVAILABLE":
        new["endpoint"] = None
        new["verified"] = False
    # Section name unknown here; validate with the stricter physical rules
    # only when consent is present in the section shape.
    name = "physical_telemetry" if "consent" in new else "intelligence_internet"
    errs = validate_section(name, new)
    if errs:
        raise ValueError("; ".join(errs))
    return new


def validate_frame(frame):
    """Validate one telemetry frame envelope. Empty list = valid.

    Frame: {source, state, consent, recorded_at, payload} — payload is
    hashed, never trusted as LIVE unless state rules above are met by the
    owning section config (frames alone cannot assert LIVE).
    """
    if not isinstance(frame, dict):
        return ["frame must be an object"]
    errs = []
    if not frame.get("source"):
        errs.append("frame.source required")
    if not frame.get("recorded_at"):
        errs.append("frame.recorded_at required")
    state = frame.get("state")
    if state not in STATES:
        errs.append(f"frame.state must be one of {list(STATES)}")
    if state == "LIVE":
        errs.append("frame alone cannot assert LIVE; section must be VERIFIED first")
    if state not in (None, "UNAVAILABLE") and frame.get("consent") is not True:
        errs.append("telemetry frame requires consent=true")
    if "payload" not in frame:
        errs.append("frame.payload required (may be null when UNAVAILABLE)")
    for hit in _forbidden_paths(frame):
        errs.append(f"forbidden key in frame: {hit}")
    return errs


def frame_digest(frame):
    return hashlib.sha256(
        json.dumps(frame, sort_keys=True, default=str).encode()
    ).hexdigest()


class TelemetryStateGuard:
    """Stateful wrapper: holds a config, applies guarded transitions only."""

    def __init__(self, config):
        errs = validate_config(config)
        if errs:
            raise ValueError("; ".join(errs))
        self._config = copy.deepcopy(config)

    @property
    def config(self):
        return copy.deepcopy(self._config)

    def state(self, section):
        return self._config[section]["state"]

    def move(self, section, target, **updates):
        if section not in SECTIONS:
            raise ValueError(f"unknown section {section!r}")
        candidate = copy.deepcopy(self._config)
        candidate[section] = transition(candidate[section], target, **updates)
        errs = validate_config(candidate)
        if errs:
            raise ValueError("; ".join(errs))
        self._config = candidate
        return self.state(section)

    def accept_frame(self, frame):
        errs = validate_frame(frame)
        if errs:
            raise ValueError("; ".join(errs))
        return {"accepted": True, "digest": frame_digest(frame),
                "state": frame["state"], "external_actions_enabled": False}
