import json
import os

import requests
from jsonschema import ValidationError, validate

from profile import ALIASES, PROFILE
from schemas import SCHEMAS


def lookup_profile(field, mode):
    key = field.strip().lower().replace(" ", "_")
    key = ALIASES.get(key, key)
    if key not in PROFILE:
        return {"status": "unavailable", "message": "That information is not in Hagar's profile."}
    return {"status": "ok", "field": key, "value": PROFILE[key]}


def request_notification(message, mode):
    # This function has no network code. Real sending happens only in send_ntfy.
    if mode != "local":
        return {"status": "simulated", "message": "Public demo: the notification was simulated, not sent."}
    return {"status": "pending_approval", "draft": message.strip(),
            "message": "Not sent yet. Waiting for the owner's approval."}


ALLOWED = {"lookup_profile": lookup_profile, "request_notification": request_notification}


def execute(name, arguments, mode):
    if name not in ALLOWED:
        return {"status": "error", "message": f"Unknown tool: {name}"}
    try:
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        validate(arguments, SCHEMAS[name])
        return ALLOWED[name](**arguments, mode=mode)
    except json.JSONDecodeError:
        return {"status": "error", "message": "Arguments were not valid JSON."}
    except ValidationError as e:
        return {"status": "error", "message": f"Invalid arguments: {e.message}"}
    except Exception:
        return {"status": "error", "message": "The tool failed."}


def send_ntfy(message, mode):
    """Called only by the local Approve button, never by the model."""
    if mode != "local":
        return "Blocked: real notifications are disabled in public mode."
    topic = os.getenv("NTFY_TOPIC", "").strip()
    if not topic:
        return "Not sent: set the NTFY_TOPIC environment variable first."
    try:
        requests.post("https://ntfy.sh/", json={"topic": topic, "message": message,
                      "title": "Digital Twin"}, timeout=15).raise_for_status()
    except requests.RequestException:
        return "Sending failed. Check your internet connection and topic."
    return "Notification sent."
