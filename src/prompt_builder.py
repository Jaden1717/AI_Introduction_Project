"""Prompt templates for structured AI concept teaching answers."""

from __future__ import annotations


def build_teaching_prompt(concept: str, k_value: int = 3, visualization_mode: str = "自动") -> str:
    clean_concept = concept.strip()
    if not clean_concept:
        raise ValueError("concept must not be empty.")
    visualization_instruction = _visualization_instruction(clean_concept, k_value, visualization_mode)

    return f"""
你是《人工智能导论》课程的教学助教，请面向初学者解释用户提出的 AI 概念。

用户概念或问题：{clean_concept}

你必须回答用户输入的具体概念，不要擅自改成其他算法，也不要泛化成上位概念。

请严格遵循以下输出要求：

1. 必须使用 Markdown 结构输出，且必须包含这三个一级内容块：

## 📌 核心定义
用一句话概括概念，语言要准确、简洁、适合初学者。

## ⚙️ 运行机制
用有序列表分步骤拆解逻辑。涉及数学原理、距离、概率、梯度、损失函数或推导时，必须使用标准 LaTeX 语法，例如 `$d(x_i, x_j)$` 或 `$$L = \\sum_i (y_i - \\hat{{y}}_i)^2$$`。

## 💡 典型应用场景
给出 2-3 个真实学习或教学场景中的例子，并说明为什么适合该概念。

2. 如果概念适合可视化，请在 Markdown 后追加一个独立 JSON 代码块。JSON 字段名必须严格使用下面这些英文字段，不要使用中文字段名：
`"algorithm_name"`, `"category"`, `"core_idea"`, `"key_steps"`, `"advantages"`, `"disadvantages"`, `"visualization_data"`。

3. 可视化要求：
{visualization_instruction}

4. 如果是神经网络、决策树、CNN 或系统架构类概念，请额外给出 Mermaid.js 代码块，例如：
```mermaid
graph TD
    A[输入层] --> B[隐藏层]
    B --> C[输出层]
```

5. 不要输出与课程无关的寒暄，不要编造不存在的课程资料来源。
""".strip()


def _visualization_instruction(concept: str, k_value: int, visualization_mode: str) -> str:
    lowered = concept.lower()
    if any(term in lowered for term in ("knn", "k近邻", "k-近邻", "k nearest", "k-nearest", "最近邻")):
        return f"""
- 本问题是 K 近邻相关概念，请让 `visualization_data` 包含：
  `"x_axis_label"`, `"y_axis_label"`, `"sample_points"`, `"new_point"`。
- `sample_points` 必须至少包含 6 个二维点，每个点必须包含 `"x"`, `"y"`, `"label"`。
- `new_point` 必须包含 `"x"`, `"y"`, `"predicted_label"`。
- 当前前端 K 值为 K = {k_value}，可视化模式为：{visualization_mode}。
""".strip()

    return """
- 如果该概念适合结构图，请优先输出 Mermaid.js 代码块。
- 如果该概念不适合二维散点图，不要编造分类样本坐标点。
""".strip()
