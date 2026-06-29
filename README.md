# AI 概念可视化学习系统

这是《人工智能导论》期末大作业的前端 MVP。系统面向初学者，支持输入 KNN、决策树、神经网络、CNN、反向传播等 AI 概念，通过后端大模型接口生成解释，并在前端展示结构化说明和可视化图表。

## 项目架构

```text
用户输入 AI 概念
  -> Streamlit 前端
  -> 队友 Flask 后端 /ask
  -> Qwen/公开 LLM
  -> 返回 answer
  -> 前端解析文本或 JSON
  -> 展示解释、步骤、优缺点和可视化结果
```

前端不直接保存或调用大模型 API Key。模型密钥、模型名称和阿里云百炼配置由后端服务维护。

## 目录说明

```text
app.py                    Streamlit 主入口
src/api_client.py          后端请求封装
src/response_parser.py     解析后端 answer 字段
src/visualizations.py      KNN 可视化图表
src/examples.py            示例问题和本地演示数据
src/ui_components.py       页面展示组件
tests/                     核心逻辑测试
docs/test_cases.md         演示和报告可用的测试样例
data/                      本地资料和队友交接文档，不上传远程仓库
```

## 安装依赖

建议在虚拟环境中安装：

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

如果只是在当前 Python 环境中运行，也可以直接执行：

```powershell
python -m pip install -r requirements.txt
```

## 配置后端地址

复制 `.env.example` 为 `.env`，按实际情况修改：

```text
BACKEND_URL=http://10.40.8.177:5000/ask
```

也可以在 Streamlit 页面左侧边栏直接输入后端地址。

注意：队友文档说明该地址需要在同一个局域网下访问。如果无法连接，请先确认后端同学的 Flask 服务正在运行，并且双方连接同一个 WiFi。

## 启动前端

```powershell
python -m streamlit run app.py
```

浏览器打开 Streamlit 给出的本地地址即可使用。

## 使用方式

1. 在输入框中填写问题，例如“请解释 KNN 算法，并返回适合可视化的结构化 JSON。”
2. 在侧边栏选择概念、调整 KNN 的 K 值和请求超时时间。
3. 可以先点击“检测后端连通性”，确认队友 Flask 服务是否可达。
4. 点击“调用后端生成”。
5. 如果后端返回结构化 JSON，页面会展示算法名称、核心思想、关键步骤、优点、局限和 KNN 交互式散点图。
6. 如果后端只返回普通文本，页面会展示 Markdown 解释，并提示当前没有可视化数据。
7. 后端暂时不可用时，可以点击“使用本地 KNN 示例”查看前端展示效果。

## 前端界面能力

- 侧边栏作为全局控制中枢：概念选择、后端地址、超时时间、K 值、可视化模式。
- 主界面使用卡片式布局和 Tabs：概念解析、交互式可视化、调试与测试记录分区展示。
- 调用后端时显示加载动画，完成后显示 Toast 提示。
- 注入自定义 CSS：隐藏 Streamlit 默认菜单、顶部 Header 和 Footer；统一现代科技风配色、圆角、阴影和间距。
- Plotly 图表支持 Hover、Zoom、图例点击切换，并为 KNN 新样本绘制最近邻连线。

## 后端返回格式建议

前端会把用户问题包装为教学 Prompt，要求大模型按 Markdown 输出以下结构：

```markdown
## 📌 核心定义
一句话概括概念。

## ⚙️ 运行机制
分步骤拆解逻辑，涉及数学内容时使用 LaTeX，例如 $d(x_i, x_j)$。

## 💡 典型应用场景
举例说明。
```

前端兼容普通文本，但为了展示可视化效果，建议后端 Prompt 尽量在 Markdown 后追加如下 JSON 代码块：

```json
{
  "algorithm_name": "KNN",
  "category": "监督学习 / 分类算法",
  "core_idea": "根据最近的 K 个邻居投票分类。",
  "key_steps": ["计算距离", "选择近邻", "投票分类"],
  "advantages": ["直观易懂"],
  "disadvantages": ["预测时计算量较大"],
  "visualization_data": {
    "x_axis_label": "特征 1",
    "y_axis_label": "特征 2",
    "sample_points": [{"x": 1, "y": 2, "label": "A 类"}],
    "new_point": {"x": 2.5, "y": 2.5, "predicted_label": "A 类"}
  }
}
```

如果是神经网络、决策树、CNN 或系统架构类概念，也可以让模型追加 Mermaid 代码块：

```mermaid
graph TD
    A[输入层] --> B[隐藏层]
    B --> C[输出层]
```

## 运行测试

```powershell
python -m unittest discover -s tests -v
python -m py_compile app.py src\api_client.py src\response_parser.py src\visualizations.py src\examples.py src\ui_components.py
```

## 当前 MVP 范围

- 已支持 Streamlit 页面输入和展示。
- 已支持调用队友 Flask 后端。
- 已支持 JSON 字符串、Markdown JSON、普通文本三种回答解析。
- 已支持 Markdown + LaTeX 教学解释的前端渲染。
- 已支持 KNN 二维样本点交互式可视化，包括 Hover、Zoom、图例切换和近邻连线。
- 已支持 Mermaid 结构图代码块的前端渲染。
- 已支持后端连通性检测。
- 已支持本地演示数据，方便后端不可用时录屏。

暂未实现 RAG 知识库、用户登录、学习记录持久化，也暂未为每一种 AI 概念定制独立动画。
