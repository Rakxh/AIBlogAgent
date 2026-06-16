# AI Blog Writer Agent

A multi-agent pipeline that turns a topic into a complete, researched blog post. CrewAI defines the individual agent roles, and LangGraph orchestrates them as a state machine with conditional routing, a self-correction loop, and checkpointed state.

## Tech Stack

Python, LangGraph, CrewAI, OpenAI API, Tavily, Streamlit

## Project Structure

```
ai-blog-writer-agent/
├── src/
│   ├── state.py
│   ├── tools.py
│   ├── agents.py
│   ├── utils.py
│   ├── graph.py
│   └── pipeline.py
├── app/
│   └── streamlit_app.py
├── tests/
│   ├── test_utils.py
│   └── test_graph.py
├── .github/workflows/
│   └── ci-cd.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## How It Works

`src/agents.py` defines four CrewAI agents — a content planner, a research analyst, a blog writer, and an editorial critic — each with its own role, goal, and LLM. `src/graph.py` wires them into a LangGraph `StateGraph` with five nodes:

1. **plan** — the planner agent breaks the topic into 4-6 sections with key points.
2. **research** — for each section, `src/tools.py` queries the Tavily search API and attaches the results as research notes.
3. **write** — the writer agent drafts a full Markdown post from the outline, research notes, and any prior editor feedback.
4. **review** — the critic agent checks the draft and returns an approval flag plus feedback.
5. **finalize** — promotes the approved draft to the final output.

After **review**, a conditional edge (`route_after_review`) either loops back to **write** with the critic's feedback (the self-correction loop) or proceeds to **finalize**, capped by `max_revisions` so the loop can't run forever. The graph is compiled with a `MemorySaver` checkpointer, so state is persisted per `thread_id` and the run could be paused, inspected, or resumed.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

Fill in `OPENAI_API_KEY` (used by every agent) and `TAVILY_API_KEY` (used by the research step) in `.env`.

## Run from the Command Line

```bash
python src/pipeline.py "The future of renewable energy"
```

## Run the App

```bash
streamlit run app/streamlit_app.py
```

Enter a topic, optionally adjust the maximum number of revision loops in the sidebar, and generate a post. The app shows the outline, how many drafts were produced, and the final Markdown post.

## Run with Docker

```bash
docker build -t ai-blog-writer-agent .
docker run -p 8501:8501 --env-file .env ai-blog-writer-agent
```

## Run Tests

```bash
pytest tests/
```

Tests cover the JSON-extraction and parsing helpers, the conditional routing logic after review, and that the graph compiles with the expected nodes — all pure logic that runs without calling OpenAI or Tavily. Running the actual pipeline end to end requires both API keys.
