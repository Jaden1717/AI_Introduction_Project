"""Parse backend LLM responses into a stable frontend shape."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from typing import Any


FALLBACK_CONCEPT_NAMES = {"", "未识别结构化概念", "未命名概念"}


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


def resolve_display_name(parsed_name: str, concept_hint: str) -> str:
    """Prefer a parsed concept name, falling back to the user's selection."""

    name = str(parsed_name or "").strip()
    hint = str(concept_hint or "").strip()
    if name in FALLBACK_CONCEPT_NAMES and hint:
        return hint
    return name or "未命名概念"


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

    normalized = _normalize_structured_data(data)
    visualization_data = normalized.get("visualization_data")
    mermaid_code = _extract_mermaid_code(raw_answer) or _extract_mermaid_from_value(visualization_data)

    return ParsedConcept(
        algorithm_name=str(normalized.get("algorithm_name") or "未命名概念"),
        category=str(normalized.get("category") or ""),
        core_idea=str(normalized.get("core_idea") or ""),
        key_steps=_as_string_list(normalized.get("key_steps")),
        advantages=_as_string_list(normalized.get("advantages")),
        disadvantages=_as_string_list(normalized.get("disadvantages")),
        visualization_data=visualization_data if isinstance(visualization_data, dict) else {},
        raw_answer=raw_answer,
        parsed_json=data,
        is_structured=True,
        mermaid_code=mermaid_code,
    )


def _normalize_structured_data(data: dict[str, Any]) -> dict[str, Any]:
    if any(key in data for key in ("algorithm_name", "name", "core_idea", "visualization_data")):
        return {
            "algorithm_name": data.get("algorithm_name") or data.get("name"),
            "category": data.get("category"),
            "core_idea": data.get("core_idea") or data.get("explanation"),
            "key_steps": data.get("key_steps"),
            "advantages": data.get("advantages"),
            "disadvantages": data.get("disadvantages"),
            "visualization_data": data.get("visualization_data"),
        }

    if len(data) == 1:
        outer_name, inner = next(iter(data.items()))
        if isinstance(inner, dict):
            features = inner.get("特点") if isinstance(inner.get("特点"), dict) else {}
            pro_con = inner.get("优缺点") if isinstance(inner.get("优缺点"), dict) else {}
            return {
                "algorithm_name": outer_name,
                "category": inner.get("类型") or inner.get("类别") or inner.get("学习类型") or inner.get("category") or inner.get("type"),
                "core_idea": inner.get("核心思想") or inner.get("核心定义") or inner.get("定义") or inner.get("definition") or inner.get("core_idea"),
                "key_steps": inner.get("关键步骤") or inner.get("运行机制") or inner.get("步骤") or inner.get("steps") or inner.get("process"),
                "advantages": features.get("优点") or pro_con.get("优点") or inner.get("优点") or inner.get("advantages"),
                "disadvantages": features.get("缺点") or pro_con.get("缺点") or inner.get("缺点") or inner.get("局限") or inner.get("limitations") or inner.get("disadvantages"),
                "visualization_data": inner.get("visualization_data") or inner.get("可视化数据"),
            }

    return data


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


def _extract_mermaid_from_value(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    stripped = value.strip()
    if stripped.lower().startswith(("graph ", "flowchart ", "sequenceDiagram".lower(), "classDiagram".lower())):
        return stripped
    return ""
