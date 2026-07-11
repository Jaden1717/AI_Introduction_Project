"""Reusable Streamlit rendering helpers."""

from __future__ import annotations

import json
import html as html_lib
import re
import textwrap

import streamlit as st
import streamlit.components.v1 as components

from src.response_parser import ParsedConcept, resolve_display_name
from src.visualizations import build_concept_flow_figure, build_knn_figure, resolve_knn_visualization_data


def inject_page_style() -> None:
    st.markdown(
        """
        <style>
        :root {
            --app-bg: #0a0a0b;
            --card-bg: #1a1a1c;
            --ink: #f8fafc;
            --muted: #a1a1aa;
            --line: rgba(255, 255, 255, 0.1);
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
            background: #111113;
            border-right: 1px solid var(--line);
        }
        section[data-testid="stSidebar"] * {
            color: #f8fafc;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: var(--ink);
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 8px;
            border-color: var(--line);
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.24);
            background: var(--card-bg);
        }
        .hero-panel {
            background:
                radial-gradient(circle at 20% 0%, rgba(41, 98, 255, 0.32), transparent 35%),
                radial-gradient(circle at 85% 20%, rgba(124, 77, 255, 0.25), transparent 35%),
                linear-gradient(135deg, #15151a 0%, #0f1117 100%);
            border: 1px solid rgba(255, 255, 255, 0.11);
            border-radius: 8px;
            padding: 1.65rem 1.8rem;
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.34);
            margin-bottom: 1.1rem;
        }
        .hero-title {
            font-size: 2.15rem;
            line-height: 1.15;
            font-weight: 760;
            margin: 0 0 0.35rem 0;
            color: #ffffff;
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
            border: 1px solid rgba(125, 211, 252, 0.24);
            background: rgba(41, 98, 255, 0.14);
            color: #dbeafe;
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
            background: #151821;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 0.85rem 1rem;
            color: var(--muted);
        }
        .metric-card {
            background: var(--card-bg);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 0.85rem 1rem;
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.24);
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
        .glow-feature-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.75rem;
            width: 100%;
            max-width: 936px;
            margin: 0.2rem auto 1.35rem;
        }
        .feature-card-shell {
            position: relative;
            width: 100%;
            max-width: 300px;
            min-height: 300px;
            margin: 0 auto;
            animation: card-rise 0.8s ease-out both;
        }
        .feature-card-glow {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 300px;
            opacity: 0.6;
            border-radius: 40px;
            pointer-events: none;
            filter: blur(45px);
            transform: translateZ(0);
        }
        .feature-card {
            position: relative;
            z-index: 1;
            height: 300px;
            border: 8px solid transparent;
            border-radius: 40px;
            overflow: hidden;
        }
        .feature-card-inner {
            width: 100%;
            height: 100%;
            padding: 1.75rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .feature-icon {
            width: 32px;
            height: 32px;
            color: rgba(255, 255, 255, 0.9);
        }
        .feature-title {
            color: #ffffff;
            font-weight: 650;
            font-size: 1.25rem;
            margin-bottom: 0.75rem;
            letter-spacing: 0;
        }
        .feature-description {
            color: #a1a1aa;
            font-size: 14px;
            line-height: 1.6;
            font-weight: 400;
        }
        @keyframes card-rise {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        @media (max-width: 800px) {
            .glow-feature-grid {
                grid-template-columns: 1fr;
                gap: 1.75rem;
            }
            .feature-card-shell,
            .feature-card-glow,
            .feature-card {
                max-width: 260px;
                height: 260px;
                min-height: 260px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f"<style>{build_page_css()}</style>", unsafe_allow_html=True)


def build_page_css() -> str:
    return """
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] textarea,
    section[data-testid="stSidebar"] [data-baseweb="input"] input {
        background: #1a1a1c !important;
        color: #f8fafc !important;
        -webkit-text-fill-color: #f8fafc !important;
        border-color: rgba(255,255,255,0.18) !important;
        caret-color: #7dd3fc !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] div[data-baseweb="select"] div {
        background-color: #1a1a1c !important;
        color: #f8fafc !important;
        border-color: rgba(255,255,255,0.18) !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
        color: #f8fafc !important;
        fill: #f8fafc !important;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] small {
        color: #d4d4d8 !important;
    }
    .stButton > button {
        background: #1a1a1c !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255,255,255,0.18) !important;
        border-radius: 8px !important;
    }
    .stButton > button:hover {
        border-color: rgba(125,211,252,0.45) !important;
        color: #ffffff !important;
    }
    textarea[aria-label="输入想学习的 AI 概念或问题"] {
        background: #111827 !important;
        color: #f8fafc !important;
        -webkit-text-fill-color: #f8fafc !important;
        border: 1px solid rgba(125, 211, 252, 0.26) !important;
        border-radius: 8px !important;
        box-shadow: inset 0 0 0 1px rgba(41, 98, 255, 0.12);
    }
    textarea[aria-label="输入想学习的 AI 概念或问题"]::placeholder {
        color: #71717a !important;
        -webkit-text-fill-color: #71717a !important;
    }
    .concept-input-card + .section-eyebrow {
        margin-top: 0.15rem;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.concept-input-card) {
        background:
            linear-gradient(145deg, rgba(21,24,33,0.98), rgba(14,17,23,0.98)) padding-box,
            linear-gradient(137deg, rgba(125,211,252,0.42), rgba(124,77,255,0.3)) border-box !important;
        border: 1px solid transparent !important;
        box-shadow: 0 18px 48px rgba(0,0,0,0.36), 0 0 32px rgba(41,98,255,0.08) !important;
    }
    .glow-feature-grid {
        max-width: 980px !important;
        gap: 0.65rem !important;
        margin: 0.1rem auto 0.95rem !important;
    }
    .feature-card-shell {
        min-height: 190px !important;
        max-width: 300px !important;
    }
    .feature-card-glow,
    .feature-card {
        height: 190px !important;
        border-radius: 28px !important;
    }
    .feature-card {
        border-width: 5px !important;
    }
    .feature-card-inner {
        padding: 1.2rem !important;
    }
    .feature-title {
        font-size: 1.08rem !important;
        margin-bottom: 0.45rem !important;
    }
    .feature-description {
        font-size: 13px !important;
        line-height: 1.5 !important;
    }
    @media (max-width: 800px) {
        .feature-card-shell,
        .feature-card-glow,
        .feature-card {
            max-width: 260px !important;
            height: 180px !important;
            min-height: 180px !important;
        }
    }
    """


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


def build_feature_cards_markup() -> str:
    cards = [
        {
            "title": "概念解析",
            "description": "将 KNN、CNN、反向传播等抽象概念拆成定义、机制、公式和应用场景。",
            "icon": "M4 5h16v10H4z M8 19h8 M12 15v4",
            "gradient": "linear-gradient(137deg, #FF3D77 0%, #FFB1CE 45%, #FF9D3C 100%)",
            "delay": "0.1s",
        },
        {
            "title": "交互可视化",
            "description": "用 Plotly 呈现样本点、近邻连线和预测结果，支持悬停、缩放和图例切换。",
            "icon": "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z M7 14s1.5-2 5-2 5 2 5 2 M8 9h.01 M16 9h.01",
            "gradient": "linear-gradient(137deg, #FFFFFF 0%, #7DD3FC 45%, #06B6D4 100%)",
            "delay": "0.2s",
        },
        {
            "title": "结构化输出",
            "description": "约束大模型输出 Markdown、LaTeX、JSON 和 Mermaid，让教学内容更稳定可展示。",
            "icon": "M13 2L3 14h7l-1 8 10-12h-7z",
            "gradient": "linear-gradient(137deg, #4361EE 0%, #E0AEFF 45%, #F72585 100%)",
            "delay": "0.3s",
        },
    ]
    rendered_cards = []
    for card in cards:
        gradient = card["gradient"]
        rendered_cards.append(
            f'<div class="feature-card-shell" style="animation-delay: {card["delay"]}">'
            f'<div class="feature-card-glow" style="background: {gradient};"></div>'
            f'<div class="feature-card" style="background: linear-gradient(#1A1A1C, #1A1A1C) padding-box, {gradient} border-box;">'
            '<div class="feature-card-inner">'
            '<svg class="feature-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'<path d="{card["icon"]}"></path>'
            '</svg>'
            '<div>'
            f'<div class="feature-title">{card["title"]}</div>'
            f'<div class="feature-description">{card["description"]}</div>'
            '</div>'
            '</div>'
            '</div>'
            '</div>'
        )
    return '<div class="glow-feature-grid">' + "".join(rendered_cards) + "</div>"


def render_feature_cards() -> None:
    html = f"""
    <style>
    body {{
        margin: 0;
        background: transparent;
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    .glow-feature-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 10px;
        width: 100%;
        max-width: 936px;
        margin: 0 auto;
        padding: 14px 0 18px;
    }}
    .feature-card-shell {{
        position: relative;
        width: 100%;
        max-width: 300px;
        height: 190px;
        margin: 0 auto;
        animation: card-rise 0.8s ease-out both;
    }}
    .feature-card-glow {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 190px;
        opacity: 0.6;
        border-radius: 28px;
        pointer-events: none;
        filter: blur(45px);
    }}
    .feature-card {{
        position: relative;
        z-index: 1;
        height: 190px;
        border: 5px solid transparent;
        border-radius: 28px;
        overflow: hidden;
    }}
    .feature-card-inner {{
        width: 100%;
        height: 100%;
        box-sizing: border-box;
        padding: 19px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .feature-icon {{
        width: 32px;
        height: 32px;
        color: rgba(255, 255, 255, 0.9);
    }}
    .feature-title {{
        color: #ffffff;
        font-weight: 650;
        font-size: 17px;
        margin-bottom: 7px;
        letter-spacing: 0;
    }}
    .feature-description {{
        color: #a1a1aa;
        font-size: 13px;
        line-height: 1.5;
        font-weight: 400;
    }}
    @keyframes card-rise {{
        from {{ opacity: 0; transform: translateY(30px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    @media (max-width: 800px) {{
        .glow-feature-grid {{
            grid-template-columns: 1fr;
            gap: 18px;
        }}
        .feature-card-shell,
        .feature-card-glow,
        .feature-card {{
            max-width: 260px;
            height: 180px;
        }}
    }}
    </style>
    {build_feature_cards_markup()}
    """
    components.html(textwrap.dedent(html), height=230, scrolling=False)


def render_concept(parsed: ParsedConcept, concept_hint: str = "") -> None:
    display_name = resolve_display_name(parsed.algorithm_name, concept_hint)
    st.markdown(f'<div class="concept-title"><h2>{display_name}</h2></div>', unsafe_allow_html=True)

    if parsed.category:
        st.caption(f"类别：{parsed.category}")

    display_answer = _strip_technical_blocks(parsed.raw_answer)
    if display_answer:
        st.markdown("### 大模型结构化讲解")
        st.markdown(display_answer)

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


def render_visualization(parsed: ParsedConcept, neighbor_count: int = 3, concept_hint: str = "") -> None:
    st.subheader("可视化展示")
    visualization_data, used_fallback = resolve_knn_visualization_data(
        parsed.visualization_data,
        parsed.raw_answer,
        concept_hint=concept_hint,
    )

    if visualization_data:
        if used_fallback:
            st.warning("模型回答没有包含可绘图坐标点，当前使用 KNN 教学示例数据生成可视化。")
        st.plotly_chart(
            build_knn_figure(visualization_data, neighbor_count=neighbor_count),
            use_container_width=True,
            config={"displayModeBar": True, "scrollZoom": True},
        )
        new_point = visualization_data.get("new_point", {})
        predicted_label = new_point.get("predicted_label") or new_point.get("label")
        if predicted_label:
            st.success(f"预测类别：{predicted_label}")
        return

    if parsed.mermaid_code:
        render_mermaid(parsed.mermaid_code)
        return

    local_figure = build_concept_flow_figure(concept_hint)
    if local_figure is not None:
        st.info("模型回答没有包含可用图表数据，当前显示本地交互式教学图。")
        st.plotly_chart(
            local_figure,
            use_container_width=True,
            config={"displayModeBar": True, "scrollZoom": True},
        )
        return

    st.markdown(
        '<div class="status-note">当前结果没有包含已支持的可视化数据。你可以切换到“Mermaid 结构图”模式，或让模型在回答中追加 Mermaid.js 代码块。</div>',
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


def _strip_technical_blocks(text: str) -> str:
    without_json = re.sub(r"```(?:json|mermaid)\s*.*?```", "", text, flags=re.DOTALL | re.IGNORECASE)
    return without_json.strip()
