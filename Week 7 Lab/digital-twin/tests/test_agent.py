import json

import config
from agent import run_agent


def call(name, args):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": name, "arguments": args}}]}


def test_tool_result_returns_to_model():
    def model(messages):
        if messages[-1]["role"] == "tool":
            return {"content": json.loads(messages[-1]["content"])["value"][0]}
        return call("lookup_profile", {"field": "education"})
    answer, history, used = run_agent("What did Hagar study?", chat_fn=model, mode="public")
    assert "Artificial Intelligence" in answer and len(history) == 2 and used


def test_iteration_limit():
    count = []

    def model(messages):
        count.append(1)
        return call("nope", {})
    answer, _, _ = run_agent("x", chat_fn=model, mode="public")
    assert len(count) == config.MAX_ITERATIONS and "step limit" in answer
