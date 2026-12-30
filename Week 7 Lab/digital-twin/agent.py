import json

import requests

import config
import tools
from schemas import TOOL_DEFINITIONS

SYSTEM = """You are the Digital Twin of Hagar Ahmed Ghazi, a professional AI assistant (not Hagar herself).
Rules:
- For any question about Hagar, call lookup_profile first. State only facts the tool returns.
- Never guess or add details, such as what a project does. If information is unavailable, say it is unavailable.
- If the user asks to notify or contact Hagar, call request_notification, then report its status truthfully.
- Answer briefly and naturally, in the user's language."""


class OllamaError(Exception):
    pass


def check_ollama():
    try:
        r = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
        names = [m["name"] for m in r.json()["models"]]
    except (requests.RequestException, ValueError, KeyError):
        raise OllamaError("Ollama is not reachable. Start the Ollama app, then try again.")
    if config.MODEL not in names and f"{config.MODEL}:latest" not in names:
        raise OllamaError(f"Model '{config.MODEL}' is not installed. Run: ollama pull {config.MODEL}")


def chat(messages):
    try:
        r = requests.post(f"{config.OLLAMA_URL}/api/chat", timeout=config.TIMEOUT, json={
            "model": config.MODEL, "messages": messages, "tools": TOOL_DEFINITIONS,
            "stream": False, "think": False, "options": {"temperature": 0.1}})
        r.raise_for_status()
        return r.json()["message"]
    except (requests.RequestException, ValueError, KeyError):
        raise OllamaError("The local model did not respond. Check that Ollama is running and the model is installed.")


def run_agent(user_message, history=None, chat_fn=chat, mode=None):
    """Return (answer, new_history, [(tool_name, result), ...])."""
    mode = mode or config.APP_MODE
    history = list(history or [])
    user = {"role": "user", "content": user_message}
    messages = [{"role": "system", "content": SYSTEM}, *history, user]
    used = []
    answer = "I couldn't finish that request within the step limit. Please rephrase it."
    for _ in range(config.MAX_ITERATIONS):
        reply = chat_fn(messages)
        calls = reply.get("tool_calls") or []
        if not calls:
            answer = (reply.get("content") or "").strip() or "I don't have an answer. Please try again."
            break
        messages.append(reply)
        for call in calls:
            fn = call.get("function") or {}
            name = fn.get("name", "")
            if name == "request_notification" and any(n == name for n, _ in used):
                result = {"status": "error", "message": "Only one notification per message."}
            else:
                result = tools.execute(name, fn.get("arguments", {}), mode)
                used.append((name, result))
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})
    history += [user, {"role": "assistant", "content": answer}]
    return answer, history[-12:], used
