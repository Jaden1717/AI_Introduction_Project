# Five Concept Visualization Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Keep the original five concept choices while giving plain-Markdown responses a correct concept title and every concept a reliable local interactive visualization.

**Architecture:** Add pure helpers for display-name fallback and concept-specific Plotly flow figures, then pass the selected sidebar concept into the existing render functions. Backend KNN data and explicit Mermaid remain supported; local Plotly figures cover missing non-KNN visualization data without network dependencies.

**Tech Stack:** Python 3, Streamlit, Plotly, unittest

## Global Constraints

- Keep exactly: KNN 分类、决策树、反向传播、CNN 卷积、Prompt 工程.
- Do not change the backend `/ask` contract, request settings, or API key handling.
- Preserve the existing KNN Plotly scatter behavior.
- Do not require backend JSON or Mermaid output.
- Do not modify unrelated UI, prompt, timeout, `.gitignore`, or `data` files.

---

### Task 1: Concept title fallback

**Files:**
- Modify: `src/response_parser.py`
- Modify: `src/ui_components.py`
- Modify: `app.py`
- Test: `tests/test_response_parser.py`

**Interfaces:**
- Consumes: `ParsedConcept.algorithm_name`, selected concept string from `st.session_state.selected_concept`.
- Produces: `resolve_display_name(parsed_name: str, concept_hint: str) -> str`; `render_concept(parsed, concept_hint="")`.

- [ ] **Step 1: Write failing tests for fallback and structured-name priority**

```python
from src.response_parser import resolve_display_name

def test_unrecognized_name_falls_back_to_selected_concept(self):
    self.assertEqual(resolve_display_name("未识别结构化概念", "决策树"), "决策树")

def test_structured_name_has_priority_over_selected_concept(self):
    self.assertEqual(resolve_display_name("Decision Tree", "决策树"), "Decision Tree")
```

- [ ] **Step 2: Run the focused tests and verify RED**

Run: `python -m unittest tests.test_response_parser -v`

Expected: import failure because `resolve_display_name` does not exist.

- [ ] **Step 3: Add the minimal pure helper and connect the selected concept**

```python
FALLBACK_CONCEPT_NAMES = {"", "未识别结构化概念", "未命名概念"}

def resolve_display_name(parsed_name: str, concept_hint: str) -> str:
    name = str(parsed_name or "").strip()
    hint = str(concept_hint or "").strip()
    if name in FALLBACK_CONCEPT_NAMES and hint:
        return hint
    return name or "未命名概念"
```

Update `render_concept` to call this helper, and update `_display_payload` to pass `st.session_state.selected_concept` to both `render_concept` and `render_visualization`.

- [ ] **Step 4: Run focused tests and verify GREEN**

Run: `python -m unittest tests.test_response_parser -v`

Expected: all response parser tests pass.

- [ ] **Step 5: Commit the title fallback**

```bash
git add src/response_parser.py src/ui_components.py app.py tests/test_response_parser.py
git commit -m "fix: use selected concept for fallback title"
```

### Task 2: Local Plotly flow figures

**Files:**
- Modify: `src/visualizations.py`
- Test: `tests/test_visualizations.py`

**Interfaces:**
- Consumes: selected concept text.
- Produces: `build_concept_flow_figure(concept_hint: str) -> plotly.graph_objects.Figure | None`.

- [ ] **Step 1: Write failing tests for all four non-KNN concepts and unknown input**

```python
def test_builds_local_flow_figure_for_each_non_knn_concept(self):
    for concept in ("决策树", "反向传播", "CNN 卷积", "Prompt 工程"):
        with self.subTest(concept=concept):
            figure = build_concept_flow_figure(concept)
            self.assertIsNotNone(figure)
            self.assertGreaterEqual(len(figure.data), 2)
            self.assertEqual(figure.layout.dragmode, "pan")

def test_unknown_concept_has_no_local_flow_figure(self):
    self.assertIsNone(build_concept_flow_figure("未知概念"))
```

- [ ] **Step 2: Run focused tests and verify RED**

Run: `python -m unittest tests.test_visualizations -v`

Expected: import failure because `build_concept_flow_figure` does not exist.

- [ ] **Step 3: Define compact local graph specifications**

Add one mapping containing each concept's title, node labels, hover explanations, positions, and directed edges. Resolve aliases using the existing Chinese and English terms already used by `resolve_mermaid_visualization_code`.

- [ ] **Step 4: Build the minimal Plotly figure**

Create one line trace for edges and one marker/text trace for nodes. Configure `hoverinfo`, `dragmode="pan"`, dark transparent backgrounds, stable height, hidden axes, margins, and `uirevision` so zoom state remains stable across Streamlit reruns.

- [ ] **Step 5: Run focused tests and verify GREEN**

Run: `python -m unittest tests.test_visualizations -v`

Expected: all visualization tests pass.

- [ ] **Step 6: Commit local flow figures**

```bash
git add src/visualizations.py tests/test_visualizations.py
git commit -m "feat: add local plotly concept diagrams"
```

### Task 3: Visualization render priority and regression checks

**Files:**
- Modify: `src/ui_components.py`
- Test: `tests/test_feature_cards.py`
- Test: `tests/test_visualizations.py`

**Interfaces:**
- Consumes: parsed backend result and selected concept passed as `concept_hint`.
- Produces: render priority of backend KNN data, explicit backend Mermaid, local Plotly fallback, then unsupported notice.

- [ ] **Step 1: Add a failing source-level integration test**

```python
def test_visualization_renderer_uses_local_plotly_fallback(self):
    source = Path("src/ui_components.py").read_text(encoding="utf-8")
    self.assertIn("build_concept_flow_figure", source)
    self.assertIn("config={\"displayModeBar\": True, \"scrollZoom\": True}", source)
```

Also assert `list(EXAMPLE_QUESTIONS)` equals the exact five-item list from Global Constraints.

- [ ] **Step 2: Run affected tests and verify RED**

Run: `python -m unittest tests.test_feature_cards tests.test_visualizations -v`

Expected: failure because the renderer does not call the local Plotly fallback.

- [ ] **Step 3: Implement render priority**

After KNN data handling, render `parsed.mermaid_code` only when the backend explicitly supplied it. Otherwise call `build_concept_flow_figure(concept_hint)` and display it with Plotly's mode bar and scroll zoom enabled. Preserve the existing unsupported notice as the final branch.

- [ ] **Step 4: Run all tests and syntax checks**

Run: `python -m unittest discover -s tests -v`

Expected: all tests pass.

Run: `python -m py_compile app.py src/api_client.py src/examples.py src/prompt_builder.py src/response_parser.py src/ui_components.py src/visualizations.py`

Expected: exit code 0 with no output.

- [ ] **Step 5: Restart and verify Streamlit**

Restart `python -m streamlit run app.py --server.port 8501 --server.headless true`, request `http://localhost:8501`, and verify HTTP 200. Manually select each of the five concepts and confirm the title and visualization tab render without requiring backend visualization data.

- [ ] **Step 6: Commit integration changes**

```bash
git add src/ui_components.py tests/test_feature_cards.py tests/test_visualizations.py
git commit -m "fix: render five concept visualizations reliably"
```

