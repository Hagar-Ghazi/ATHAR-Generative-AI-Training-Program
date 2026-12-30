# Hagar's Digital Twin
A Gradio chatbot that answers from Hagar Ahmed Ghazi's professional profile, using Qwen3.5 4B running locally in Ollama. No paid APIs or agent frameworks.

> **Warning:** the public link works only while your computer and the app are running and online.

## Architecture
Browser → Gradio share link → `app.py` (your PC) → `agent.py` → Ollama on `127.0.0.1:11434`

Files: `profile.py` (bio), `schemas.py` (tool schemas), `tools.py` (allowlisted tools), `agent.py` (loop), `config.py` (settings).

## Agent loop
The history and tool definitions go to Ollama's `/api/chat`. For each requested tool, the name is checked against an allowlist, the arguments are validated with `jsonschema`, and the result is returned to the model. This repeats until a final answer, up to `MAX_ITERATIONS` (5). Only the last 6 exchanges are kept.

## Tools and schemas (full versions in `schemas.py`)
| Tool | Arguments | Behavior |
|---|---|---|
| `lookup_profile` | `{"field": string, 1-50 chars}`, required, no extras | Returns the field or "unavailable" |
| `request_notification` | `{"message": string, 1-200 chars, not blank}`, required, no extras | Public: simulated. Local: waits for approval |

## Setup on Windows (CMD or PowerShell)
1. Install Python 3.10+ from python.org and Ollama from https://ollama.com/download.
2. `ollama pull qwen3.5:4b` (once; the app never downloads it).
3. In the `digital-twin` folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```
If Ollama isn't running, open the Ollama app or run `ollama serve`.

## Sharing
The default mode is public: the console prints a local URL and a `*.gradio.live` URL. Send the second one to visitors; they install nothing. Keep the window open. Ctrl+C, shutting down, sleep or losing internet makes it unavailable. If the share link fails, follow the console message (antivirus often blocks Gradio's `frpc` file).

## Private notification mode
Install the ntfy phone app and subscribe to a long random topic. Then:

CMD:
```
set APP_MODE=local
set NTFY_TOPIC=your-long-random-topic
.venv\Scripts\python app.py
```
PowerShell:
```
$env:APP_MODE="local"
$env:NTFY_TOPIC="your-long-random-topic"
.venv\Scripts\python app.py
```
Open http://127.0.0.1:7860, ask it to notify Hagar, then click **Approve and send**. Local mode creates no share link. To go back, set `APP_MODE=public` or open a new terminal.

Other settings: `OLLAMA_MODEL`, `OLLAMA_URL`, `MAX_ITERATIONS`, `OLLAMA_TIMEOUT`.

## Testing
Unit tests (no model needed): `.venv\Scripts\python -m pytest tests -q`

Real model, three lab scenarios plus latency: `.venv\Scripts\python run_live.py` (writes `TEST_RESULTS.md`; read the answers, since PASS is only a keyword/tool check).

### Results so far (30 Dec 2026, Linux build sandbox)
- Unit tests: 12 passed, using a fake model.
- App startup in public and local modes: HTTP 200, using a stand-in Ollama server; the notification flow was also checked end to end in both modes.
- **Not yet verified:** real Qwen3.5 4B responses and tool calling, latency, the public share link (it could not be created in the sandbox), and a real ntfy push.

Measured latency: _paste the average from `TEST_RESULTS.md`._

## Security
- Public mode never sends: the model-facing tool has no network code, `send_ntfy` refuses, and approval controls are not created.
- The topic is read only from your environment. Never commit it.
- Ollama stays on localhost; visitors reach only the chat.
- Anyone with the link can use your computer's processing power, so share it carefully and stop it when done.
- Small models can still make mistakes despite the instructions against inventing facts.

## Design choice
Sending is separated from the model: it can only draft a notification, and a human button click sends it.

## Lab submission
The lab sheet asks to *try* a Hugging Face Space. A Space cannot reach Ollama on your PC, so this project uses Gradio sharing; confirm with your mentor that this is acceptable. Submit a repo link without `.env` or keys.
