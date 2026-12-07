#!/usr/bin/env python3
"""Only allow the three tier models (home AGENTS.md) for Task subagents."""

from __future__ import annotations

import json
import sys

ALLOWED = frozenset({"composer-2.5", "grok-4.7-high", "gemini-4-neon-high"})
DENY_MESSAGE = (
    "Subagent blocked: name a tier model explicitly: composer-2.5, "
    "grok-4.7 high, or gemini-4-neon high."
)


def normalize_model(model: str | None) -> str:
    normalized = "-".join((model or "").strip().lower().split())
    return normalized.removeprefix("cursor-")


def allowed_subagent_model(model: str | None) -> bool:
    return normalize_model(model) in ALLOWED


def model_from_payload(payload: dict) -> str | None:
    for key in ("subagent_model", "model_id", "model"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value
    return None


def task_model(payload: dict) -> str | None:
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        value = tool_input.get("model")
        if isinstance(value, str) and value.strip():
            return value
    return model_from_payload(payload)


def task_resume(payload: dict) -> str | None:
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        value = tool_input.get("resume")
        if isinstance(value, str) and value.strip():
            return value
    return None


def is_subagent_tool(payload: dict) -> bool:
    name = payload.get("tool_name")
    return isinstance(name, str) and name in {"Task", "Subagent"}


def decide(payload: dict) -> dict:
    event = str(payload.get("hook_event_name") or "")
    if event == "preToolUse":
        if not is_subagent_tool(payload):
            return {"permission": "allow"}
        if task_resume(payload):
            return {"permission": "allow"}
        model = task_model(payload)
        if allowed_subagent_model(model):
            return {"permission": "allow"}
        return {
            "permission": "deny",
            "user_message": DENY_MESSAGE,
            "agent_message": DENY_MESSAGE,
        }
    if allowed_subagent_model(model_from_payload(payload)):
        return {"permission": "allow"}
    return {"permission": "deny", "user_message": DENY_MESSAGE}


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            raise ValueError("hook payload is not an object")
        json.dump(decide(payload), sys.stdout)
        sys.stdout.write("\n")
    except Exception:
        json.dump(
            {
                "permission": "deny",
                "user_message": DENY_MESSAGE,
                "agent_message": DENY_MESSAGE,
            },
            sys.stdout,
        )
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
