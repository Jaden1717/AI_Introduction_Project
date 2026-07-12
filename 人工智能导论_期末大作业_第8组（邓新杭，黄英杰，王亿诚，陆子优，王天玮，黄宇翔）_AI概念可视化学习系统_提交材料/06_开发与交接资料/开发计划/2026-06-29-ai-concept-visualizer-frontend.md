# AI Concept Visualizer Frontend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Streamlit MVP that calls the teammate's Flask LLM endpoint and renders AI concept explanations plus KNN visualization data.

**Architecture:** Keep model access behind the backend. The frontend has a small HTTP client, a defensive answer parser, Plotly visualization helpers, and a Streamlit page that can run with either the real backend or bundled demo data.

**Tech Stack:** Python, Streamlit, Plotly, pandas, pytest, standard-library HTTP testing fakes.

---

## File Structure

- Create `requirements.txt`: runtime and test dependencies.
- Create `.env.example`: safe example config for the backend URL.
- Create `app.py`: Streamlit page.
- Create `src/__init__.py`: package marker.
- Create `src/api_client.py`: backend request wrapper.
- Create `src/response_parser.py`: response normalization.
- Create `src/visualizations.py`: Plotly figures.
- Create `src/examples.py`: prompts and local demo JSON.
- Create `src/ui_components.py`: UI rendering helpers.
- Create `tests/test_response_parser.py`: parser tests.
- Create `tests/test_api_client.py`: client tests with fake sessions.
- Create `tests/test_visualizations.py`: figure tests.
- Create `README.md`: run instructions and project explanation.
- Create `docs/test_cases.md`: final report testing notes.

### Task 1: Parser

**Files:**
- Create: `src/response_parser.py`
- Test: `tests/test_response_parser.py`

- [ ] **Step 1: Write failing parser tests**

```python
from src.response_parser import ParsedConcept, parse_backend_payload


def test_parses_json_string_answer():
    payload = {
        "answer": '{"algorithm_name":"KNN","core_idea":"nearest neighbors","key_steps":["compute distance"],"visualization_data":{"sample_points":[{"x":1,"y":2,"label":"A"}],"new_point":{"x":2,"y":3,"predicted_label":"A"}}}'
    }

    parsed = parse_backend_payload(payload)

    assert isinstance(parsed, ParsedConcept)
    assert parsed.algorithm_name == "KNN"
    assert parsed.core_idea == "nearest neighbors"
    assert parsed.key_steps == ["compute distance"]
    assert parsed.visualization_data["new_point"]["predicted_label"] == "A"
    assert parsed.is_structured is True


def test_parses_markdown_fenced_json_answer():
    payload = {"answer": '```json\n{"algorithm_name":"决策树","core_idea":"逐层划分样本"}\n```'}

    parsed = parse_backend_payload(payload)

    assert parsed.algorithm_name == "决策树"
    assert parsed.core_idea == "逐层划分样本"
    assert parsed.is_structured is True


def test_plain_text_answer_becomes_fallback():
    payload = {"answer": "KNN 是一种基于距离的监督学习算法。"}

    parsed = parse_backend_payload(payload)

    assert parsed.algorithm_name == "未识别结构化概念"
    assert parsed.raw_answer == "KNN 是一种基于距离的监督学习算法。"
    assert parsed.is_structured is False


def test_missing_answer_raises_value_error():
    try:
        parse_backend_payload({"message": "ok"})
    except ValueError as exc:
        assert "answer" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
```

- [ ] **Step 2: Run parser tests and verify failure**

Run: `python -m pytest tests/test_response_parser.py -v`

Expected: tests fail because `src.response_parser` does not exist.

- [ ] **Step 3: Implement parser**

Create a dataclass `ParsedConcept` and a `parse_backend_payload(payload: dict) -> ParsedConcept` function. It should strip Markdown code fences, parse JSON strings when possible, and fall back to plain text.

- [ ] **Step 4: Run parser tests and verify pass**

Run: `python -m pytest tests/test_response_parser.py -v`

Expected: all parser tests pass.

### Task 2: Backend Client

**Files:**
- Create: `src/api_client.py`
- Test: `tests/test_api_client.py`

- [ ] **Step 1: Write failing client tests**

```python
from src.api_client import BackendClient, BackendClientError


class FakeResponse:
    def __init__(self, status_code=200, data=None, text=""):
        self.status_code = status_code
        self._data = data or {}
        self.text = text

    def json(self):
        return self._data


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def post(self, url, json, timeout):
        self.calls.append({"url": url, "json": json, "timeout": timeout})
        return self.response


def test_posts_question_to_backend():
    session = FakeSession(FakeResponse(data={"answer": "ok"}))
    client = BackendClient("http://localhost:5000/ask", session=session)

    result = client.ask("解释 KNN")

    assert result == {"answer": "ok"}
    assert session.calls[0]["json"] == {"question": "解释 KNN"}


def test_raises_on_http_error():
    session = FakeSession(FakeResponse(status_code=500, text="server error"))
    client = BackendClient("http://localhost:5000/ask", session=session)

    try:
        client.ask("解释 KNN")
    except BackendClientError as exc:
        assert "500" in str(exc)
    else:
        raise AssertionError("Expected BackendClientError")
```

- [ ] **Step 2: Run client tests and verify failure**

Run: `python -m pytest tests/test_api_client.py -v`

Expected: tests fail because `src.api_client` does not exist.

- [ ] **Step 3: Implement client**

Create `BackendClient` with dependency injection for the HTTP session. Use `requests.Session()` by default, send `{"question": question}`, and raise `BackendClientError` on network, HTTP, or JSON problems.

- [ ] **Step 4: Run client tests and verify pass**

Run: `python -m pytest tests/test_api_client.py -v`

Expected: all client tests pass.

### Task 3: KNN Visualization

**Files:**
- Create: `src/visualizations.py`
- Test: `tests/test_visualizations.py`

- [ ] **Step 1: Write failing visualization tests**

```python
from src.visualizations import build_knn_figure, has_knn_visualization


def test_detects_knn_visualization_data():
    data = {"sample_points": [{"x": 1, "y": 2, "label": "A"}], "new_point": {"x": 3, "y": 4}}

    assert has_knn_visualization(data) is True


def test_builds_figure_with_sample_and_new_point_traces():
    data = {
        "x_axis_label": "特征 1",
        "y_axis_label": "特征 2",
        "sample_points": [
            {"x": 1, "y": 2, "label": "A"},
            {"x": 2, "y": 1, "label": "B"},
        ],
        "new_point": {"x": 1.5, "y": 1.5, "predicted_label": "A"},
    }

    fig = build_knn_figure(data)

    assert len(fig.data) == 3
    assert fig.layout.xaxis.title.text == "特征 1"
    assert fig.layout.yaxis.title.text == "特征 2"
```

- [ ] **Step 2: Run visualization tests and verify failure**

Run: `python -m pytest tests/test_visualizations.py -v`

Expected: tests fail because `src.visualizations` does not exist.

- [ ] **Step 3: Implement visualization helpers**

Create `has_knn_visualization(data: dict) -> bool` and `build_knn_figure(data: dict)`. Group sample points by label and add the new point as a star marker.

- [ ] **Step 4: Run visualization tests and verify pass**

Run: `python -m pytest tests/test_visualizations.py -v`

Expected: all visualization tests pass.

### Task 4: Streamlit UI

**Files:**
- Create: `app.py`
- Create: `src/examples.py`
- Create: `src/ui_components.py`
- Create: `.env.example`
- Create: `requirements.txt`

- [ ] **Step 1: Create examples**

Define example questions and a local KNN demo response using the backend JSON shape.

- [ ] **Step 2: Create UI components**

Create helpers that render structured concept fields, fallback text, visualization, and raw response.

- [ ] **Step 3: Create Streamlit app**

Build sidebar backend config, concept input, generate button, local demo button, and result layout.

- [ ] **Step 4: Run import check**

Run: `python -m py_compile app.py src/api_client.py src/response_parser.py src/visualizations.py src/examples.py src/ui_components.py`

Expected: command exits with code 0.

### Task 5: Documentation

**Files:**
- Create: `README.md`
- Create: `docs/test_cases.md`

- [ ] **Step 1: Write README**

Include project goal, architecture, setup, run command, backend URL configuration, and known limitations.

- [ ] **Step 2: Write test cases document**

Include at least five representative AI concept questions and one backend-unavailable failure case.

- [ ] **Step 3: Run full verification**

Run: `python -m pytest -v`

Expected: all tests pass.

Run: `python -m py_compile app.py src/api_client.py src/response_parser.py src/visualizations.py src/examples.py src/ui_components.py`

Expected: command exits with code 0.

