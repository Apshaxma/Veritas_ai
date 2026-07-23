# 🔍 Deep Research AI

**An autonomous multi-agent research system that takes any topic, searches the live web, and returns a structured, cited report — in seconds.**

[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-purple?style=flat-square)](https://langchain-ai.github.io/langgraph/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3+-green?style=flat-square)](https://langchain.com)
[![Gemini](https://img.shields.io/badge/Gemini-2.0_Flash-orange?style=flat-square)](https://deepmind.google/technologies/gemini/)
[![Live Demo](https://img.shields.io/badge/Demo-Live_on_Streamlit-red?style=flat-square)](https://deepresearchai-01.streamlit.app/)

---

## 🚀 Live Demo

👉 **[Try it here → deepresearchai-01.streamlit.app](https://deepresearchai-01.streamlit.app/)**

Enter any research question and watch the dual-agent system work: one agent searches, one drafts.

---

## What It Does

Most AI chatbots answer from training data — which is stale and sometimes hallucinated. This system is different: it **searches the live web first**, then uses a dedicated drafting agent to synthesise the results into a clean, structured report.

**Give it a topic like:**
- *"What are the latest developments in quantum computing?"*
- *"Compare LangGraph vs CrewAI for multi-agent workflows"*
- *"Explain the 2025 EU AI Act and its implications for startups"*

**It returns:** a structured, multi-section report with information sourced from current web results.

---

## Architecture

```
User Query
    │
    ▼
┌─────────────────────────────┐
│   LangGraph State Machine   │  ← manages agent handoff & shared state
└────────┬────────────────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌──────────┐  ┌──────────────┐
│ Research  │  │   Drafting   │
│  Agent    │  │    Agent     │
│           │  │              │
│ Tavily    │  │ Gemini 2.0   │
│ Web Search│  │   Flash LLM  │
└──────────┘  └──────────────┘
         │
    ┌────┴────┐
    ▼
Final Research Report
```

### Agent Roles

| Agent | Responsibility | Model |
|---|---|---|
| **Research Agent** | Queries Tavily for live web results, summarises each source, extracts key facts | Gemini 2.0 Flash |
| **Drafting Agent** | Takes Research Agent output, structures it into sections, produces final report | Gemini 2.0 Flash |

### Why LangGraph?

LangGraph manages the workflow as a **stateful directed graph**. Each node (agent) reads from and writes to a shared state object. This means:
- Agents can be added or swapped without rewriting the pipeline
- State is preserved across steps (research context flows into drafting)
- The graph can be extended with cycles (e.g. reflection loops, human-in-the-loop approval)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Orchestration | LangGraph 0.2+ |
| LLM Framework | LangChain 0.3+ |
| Language Model | Google Gemini 2.0 Flash |
| Web Search | Tavily Search API |
| Frontend | Streamlit |
| Language | Python 3.10+ |

---

## Getting Started

### Prerequisites

- Python 3.10+
- A Google Gemini API key → [Get one free](https://aistudio.google.com/)
- A Tavily API key → [Get one free](https://tavily.com/)

### Installation

```bash
# Clone the repo
git clone https://github.com/Apshaxma/deep_research_ai.git
cd deep_research_ai

# Install dependencies
pip install -r requirements.txt

# Set your API keys
export GOOGLE_API_KEY="your_gemini_api_key"
export TAVILY_API_KEY="your_tavily_api_key"
```

### Run Locally

```bash
# Run the Streamlit UI
streamlit run app.py

# Or run the agent directly from terminal
python main.py
```

---

## Project Structure

```
deep_research_ai/
├── main.py              # Core agent graph — Research + Drafting nodes
├── app.py               # Streamlit frontend
├── requirements.txt     # Dependencies
└── README.md
```

---

## How the Agent Graph Works

1. **Input** — User submits a research query via Streamlit UI or CLI
2. **Research node** — Tavily searches the live web (3–5 sources), Gemini summarises each
3. **State update** — Summaries are stored in LangGraph shared state
4. **Drafting node** — Gemini reads the full research context and writes a structured report
5. **Output** — Final report rendered in the Streamlit UI

```python
# Simplified graph definition from main.py
from langgraph.graph import StateGraph

graph = StateGraph(ResearchState)
graph.add_node("research_agent", research_node)
graph.add_node("drafting_agent", drafting_node)
graph.add_edge("research_agent", "drafting_agent")
graph.set_entry_point("research_agent")
```

---

## Extending This System

This architecture is designed to be modular. Some natural next steps:

- **Add a reflection loop** — have the drafting agent score its own output and route back to research if confidence is low
- **Add more tools** — replace or augment Tavily with ArXiv, Wikipedia, or a custom knowledge base
- **Add memory** — persist past research sessions with a vector database
- **Add human-in-the-loop** — pause before the drafting step and let the user approve/reject the research summary

---

## What I Learned Building This

- **LangGraph state management** — how to design shared state schemas that agents can read/write safely
- **Prompt engineering for summarisation** — extracting structured facts from raw search snippets
- **Dual-agent coordination** — separating concerns (search vs synthesis) dramatically improves output quality versus a single-agent approach
- **Streamlit deployment** — connecting a stateful backend agent to a live web UI

---

## Author

Built by [Ashutosh Sharma](https://github.com/Apshaxma) — AI Engineer | RAG & Agentic Systems

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?style=flat-square)](https://linkedin.com/in/ashutosh-sharma-339074368)
[![GitHub](https://img.shields.io/badge/GitHub-Apshaxma-black?style=flat-square)](https://github.com/Apshaxma)

---

## License

MIT License — feel free to fork, extend, and build on this.
