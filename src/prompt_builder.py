"""Prompt templates for structured AI concept teaching answers."""

from __future__ import annotations


PROMPT_TEMPLATE_VERSION = "concept-scoped-v5"


def build_teaching_prompt(concept: str, k_value: int = 3, visualization_mode: str = "自动") -> str:
    clean_concept = concept.strip()
    if not clean_concept:
        raise ValueError("concept must not be empty.")
    target_concept = _infer_target_concept(clean_concept)
    prompt_question = _prompt_question_for_target(clean_concept, target_concept)
    visualization_instruction = _visualization_instruction(clean_concept, k_value, visualization_mode)

    return f"""
你是《人工智能导论》课程的教学助教，请面向初学者解释用户提出的 AI 概念。

Prompt 模板版本：{PROMPT_TEMPLATE_VERSION}
目标概念：{target_concept}
用户概念或问题：{prompt_question}

你必须回答用户输入的具体概念，并且只回答“{target_concept}”这个目标概念。用户问题里的其他词只作为背景信息，不要把背景词当成回答主题。
结构化 JSON 的 `"algorithm_name"` 必须填写“{target_concept}”或它的常见中英文同义名，不得填写其他概念名称。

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

4. 如果输出 Mermaid.js 代码块，图中节点必须围绕用户当前概念本身，不要复用其他算法或其他概念的模板。

5. 不要输出与课程无关的寒暄，不要编造不存在的课程资料来源。
""".strip()


def _visualization_instruction(concept: str, k_value: int, visualization_mode: str) -> str:
    lowered = concept.lower()
    if _contains_any(lowered, ("knn", "k近邻", "k-近邻", "k nearest", "k-nearest", "最近邻")):
        return f"""
- 本问题是 K 近邻相关概念，请让 `visualization_data` 包含：
  `"x_axis_label"`, `"y_axis_label"`, `"sample_points"`, `"new_point"`。
- `sample_points` 必须至少包含 6 个二维点，每个点必须包含 `"x"`, `"y"`, `"label"`。
- `new_point` 必须包含 `"x"`, `"y"`, `"predicted_label"`。
- 当前前端 K 值为 K = {k_value}，可视化模式为：{visualization_mode}。
""".strip()

    if _contains_any(lowered, ("决策树", "decision tree")):
        return """
- 本问题适合用 Mermaid.js 展示树状判断流程。
- Mermaid 图请围绕当前概念组织为：根节点 --> 条件判断 --> 分支 --> 叶节点。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("反向传播", "backprop", "back propagation", "back-propagation")):
        return """
- 本问题适合用 Mermaid.js 展示训练中的梯度传播流程。
- Mermaid 图请围绕当前概念组织为：前向计算 --> 损失函数 --> 计算梯度 --> 参数更新。
- 公式请使用 LaTeX 展示链式法则和梯度更新。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("cnn", "卷积")):
        return """
- 本问题适合用 Mermaid.js 展示卷积特征提取流程。
- Mermaid 图请围绕当前概念组织为：图像输入 --> 卷积核扫描 --> 特征图 --> 池化 --> 分类输出。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("a*", "a star", "a-star", "astar", "启发式搜索")):
        return """
- 本问题适合用 Mermaid.js 展示搜索树和节点扩展顺序。
- 必须解释评估函数 f(n)=g(n)+h(n)，并说明 g(n)、h(n)、OPEN、CLOSED 的含义。
- Mermaid 图请围绕当前概念组织为：起点 --> OPEN 候选节点 --> 选择最小 f 值节点 --> CLOSED 已扩展集合 --> 目标。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("minimax", "α-β", "alpha-beta", "博弈", "剪枝")):
        return """
- 本问题适合用 Mermaid.js 展示 MAX/MIN 轮流选择的博弈树。
- 必须解释 MAX 最大化收益、MIN 最小化收益，以及 α-β 剪枝如何跳过无意义分支。
- Mermaid 图请围绕当前概念组织为：MAX 节点 --> MIN 节点 --> 叶子估值 --> 回传最优值 --> 剪枝。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("过拟合", "欠拟合", "overfitting", "underfitting")):
        return """
- 本问题适合用 Mermaid.js 展示三种拟合状态的对比。
- Mermaid 图请围绕当前概念组织为：欠拟合 --> 正常拟合 --> 过拟合，并解释训练误差和测试误差的差异。
- 回答中请包含缓解方案：正则化、增加训练数据、早停、降低模型复杂度。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("peas", "智能体", "agent")):
        return """
- 本问题适合用 Mermaid.js 展示 PEAS 四要素关系。
- Mermaid 图请围绕当前概念组织为：Performance 性能指标、Environment 环境、Actuator 执行器、Sensor 传感器。
- 请用一个课堂案例说明四要素如何对应。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("rag", "检索增强", "retrieval augmented", "向量数据库", "embedding")):
        return """
- 本问题适合用 Mermaid.js 展示 RAG 检索增强生成流程。
- Mermaid 图请围绕当前概念组织为：文档分块 --> Embedding 向量化 --> 向量库检索 --> 检索上下文 + Prompt --> LLM 生成回答。
- 必须说明 RAG 为什么能限制模型输出范围、减少幻觉。
- 不要加入其他算法或无关示例。
""".strip()

    if _contains_any(lowered, ("神经网络", "neural network", "神经元")):
        return """
- 本问题适合用 Mermaid.js 展示层级结构。
- Mermaid 图请围绕当前概念组织为：输入层 --> 隐藏层 --> 输出层，并解释权重、偏置和激活函数。
- 不要加入其他算法或无关示例。
""".strip()

    return """
- 如果该概念适合结构图，请用 Mermaid.js 表达当前用户概念本身。
- 不要引用其他算法或示例概念。
- 如果该概念不适合二维散点图，不要编造分类样本坐标点。
""".strip()


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)


def _infer_target_concept(concept: str) -> str:
    lowered = concept.lower()
    concept_rules = (
        ("KNN", ("knn", "k近邻", "k-近邻", "k nearest", "k-nearest", "最近邻")),
        ("决策树", ("决策树", "decision tree")),
        ("反向传播", ("反向传播", "backprop", "back propagation", "back-propagation")),
        ("CNN 卷积", ("cnn", "卷积神经网络", "卷积核", "卷积")),
        ("A* 搜索", ("a*", "a star", "a-star", "astar", "启发式搜索")),
        ("Minimax 博弈", ("minimax", "α-β", "alpha-beta", "博弈", "剪枝")),
        ("过拟合与欠拟合", ("过拟合", "欠拟合", "overfitting", "underfitting")),
        ("PEAS 智能体", ("peas", "智能体", "agent")),
        ("RAG 检索增强", ("rag", "检索增强", "retrieval augmented", "向量数据库", "embedding")),
        ("Prompt 工程", ("prompt 工程", "prompt engineering", "提示词工程", "prompt")),
    )
    for target, terms in concept_rules:
        if _contains_any(lowered, terms):
            return target
    return concept.strip()


def _prompt_question_for_target(concept: str, target_concept: str) -> str:
    if target_concept != concept.strip():
        return target_concept
    return concept.strip()
