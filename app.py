"""Streamlit app for the AI concept visualization system."""

from __future__ import annotations

import os

from dotenv import load_dotenv
import streamlit as st

from src.api_client import BackendClient, BackendClientError
from src.examples import DEFAULT_BACKEND_URL, EXAMPLE_QUESTIONS, LOCAL_DEMO_PAYLOAD
from src.prompt_builder import build_teaching_prompt
from src.response_parser import parse_backend_payload
from src.ui_components import (
    inject_page_style,
    render_concept,
    render_feature_cards,
    render_hero,
    render_raw_debug,
    render_visualization,
)


def main() -> None:
    load_dotenv()
    st.set_page_config(page_title="AI 概念可视化学习系统", layout="wide")
    inject_page_style()

    _init_state()
    config = _render_sidebar()
    render_hero()
    render_feature_cards()
    _render_input_panel(config)
    _render_result_panel(config["k_value"])


def _init_state() -> None:
    if "question" not in st.session_state:
        st.session_state.question = next(iter(EXAMPLE_QUESTIONS.values()))
    if "selected_concept" not in st.session_state:
        st.session_state.selected_concept = next(iter(EXAMPLE_QUESTIONS.keys()))
    if "previous_selected_concept" not in st.session_state:
        st.session_state.previous_selected_concept = st.session_state.selected_concept
    if "latest_payload" not in st.session_state:
        st.session_state.latest_payload = None
    if "latest_prompt" not in st.session_state:
        st.session_state.latest_prompt = ""


def _render_sidebar() -> dict:
    st.sidebar.title("控制中枢")
    st.sidebar.caption("配置后端、选择概念、调节可视化参数")

    selected_example = st.sidebar.selectbox(
        "概念选择",
        list(EXAMPLE_QUESTIONS.keys()),
        key="selected_concept",
    )
    st.session_state.question, st.session_state.previous_selected_concept = resolve_question_for_selected_concept(
        selected_concept=selected_example,
        previous_concept=st.session_state.previous_selected_concept,
        current_question=st.session_state.question,
        examples=EXAMPLE_QUESTIONS,
    )
    st.sidebar.caption("选择概念会自动填入示例；你也可以在主输入框里改成自己的问题。")

    st.sidebar.divider()
    st.sidebar.subheader("后端连接")
    backend_url = st.sidebar.text_input(
        "后端接口地址",
        value=os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL),
        help="队友 Flask 后端的 /ask 地址，例如 http://10.40.8.177:5000/ask",
    )
    timeout = st.sidebar.slider("大模型等待时间（秒）", min_value=30, max_value=120, value=60, step=10)
    st.sidebar.caption(f"实际请求超时：连接 5 秒，等待模型返回 {max(timeout, 60)} 秒。")

    if st.sidebar.button("检测后端连通性", use_container_width=True):
        result = BackendClient(backend_url, timeout=timeout).diagnose()
        if result.reachable:
            st.sidebar.success(result.message)
        else:
            st.sidebar.error(result.message)

    st.sidebar.divider()
    st.sidebar.subheader("可视化参数")
    k_value = st.sidebar.slider("KNN 近邻数量 K", min_value=1, max_value=9, value=3, step=1)
    visualization_mode = st.sidebar.selectbox("可视化模式", ["自动", "KNN 散点图", "Mermaid 结构图"])
    use_prompt_wrapper = st.sidebar.toggle("启用结构化 Prompt", value=True)

    st.sidebar.divider()
    if st.sidebar.button("使用本地 KNN 示例", use_container_width=True):
        st.session_state.latest_payload = LOCAL_DEMO_PAYLOAD
        st.session_state.latest_prompt = "本地 KNN 示例数据，未调用后端。"
        st.toast("已载入本地演示数据。")

    st.sidebar.caption("前端不保存任何大模型 API Key；模型密钥由后端同学维护。")
    return {
        "backend_url": backend_url,
        "timeout": timeout,
        "k_value": k_value,
        "visualization_mode": visualization_mode,
        "use_prompt_wrapper": use_prompt_wrapper,
    }


def _render_input_panel(config: dict) -> None:
    with st.container(border=True):
        st.markdown('<div class="concept-input-card"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-eyebrow">Concept Request</div>', unsafe_allow_html=True)
        st.subheader("概念输入")
        question = st.text_area(
            "输入想学习的 AI 概念或问题",
            key="question",
            height=135,
            placeholder="例如：请解释 KNN 算法，并返回适合可视化的结构化 JSON。",
        )

        st.caption("输入课程概念后，系统会自动包装成结构化教学 Prompt，再交给后端大模型处理。")
        if st.button("调用后端生成", type="primary", use_container_width=True):
            if not question.strip():
                st.warning("请先输入一个 AI 概念或问题。")
                return
            _call_backend_and_store(config, question)


def _call_backend_and_store(config: dict, question: str) -> None:
    outgoing_question = _build_outgoing_question(config, question)
    with st.spinner("正在请求后端大模型服务，请稍等..."):
        try:
            payload = BackendClient(config["backend_url"], timeout=config["timeout"]).ask(outgoing_question)
        except (BackendClientError, ValueError) as exc:
            st.error(str(exc))
            st.info("请确认后端服务正在运行、接口地址正确，并且你和后端同学连接同一个 WiFi。")
            return
    st.session_state.latest_payload = payload
    st.session_state.latest_prompt = outgoing_question
    st.toast("大模型回答已生成。")


def _build_outgoing_question(config: dict, question: str) -> str:
    if not config["use_prompt_wrapper"]:
        return question.strip()
    return build_teaching_prompt(
        question,
        k_value=config["k_value"],
        visualization_mode=config["visualization_mode"],
    )


def resolve_question_for_selected_concept(
    selected_concept: str,
    previous_concept: str,
    current_question: str,
    examples: dict[str, str],
) -> tuple[str, str]:
    if selected_concept != previous_concept:
        return examples[selected_concept], selected_concept
    return current_question, previous_concept


def _render_result_panel(k_value: int) -> None:
    payload = st.session_state.latest_payload
    if payload is None:
        st.markdown(
            """
            <div class="status-note">
            当前还没有生成结果。你可以先使用左侧“本地 KNN 示例”查看交互图表，也可以检测后端后再调用真实大模型服务。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    _display_payload(payload, k_value)


def _display_payload(payload: dict, k_value: int) -> None:
    try:
        parsed = parse_backend_payload(payload)
    except ValueError as exc:
        st.error(str(exc))
        st.json(payload)
        return

    tab_explain, tab_visual, tab_debug = st.tabs(["AI 概念原理解析", "交互式可视化视图", "调试与测试记录"])

    with tab_explain:
        with st.container(border=True):
            render_concept(parsed, concept_hint=st.session_state.selected_concept)

    with tab_visual:
        with st.container(border=True):
            render_visualization(parsed, neighbor_count=k_value, concept_hint=st.session_state.selected_concept)

    with tab_debug:
        with st.container(border=True):
            st.subheader("本次请求 Prompt")
            st.code(st.session_state.latest_prompt or "未记录 Prompt", language="markdown")
            render_raw_debug(parsed)


if __name__ == "__main__":
    main()
