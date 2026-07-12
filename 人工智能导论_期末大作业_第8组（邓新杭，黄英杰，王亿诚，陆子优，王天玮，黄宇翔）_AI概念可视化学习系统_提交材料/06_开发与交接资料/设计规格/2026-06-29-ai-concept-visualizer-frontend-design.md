# AI Concept Visualizer Frontend Design

## Project Direction

The project is an AI concept visualization system for the course "人工智能导论". The main user is a beginner who wants to understand AI concepts such as KNN, decision trees, neural networks, CNN, backpropagation, and large language models.

The frontend should not call a large-model API directly. The backend teammate has already exposed a Flask endpoint that wraps the public LLM call. The frontend calls that endpoint, parses the returned answer, and presents the result as a teaching-oriented visual page.

## Architecture

```text
Student
  -> Streamlit frontend
  -> POST http://10.40.8.177:5000/ask
  -> Flask backend
  -> Qwen model through Aliyun DashScope compatible API
  -> frontend parses answer
  -> explanation + visualization + raw response
```

The frontend uses a defensive integration strategy because the handoff document describes two possible response styles:

1. Plain text in `{"answer": "..."}`.
2. A JSON string inside `answer`, with fields such as `algorithm_name`, `core_idea`, `key_steps`, and `visualization_data`.

The UI must work in both cases. If structured JSON is available, the page renders fields and charts. If only plain text is available, the page still shows the answer and explains that no visualization data was returned.

## Page Structure

The first screen should be the actual usable system, not a marketing page.

```text
Header:
  AI 概念可视化学习系统

Sidebar:
  Backend URL
  Timeout setting
  Example concept buttons
  Local demo data button

Main input area:
  Concept/question input
  Generate button

Result area:
  Concept name
  Category
  Core idea
  Key steps
  Advantages
  Limitations

Visualization area:
  KNN scatter chart when visualization_data.sample_points exists
  Simple concept graph when relationship data exists
  Empty state when no supported visualization exists

Debug/report area:
  Raw backend answer
  Parsed JSON
  Request error messages
```

## Visual Direction

The page should feel like a compact learning lab, not a chat app. The visual identity should be restrained and academic: clean white/near-white background, dark ink text, one blue accent, and a small amount of amber for highlights. Streamlit's native layout is acceptable for MVP, but custom CSS should improve spacing, headings, status blocks, and the result panels.

The main signature element is the visualization panel: KNN should render as a colored scatter plot with the query point emphasized. That gives the project an immediately visible "AI concept visualization" moment for the demo video.

## Component Responsibilities

- `app.py`: Streamlit entrypoint and page orchestration.
- `src/api_client.py`: backend HTTP request wrapper.
- `src/response_parser.py`: convert backend response into a normalized structured object.
- `src/visualizations.py`: Plotly figure creation for supported visualization data.
- `src/examples.py`: example prompts and local demo response.
- `src/ui_components.py`: reusable Streamlit display helpers.
- `tests/`: parser, client, and visualization behavior tests.

## Error Handling

The frontend should show clear messages for:

- backend URL missing or malformed;
- backend unreachable because the teammate's server is not running or not on the same WiFi;
- backend returns non-JSON HTTP response;
- backend returns JSON without an `answer` field;
- LLM answer is plain text and cannot be parsed into visualization data.

These are expected classroom development states, so the UI should guide the user instead of crashing.

## Testing Strategy

Automated tests should cover the pure Python parts:

- parsing a structured JSON answer;
- parsing JSON wrapped in Markdown code fences;
- falling back to plain text;
- rejecting malformed backend payloads gracefully;
- building a KNN Plotly figure from sample points and a new point.

Manual testing should cover:

- running `streamlit run app.py`;
- querying the real backend while on the same LAN;
- using local demo data when the backend is unavailable;
- recording at least five representative questions and one failure case for the final report.

## Out of Scope For MVP

- direct frontend access to any LLM API key;
- full RAG knowledge base;
- dynamic code execution;
- custom visualizations for every AI concept;
- user login or persistent cloud storage.

