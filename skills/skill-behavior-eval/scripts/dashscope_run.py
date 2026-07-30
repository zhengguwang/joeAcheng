#!/usr/bin/env python3
"""DashScope (阿里云百炼) runner for the skill-behavior-eval harness.

Reads DASHSCOPE_API_KEY from the environment, sends the prompt as a user
message to an OpenAI-compatible chat completion endpoint, and prints a single
JSON line the harness can parse:

    {"result": "<assistant text>", "usage": {...}, "total_cost_cny": <float|absent>}

Cost is estimated from token usage using approximate public qwen prices. If the
model price is unknown, omit total_cost_cny so the harness requires
--allow-unmetered (its own account cap still applies).

Dependency-free: uses only the standard library (urllib).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

ENDPOINT = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

# Approximate public prices (CNY per 1k tokens). Update if Aliyun reprices.
PRICE_PER_1K = {
    "qwen-plus": (0.004, 0.012),
    "qwen-max": (0.020, 0.060),
    "qwen-turbo": (0.002, 0.006),
    "qwen-long": (0.0005, 0.002),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="?", default="")
    # Accepted but unused: the harness forwards its remaining budget here.
    parser.add_argument("--max-budget-cny", type=float, default=None)
    parser.add_argument("--model", default=os.environ.get("DASHSCOPE_MODEL", "qwen-plus"))
    parser.add_argument("--temperature", type=float, default=0.2)
    args = parser.parse_args()

    api_key = os.environ.get("DASHSCOPE_API_KEY")
    if not api_key:
        sys.stderr.write("DASHSCOPE_API_KEY not set\n")
        return 2

    payload = {
        "model": args.model,
        "messages": [{"role": "user", "content": args.prompt}],
        "temperature": args.temperature,
    }
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - surface to harness as stderr
        sys.stderr.write(f"dashscope request failed: {exc}\n")
        return 1

    try:
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {}) or {}
    except (KeyError, IndexError, TypeError) as exc:
        sys.stderr.write(f"unexpected response shape: {exc}\n{json.dumps(data)[:500]}\n")
        return 1

    cost = None
    if args.model in PRICE_PER_1K and usage:
        pin, pout = PRICE_PER_1K[args.model]
        cost = (usage.get("prompt_tokens", 0) * pin + usage.get("completion_tokens", 0) * pout) / 1000.0

    out = {"result": text, "usage": usage}
    if cost is not None:
        out["total_cost_cny"] = round(cost, 6)
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
