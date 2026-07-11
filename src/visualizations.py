"""Visualization helpers for AI concept outputs."""

from __future__ import annotations

from collections import defaultdict
import math
from typing import Any


CONCEPT_FLOW_SPECS = {
    "decision_tree": {
        "aliases": ("决策树", "decision tree"),
        "title": "决策树：从条件判断到预测结果",
        "nodes": (
            ("root", "根节点", "选择信息增益较高的特征作为第一次划分。", 0.0, 2.0),
            ("test", "条件判断", "根据特征阈值将样本分配到不同分支。", 0.0, 1.0),
            ("left", "满足条件", "进入满足当前判断条件的样本子集。", -1.0, 0.0),
            ("right", "不满足条件", "进入不满足当前判断条件的样本子集。", 1.0, 0.0),
            ("leaf_a", "叶节点 A", "输出该分支对应的类别或预测值。", -1.0, -1.0),
            ("leaf_b", "叶节点 B", "输出另一分支对应的类别或预测值。", 1.0, -1.0),
        ),
        "edges": (("root", "test"), ("test", "left"), ("test", "right"), ("left", "leaf_a"), ("right", "leaf_b")),
    },
    "backpropagation": {
        "aliases": ("反向传播", "backprop", "back propagation", "back-propagation"),
        "title": "反向传播：误差与梯度如何流动",
        "nodes": (
            ("forward", "前向计算", "输入经过网络得到预测结果。", 0.0, 0.0),
            ("loss", "计算损失", "比较预测值与真实值，得到损失函数。", 1.2, 0.0),
            ("gradient", "计算梯度", "利用链式法则计算损失对参数的梯度。", 2.4, 0.0),
            ("backward", "反向传递", "梯度从输出端向前逐层传播。", 1.8, -1.2),
            ("update", "更新参数", "按学习率调整权重和偏置。", 0.6, -1.2),
        ),
        "edges": (("forward", "loss"), ("loss", "gradient"), ("gradient", "backward"), ("backward", "update"), ("update", "forward")),
    },
    "cnn": {
        "aliases": ("cnn", "卷积神经网络", "卷积核", "卷积"),
        "title": "CNN 卷积：从图像到特征",
        "nodes": (
            ("input", "图像输入", "输入由像素或上一层特征图组成。", 0.0, 0.0),
            ("kernel", "卷积核扫描", "卷积核在局部区域滑动并执行加权求和。", 1.2, 0.0),
            ("feature", "生成特征图", "不同卷积核提取边缘、纹理等局部模式。", 2.4, 0.0),
            ("pool", "池化降维", "压缩空间尺寸并保留主要响应。", 3.6, 0.0),
            ("output", "分类输出", "高层特征用于分类或识别任务。", 4.8, 0.0),
        ),
        "edges": (("input", "kernel"), ("kernel", "feature"), ("feature", "pool"), ("pool", "output")),
    },
    "prompt_engineering": {
        "aliases": ("prompt 工程", "prompt engineering", "提示词工程", "prompt"),
        "title": "Prompt 工程：约束、生成与迭代",
        "nodes": (
            ("goal", "明确目标", "说明模型需要完成的具体任务。", 0.0, 0.0),
            ("context", "补充上下文", "提供角色、背景、受众和必要知识。", 1.2, 0.0),
            ("format", "限定格式", "约束输出结构、字段和表达方式。", 2.4, 0.0),
            ("answer", "观察回答", "检查准确性、完整性和格式遵循情况。", 3.6, 0.0),
            ("iterate", "迭代优化", "根据结果修改指令并再次测试。", 1.8, -1.2),
        ),
        "edges": (("goal", "context"), ("context", "format"), ("format", "answer"), ("answer", "iterate"), ("iterate", "goal")),
    },
}


def build_concept_flow_figure(concept_hint: str):
    """Build a local interactive teaching diagram for a supported concept."""

    import plotly.graph_objects as go

    lowered = str(concept_hint or "").lower()
    matched = next(
        ((key, spec) for key, spec in CONCEPT_FLOW_SPECS.items() if _contains_any(lowered, spec["aliases"])),
        None,
    )
    if matched is None:
        return None

    key, spec = matched
    nodes = {node[0]: node for node in spec["nodes"]}
    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    annotations: list[dict[str, Any]] = []
    for source_id, target_id in spec["edges"]:
        source = nodes[source_id]
        target = nodes[target_id]
        edge_x.extend([source[3], target[3], None])
        edge_y.extend([source[4], target[4], None])
        annotations.append(
            {
                "x": target[3],
                "y": target[4],
                "ax": source[3],
                "ay": source[4],
                "xref": "x",
                "yref": "y",
                "axref": "x",
                "ayref": "y",
                "showarrow": True,
                "arrowhead": 2,
                "arrowsize": 1,
                "arrowwidth": 1.5,
                "arrowcolor": "rgba(125, 211, 252, 0.72)",
            }
        )

    palette = ["#2962ff", "#ff3d77", "#06b6d4", "#a78bfa", "#ff9d3c", "#34d399"]
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line={"color": "rgba(125, 211, 252, 0.45)", "width": 2},
            hoverinfo="skip",
            showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[node[3] for node in spec["nodes"]],
            y=[node[4] for node in spec["nodes"]],
            mode="markers+text",
            text=[node[1] for node in spec["nodes"]],
            textposition="bottom center",
            hovertext=[f"<b>{node[1]}</b><br>{node[2]}" for node in spec["nodes"]],
            hoverinfo="text",
            marker={
                "size": 34,
                "color": [palette[index % len(palette)] for index, _ in enumerate(spec["nodes"])],
                "line": {"width": 2, "color": "#f8fafc"},
            },
            textfont={"color": "#f8fafc", "size": 13},
            showlegend=False,
        )
    )
    figure.update_layout(
        title=spec["title"],
        height=480,
        margin={"l": 35, "r": 35, "t": 65, "b": 50},
        paper_bgcolor="#0f1117",
        plot_bgcolor="#0f1117",
        font={"color": "#f8fafc"},
        dragmode="pan",
        hovermode="closest",
        annotations=annotations,
        uirevision=f"concept-flow-{key}",
    )
    figure.update_xaxes(visible=False, fixedrange=False)
    figure.update_yaxes(visible=False, fixedrange=False, scaleanchor="x", scaleratio=1)
    return figure


def has_knn_visualization(data: dict[str, Any]) -> bool:
    sample_points = data.get("sample_points")
    new_point = data.get("new_point")
    return isinstance(sample_points, list) and len(sample_points) > 0 and isinstance(new_point, dict)


def resolve_knn_visualization_data(
    data: dict[str, Any],
    raw_answer: str,
    concept_hint: str = "",
) -> tuple[dict[str, Any], bool]:
    if has_knn_visualization(data):
        return data, False

    lowered = (concept_hint or raw_answer).lower()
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
