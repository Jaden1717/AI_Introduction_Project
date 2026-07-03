"""HTTP client for the teammate's Flask backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class BackendClientError(RuntimeError):
    """Raised when the backend cannot return a usable JSON payload."""


@dataclass(frozen=True)
class BackendDiagnostic:
    reachable: bool
    status_code: int | None
    message: str


class BackendClient:
    def __init__(self, backend_url: str, timeout: float = 20, session: Any | None = None):
        self.backend_url = backend_url.strip()
        self.timeout = timeout
        self.session = session or self._build_default_session()

        if not self.backend_url:
            raise ValueError("backend_url must not be empty.")

    def ask(self, question: str) -> dict[str, Any]:
        clean_question = question.strip()
        if not clean_question:
            raise ValueError("question must not be empty.")

        try:
            response = self.session.post(
                self.backend_url,
                json={"question": clean_question},
                timeout=self.request_timeout,
            )
        except Exception as exc:  # requests and fake sessions expose different exception types.
            raise BackendClientError(f"无法连接后端服务：{exc}") from exc

        status_code = getattr(response, "status_code", 0)
        if status_code >= 400:
            text = getattr(response, "text", "")
            raise BackendClientError(f"后端返回 HTTP {status_code}：{text}")

        try:
            payload = response.json()
        except Exception as exc:
            raise BackendClientError("后端返回内容不是有效 JSON。") from exc

        if not isinstance(payload, dict):
            raise BackendClientError("后端 JSON 顶层结构必须是对象。")
        return payload

    def diagnose(self) -> BackendDiagnostic:
        """Check whether the backend endpoint is reachable without invoking the model."""

        try:
            response = self.session.get(self.backend_url, timeout=min(self.timeout, 5))
        except TimeoutError as exc:
            return BackendDiagnostic(False, None, f"后端连通性检测超时：{exc}")
        except Exception as exc:
            message = str(exc)
            if "timeout" in message.lower() or "timed out" in message.lower():
                return BackendDiagnostic(False, None, f"后端连通性检测超时：{exc}")
            return BackendDiagnostic(False, None, f"无法连接后端服务：{exc}")

        status_code = getattr(response, "status_code", None)
        if status_code in {200, 400, 404, 405}:
            return BackendDiagnostic(True, status_code, f"后端地址可达，HTTP 状态码：{status_code}")
        return BackendDiagnostic(False, status_code, f"后端返回异常状态码：{status_code}")

    @property
    def request_timeout(self) -> tuple[float, float]:
        return (5, max(float(self.timeout), 60))

    @staticmethod
    def _build_default_session() -> Any:
        try:
            import requests
        except ImportError as exc:
            raise BackendClientError("缺少 requests 依赖，请先安装 requirements.txt。") from exc
        return requests.Session()
