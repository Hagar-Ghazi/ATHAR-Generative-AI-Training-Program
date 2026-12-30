import os

# "public" (default, safe): share link, notifications simulated.
# "local": this computer only, real notifications after your approval.
APP_MODE = "local" if os.getenv("APP_MODE", "").strip().lower() == "local" else "public"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")
MAX_ITERATIONS = max(1, int(os.getenv("MAX_ITERATIONS", "5")))
TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "180"))
