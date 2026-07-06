"""Visualization helpers for AI concept outputs."""

from __future__ import annotations

from collections import defaultdict
import math
from typing import Any


def has_knn_visualization(data: dict[str, Any]) -> bool:
    sample_points = data.get("sample_points")
    new_point = data.get("new_point")
    return isinstance(sample_points, list) and len(sample_points) > 0 and isinstance(new_point, dict)


def resolve_knn_visualization_data(data: dict[str, Any], raw_answer: str) -> tuple[dict[str, Any], bool]:
    if has_knn_visualization(data):
        return data, False

    lowered = raw_answer.lower()
    knn_terms = ("knn", "k-nearest", "k nearest", "k近邻", "k-近邻", "最近邻")
    if any(term in lowered for term in knn_terms):
        return _fallback_knn_visualization_data(), True
    return data, False


def resolve_mermaid_visualization_code(
    existing_code: str,
    concept_hint: str = "",
    raw_answer: str = "",
    algorithm_name: str = "",
) -> tuple[str, bool]:
    if existing_code.strip():
        return existing_code.strip(), False

    text = f"{concept_hint}\n{algorithm_name}\n{raw_answer}".lower()
    if _contains_any(text, ("决策树", "decision tree")):
        return (
            """
graph TD
    A[根节点：选择最能区分类别的特征] --> B{条件判断}
    B -->|满足条件| C[子节点：继续划分样本]
    B -->|不满足条件| D[另一分支：进入其他子集]
    C --> E[叶节点：输出类别或预测值]
    D --> F[叶节点：输出类别或预测值]
""".strip(),
            True,
        )

    if _contains_any(text, ("反向传播", "backprop", "back propagation", "back-propagation")):
        return (
            """
graph TD
    A[前向计算：得到预测值] --> B[计算损失函数]
    B --> C[按链式法则计算梯度]
    C --> D[从输出端向前传播误差信号]
    D --> E[更新参数]
    E --> A
""".strip(),
            True,
        )

    if _contains_any(text, ("cnn", "卷积神经网络", "卷积核", "卷积")):
        return (
            """
graph TD
    A[图像或特征输入] --> B[卷积核滑动扫描]
    B --> C[生成特征图]
    C --> D[池化降低维度]
    D --> E[分类或识别输出]
""".strip(),
            True,
        )

    if _contains_any(text, ("a*", "a star", "a-star", "astar", "启发式搜索")):
        return (
            """
graph TD
    A[起点] --> B[OPEN: 待扩展节点]
    B --> C[计算每个节点 f=g+h]
    C --> D{选择最小 f 值节点}
    D --> E[CLOSED: 已扩展集合]
    E --> F{是否到达目标}
    F -->|否| B
    F -->|是| G[输出最优路径]
""".strip(),
            True,
        )

    if _contains_any(text, ("minimax", "α-β", "alpha-beta", "博弈", "剪枝")):
        return (
            """
graph TD
    A[MAX: 选择最大收益] --> B[MIN: 对手选择最小收益]
    A --> C[MIN: 对手选择最小收益]
    B --> D[叶子估值 3]
    B --> E[叶子估值 5]
    C --> F[叶子估值 2]
    C --> G[α-β 剪枝: 跳过无意义分支]
    D --> H[回传最优值]
    E --> H
    F --> H
""".strip(),
            True,
        )

    if _contains_any(text, ("过拟合", "欠拟合", "overfitting", "underfitting")):
        return (
            """
graph TD
    A[欠拟合: 模型过简单] --> B[训练误差高]
    A --> C[测试误差高]
    D[正常拟合: 捕捉主要规律] --> E[训练/测试误差较低且接近]
    F[过拟合: 记住噪声] --> G[训练误差低]
    F --> H[测试误差高]
    H --> I[缓解: 正则化/更多数据/早停/降低复杂度]
""".strip(),
            True,
        )

    if _contains_any(text, ("peas", "智能体", "agent")):
        return (
            """
graph TD
    A[PEAS 智能体描述框架] --> B[P: Performance 性能指标]
    A --> C[E: Environment 环境]
    A --> D[A: Actuator 执行器]
    A --> E[S: Sensor 传感器]
    E --> F[感知环境状态]
    F --> G[智能体决策]
    G --> D
    D --> C
""".strip(),
            True,
        )

    if _contains_any(text, ("rag", "检索增强", "retrieval augmented", "向量数据库", "embedding")):
        return (
            """
graph TD
    A[课程文档分块] --> B[Embedding 向量化]
    B --> C[写入向量库]
    D[用户问题] --> E[问题向量化]
    E --> F[向量库检索相关片段]
    C --> F
    F --> G[检索上下文 + Prompt]
    G --> H[LLM 生成课程化回答]
""".strip(),
            True,
        )

    if _contains_any(text, ("prompt 工程", "prompt engineering", "提示词工程", "prompt")):
        return (
            """
graph TD
    A[明确任务目标] --> B[补充背景与约束]
    B --> C[指定输出格式]
    C --> D[观察模型回答]
    D --> E[迭代优化提示词]
""".strip(),
            True,
        )

    return "", False


def build_knn_figure(data: dict[str, Any], neighbor_count: int = 3):
    """Build a Plotly scatter chart for KNN-style visualization data."""

    import plotly.graph_objects as go

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for point in data.get("sample_points", []):
        if not isinstance(point, dict):
            continue
        label = str(point.get("label", "未标注类别"))
        grouped[label].append(point)

    fig = go.Figure()
    palette = ["#7dd3fc", "#ff3d77", "#a78bfa", "#ff9d3c", "#34d399", "#f72585"]

    for index, (label, points) in enumerate(grouped.items()):
        fig.add_trace(
            go.Scatter(
                x=[point.get("x") for point in points],
                y=[point.get("y") for point in points],
                mode="markers",
                name=label,
                marker={
                    "size": 12,
                    "color": palette[index % len(palette)],
                    "line": {"width": 1, "color": "#0a0a0b"},
                },
                hovertemplate="x=%{x}<br>y=%{y}<extra>" + label + "</extra>",
            )
        )

    new_point = data.get("new_point", {})
    neighbors = _nearest_neighbors(data.get("sample_points", []), new_point, neighbor_count)
    if neighbors:
        line_x: list[Any] = []
        line_y: list[Any] = []
        for point in neighbors:
            line_x.extend([new_point.get("x"), point.get("x"), None])
            line_y.extend([new_point.get("y"), point.get("y"), None])
        fig.add_trace(
            go.Scatter(
                x=line_x,
                y=line_y,
                mode="lines",
                name=f"最近 {len(neighbors)} 个邻居",
                line={"color": "#e0aeff", "width": 2, "dash": "dot"},
                hoverinfo="skip",
            )
        )

    predicted_label = str(new_point.get("predicted_label") or new_point.get("label") or "未知")
    fig.add_trace(
        go.Scatter(
            x=[new_point.get("x")],
            y=[new_point.get("y")],
            mode="markers",
            name=f"待分类样本 -> {predicted_label}",
            marker={
                "size": 20,
                "symbol": "star",
                "color": "#ff9d3c",
                "line": {"width": 2, "color": "#ffffff"},
            },
            hovertemplate="x=%{x}<br>y=%{y}<extra>预测类别: " + predicted_label + "</extra>",
        )
    )

    fig.update_layout(
        height=480,
        margin={"l": 20, "r": 20, "t": 45, "b": 20},
        title="KNN 分类过程可视化",
        xaxis_title=str(data.get("x_axis_label") or "特征 1"),
        yaxis_title=str(data.get("y_axis_label") or "特征 2"),
        legend_title="样本类别",
        plot_bgcolor="#151821",
        paper_bgcolor="#0f1117",
        font={"color": "#f8fafc"},
        hovermode="closest",
        dragmode="zoom",
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.12)", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.12)", zeroline=False)
    return fig


def _nearest_neighbors(points: list[Any], new_point: dict[str, Any], neighbor_count: int) -> list[dict[str, Any]]:
    if not isinstance(new_point, dict):
        return []
    try:
        new_x = float(new_point.get("x"))
        new_y = float(new_point.get("y"))
    except (TypeError, ValueError):
        return []

    distances: list[tuple[float, dict[str, Any]]] = []
    for point in points:
        if not isinstance(point, dict):
            continue
        try:
            point_x = float(point.get("x"))
            point_y = float(point.get("y"))
        except (TypeError, ValueError):
            continue
        distances.append((math.dist((new_x, new_y), (point_x, point_y)), point))

    distances.sort(key=lambda item: item[0])
    return [point for _, point in distances[: max(0, neighbor_count)]]


def _fallback_knn_visualization_data() -> dict[str, Any]:
    return {
        "x_axis_label": "特征 1",
        "y_axis_label": "特征 2",
        "sample_points": [
            {"x": 1.0, "y": 1.2, "label": "A 类"},
            {"x": 1.3, "y": 1.5, "label": "A 类"},
            {"x": 1.8, "y": 1.1, "label": "A 类"},
            {"x": 4.1, "y": 3.7, "label": "B 类"},
            {"x": 4.6, "y": 4.4, "label": "B 类"},
            {"x": 5.0, "y": 3.9, "label": "B 类"},
        ],
        "new_point": {"x": 2.1, "y": 1.7, "predicted_label": "A 类"},
    }


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)
