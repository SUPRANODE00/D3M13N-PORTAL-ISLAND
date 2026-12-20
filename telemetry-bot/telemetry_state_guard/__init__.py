"""TelemetryStateGuard package (stdlib only, no network, no fake LIVE)."""
from .guard import (
    ALLOWED_TRANSITIONS,
    EXTERNAL_ACTIONS_ENABLED,
    STATES,
    TelemetryStateGuard,
    can_transition,
    frame_digest,
    transition,
    validate_config,
    validate_frame,
    validate_section,
)

__all__ = [
    "ALLOWED_TRANSITIONS", "EXTERNAL_ACTIONS_ENABLED", "STATES",
    "TelemetryStateGuard", "can_transition", "frame_digest", "transition",
    "validate_config", "validate_frame", "validate_section",
]
