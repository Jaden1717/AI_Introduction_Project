"""Parse backend LLM responses into a stable frontend shape."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from typing import Any


@dataclass(frozen=True)
class ParsedConcept:
    algorithm_name: str
    raw_answer: str
    is_structured: bool
    category: str = ""
    core_idea: str = ""
    key_steps: list[str] = field(default_factory=list)
    advantages: list[str] = field(default_factory=list)
    disadvantages: list[str] = field(default_factory=list)
    visualization_data: dict[str, Any] = field(default_factory=dict)
    parsed_json: dict[str, Any] = field(default_factory=dict)
    mermaid_code: str = ""


def parse_backend_payload(payload: dict[str, Any]) -> ParsedConcept:
    """Normalize the backend's {"answer": ...} payload for display."""

    if "answer" not in payload:
        raise ValueError("Backend payload must include an 'answer' field.")

    answer = payload["answer"]
    if isinstance(answer, dict):
        data = answer
        raw_answer = json.dumps(answer, ensure_ascii=False)
    else:
        raw_answer = str(answer or "").strip()
        data = _try_parse_json(raw_answer)

    if not isinstance(data, dict):
        return ParsedConcept(
            algorithm_name="未识别结构化概念",
            raw_answer=raw_answer,
            is_structured=False,
            mermaid_code=_extract_mermaid_code(raw_answer),
        )

    return ParsedConcept(
        algorithm_name=str(data.get("algorithm_name") or data.get("name") or "未命名概念"),
        category=str(data.get("category") or ""),
        core_idea=str(data.get("core_idea") or data.get("explanation") or ""),
        key_steps=_as_string_list(data.get("key_steps")),
        advantages=_as_string_list(data.get("advantages")),
        disadvantages=_as_string_list(data.get("disadvantages")),
        visualization_data=data.get("visualization_data") if isinstance(data.get("visualization_data"), dict) else {},
        raw_answer=raw_answer,
        parsed_json=data,
        is_structured=True,
        mermaid_code=_extract_mermaid_code(raw_answer),
    )


def _try_parse_json(text: str) -> dict[str, Any] | None:
    cleaned = _strip_markdown_fence(text)

    for candidate in (cleaned, _extract_first_json_object(cleaned)):
        if not candidate:
            continue
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    return None


def _strip_markdown_fence(text: str) -> str:
    stripped = text.strip()
    if not stripped.startswith("```"):
        return stripped

    lines = stripped.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def _extract_first_json_object(text: str) -> str | None:
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    return match.group(0) if match else None


def _as_string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _extract_mermaid_code(text: str) -> str:
    match = re.search(r"```mermaid\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""
