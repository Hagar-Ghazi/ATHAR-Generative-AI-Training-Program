from profile import PROFILE

LOOKUP_PROFILE = {
    "type": "object",
    "properties": {"field": {"type": "string", "minLength": 1, "maxLength": 50,
                             "description": "One of: " + ", ".join(PROFILE) + ", research_interests"}},
    "required": ["field"],
    "additionalProperties": False,
}
REQUEST_NOTIFICATION = {
    "type": "object",
    "properties": {"message": {"type": "string", "minLength": 1, "maxLength": 200,
                               "pattern": "\\S", "description": "Short message for Hagar"}},
    "required": ["message"],
    "additionalProperties": False,
}
SCHEMAS = {"lookup_profile": LOOKUP_PROFILE, "request_notification": REQUEST_NOTIFICATION}
DESCRIPTIONS = {
    "lookup_profile": "Look up one field of Hagar's professional profile.",
    "request_notification": "Request a push notification to Hagar. Use only when the user asks to notify or contact her.",
}
TOOL_DEFINITIONS = [
    {"type": "function", "function": {"name": n, "description": DESCRIPTIONS[n], "parameters": s}}
    for n, s in SCHEMAS.items()
]
