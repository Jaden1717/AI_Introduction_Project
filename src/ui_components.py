"""Reusable Streamlit rendering helpers."""

from __future__ import annotations

import json
import html as html_lib
import textwrap

import streamlit as st
import streamlit.components.v1 as components

from src.response_parser import ParsedConcept
from src.visualizations import build_knn_figure, has_knn_visualization


def inject_page_style() -> None:
    st.markdown(
        """
        <style>
        :root {
            --app-bg: #f8f9fa;
            --card-bg: #ffffff;
            --ink: #111827;
            --muted: #64748b;
            --line: #e5e7eb;
            --accent: #2962ff;
            --accent-2: #7c4dff;
        }
        #MainMenu, header, footer {
            visibility: hidden;
        }
        .stApp {
            background: var(--app-bg);
            color: var(--ink);
        }
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 1320px;
        }
        section[data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid var(--line);
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: var(--ink);
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 8px;
            border-color: var(--line);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            background: var(--card-bg);
        }
        .hero-panel {
            background: linear-gradient(135deg, #ffffff 0%, #eef4ff 58%, #f6f0ff 100%);
            border: 1px solid #dbeafe;
            border-radius: 8px;
            padding: 1.3rem 1.5rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            margin-bottom: 1rem;
        }
        .hero-title {
            font-size: 2.15rem;
            line-height: 1.15;
            font-weight: 760;
            margin: 0 0 0.35rem 0;
            color: #0f172a;
        }
        .hero-subtitle {
            color: var(--muted);
            font-size: 1rem;
            margin: 0;
        }
        .pill-row {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin-top: 0.9rem;
        }
        .pill {
            border: 1px solid #bfdbfe;
            background: #eff6ff;
            color: #1d4ed8;
            border-radius: 999px;
            padding: 0.25rem 0.65rem;
            font-size: 0.78rem;
            font-weight: 650;
        }
        .concept-title {
            border-left: 5px solid var(--accent);
            padding-left: 0.85rem;
            margin-bottom: 1rem;
        }
        .concept-title h2 {
            font-size: 1.55rem;
            margin: 0;
        }
        .section-eyebrow {
            color: var(--accent);
            font-weight: 750;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0;
            margin-bottom: 0.3rem;
        }
        .status-note {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 0.85rem 1rem;
            color: #334155;
        }
        .metric-card {
            background: #ffffff;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 0.85rem 1rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        }
        .metric-label {
            color: var(--muted);
            font-size: 0.78rem;
            margin-bottom: 0.2rem;
        }
        .metric-value {
            color: var(--ink);
            font-size: 1.15rem;
            font-weight: 750;
        }
        .stButton > button {
            border-radius: 8px;
            font-weight: 700;
        }
        .stButton > button[kind="primary"] {
            background: var(--accent);
            border-color: var(--accent);
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.15rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero-panel">
            <div class="hero-title">AI 概念可视化学习系统</div>
            <p class="hero-subtitle">把人工智能导论中的抽象概念转化为结构化解释、公式推导和可交互图表。</p>
            <div class="pill-row">
                <span class="pill">Streamlit Frontend</span>
                <span class="pill">LLM Backend</span>
                <span class="pill">Plotly Interactive</span>
                <span class="pill">Markdown + LaTeX</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_concept(parsed: ParsedConcept) -> None:
    st.markdown(f'<div class="concept-title"><h2>{parsed.algorithm_name}</h2></div>', unsafe_allow_html=True)

    if parsed.category:
        st.caption(f"类别：{parsed.category}")

    if parsed.raw_answer:
        st.markdown("### 大模型结构化讲解")
        st.markdown(parsed.raw_answer)

    if parsed.core_idea:
        st.subheader("核心思想")
        st.info(parsed.core_idea)

    col_left, col_right = st.columns(2)
    with col_left:
        _render_list("关键步骤", parsed.key_steps)
        _render_list("优点", parsed.advantages)
    with col_right:
        _render_list("局限", parsed.disadvantages)

    if not parsed.is_structured:
        st.info("当前后端返回的是普通文本，尚未包含可直接渲染的结构化 JSON。")


def render_visualization(parsed: ParsedConcept, neighbor_count: int = 3) -> None:
    st.subheader("可视化展示")
    visualization_data = parsed.visualization_data

    if has_knn_visualization(visualization_data):
        st.plotly_chart(build_knn_figure(visualization_data, neighbor_count=neighbor_count), use_container_width=True)
        new_point = visualization_data.get("new_point", {})
        predicted_label = new_point.get("predicted_label") or new_point.get("label")
        if predicted_label:
            st.success(f"预测类别：{predicted_label}")
        return

    if parsed.mermaid_code:
        render_mermaid(parsed.mermaid_code)
        return

    st.markdown(
        '<div class="status-note">当前结果没有包含已支持的可视化数据。MVP 阶段优先支持 KNN 的二维样本点可视化。</div>',
        unsafe_allow_html=True,
    )


def render_mermaid(code: str) -> None:
    escaped_code = html_lib.escape(code)
    html = f"""
    <div class="mermaid">{escaped_code}</div>
    <script type="module">
      import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
      mermaid.initialize({{ startOnLoad: true, theme: 'neutral' }});
    </script>
    <style>
      body {{
        margin: 0;
        background: #ffffff;
      }}
      .mermaid {{
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 16px;
        background: #ffffff;
        min-height: 320px;
      }}
    </style>
    """
    components.html(textwrap.dedent(html), height=420, scrolling=True)


def render_raw_debug(parsed: ParsedConcept) -> None:
    with st.expander("查看原始后端回答"):
        st.text(parsed.raw_answer)

    if parsed.parsed_json:
        with st.expander("查看解析后的 JSON"):
            st.json(parsed.parsed_json)


def _render_list(title: str, items: list[str]) -> None:
    if not items:
        return
    st.subheader(title)
    for item in items:
        st.markdown(f"- {item}")


def to_pretty_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)
