"""Planner Agent — breaks a research question into 3 focused subtasks."""

import json

import anthropic

_client = anthropic.Anthropic()
_MODEL = "claude-sonnet-4-6"

_SYSTEM = """You are a research planner. Given a research question, break it into exactly 3
focused, non-overlapping subtasks that together cover the full question.

Respond ONLY with valid JSON in this exact shape:
{"subtasks": ["subtask 1", "subtask 2", "subtask 3"]}"""


def plan(question: str) -> list[str]:
    response = _client.messages.create(
        model=_MODEL,
        max_tokens=512,
        system=_SYSTEM,
        messages=[{"role": "user", "content": f"Research question: {question}"}],
    )
    data = json.loads(response.content[0].text)
    subtasks = data.get("subtasks") if isinstance(data, dict) else None
    if (
        not isinstance(subtasks, list)
        or len(subtasks) != 3
        or any(not isinstance(task, str) or not task.strip() or len(task) > 200 for task in subtasks)
    ):
        raise ValueError("Planner returned an invalid subtask plan.")
    normalized = [task.strip() for task in subtasks]
    if len({task.casefold() for task in normalized}) != 3:
        raise ValueError("Planner returned duplicate subtasks.")
    return normalized
