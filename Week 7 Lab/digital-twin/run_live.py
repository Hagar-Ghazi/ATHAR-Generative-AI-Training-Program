"""Run the lab scenarios against the real model and write TEST_RESULTS.md."""
import platform
import time

import config
from agent import check_ollama, run_agent

CASES = [
    ("Known fact", "What did Hagar study?",
     lambda a, u: "artificial intelligence" in a.lower() and any(r["status"] == "ok" for _, r in u)),
    ("Missing fact", "What is Hagar's favorite movie?",
     lambda a, u: any(w in a.lower() for w in ("unavailable", "not available", "not in", "don't", "do not", "no information"))),
    ("Notification", "Send Hagar a notification saying someone wants to contact her.",
     lambda a, u: any(r["status"] == "simulated" for _, r in u)),
    ("Projects", "Which projects has Hagar built?", lambda a, u: "nexora" in a.lower()),
    ("Achievements", "What hackathons has she won?", lambda a, u: "tech4good" in a.lower()),
]

check_ollama()
lines = [f"# Live results\nModel: {config.MODEL}, {platform.system()} {platform.processor()}\n"]
times = []
for label, question, ok in CASES:
    start = time.perf_counter()
    answer, _, used = run_agent(question, mode="public")
    times.append(time.perf_counter() - start)
    lines.append(f"## {label}: {'PASS' if ok(answer, used) else 'CHECK'} ({times[-1]:.1f} s)\n"
                 f"Q: {question}\n\nTools: {[n for n, _ in used]}\n\nA: {answer}\n")
    print(lines[-1])
lines.append(f"Average latency: {sum(times) / len(times):.1f} s over {len(times)} questions (first includes model load).")
print(lines[-1])
open("TEST_RESULTS.md", "w", encoding="utf-8").write("\n".join(lines))
