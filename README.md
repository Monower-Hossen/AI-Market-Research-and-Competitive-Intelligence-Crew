# AI Market Research and Competitive Intelligence Crew

A [CrewAI](https://docs.crewai.com)-powered research system that runs a sequential multi-agent workflow to produce structured market research and competitive intelligence reports — with a Streamlit UI (**Research Desk**), a classic Python crew, and a JSON-first crew definition.

**Author:** Monower Hossen · **License:** [MIT](LICENSE)

## Features

- **Four specialized agents** working in sequence:
  1. **Senior Market Research Analyst** — industry definition, market size, growth, trends, outlook
  2. **Competitor Intelligence Analyst** — competitor profiles, business models, positioning, SWOT inputs
  3. **Customer Insights Analyst** — segments, demand, pain points, adoption barriers
  4. **Market Research Report Writer** — final structured Markdown report with references
- **Web research tools** — `SerperDevTool` (search) and `ScrapeWebsiteTool` for source-backed findings
- **Research Desk UI** — Streamlit app with topic suggestions, run history, report preview, and Markdown download
- **Dual configuration** — classic YAML crew (`src/…/config/`) used by the app/CLI, plus JSON-first crew (`crew.jsonc` + `agents/`)
- **Evidence rules baked into prompts** — no invented statistics; sources, dates, and URLs preserved

## Requirements

- Python 3.10 – 3.13
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A [Serper.dev](https://serper.dev) API key (web search)
- Optional: a local [Ollama](https://ollama.com) model (the JSON agent defaults to `ollama/qwen3:1.7b`), or other LLM keys your `.env` configures

## Setup

```bash
# Clone and enter the project
git clone <repo-url>
cd AI-Market-Research-and-Competitive-Intelligence-Crew

# Install dependencies (creates .venv and syncs uv.lock)
uv sync
# or: pip install -r <requirements> / pip install -e .
```

Create a `.env` file in the project root (never commit it):

```env
# Required — web search
SERPER_API_KEY=your_serper_key

# Model settings used by your CrewAI/LLM configuration
MODEL=...
API_BASE=...

# Optional flags checked by the Streamlit app
GROQ_API_KEY=...
GEMINI_API_KEY=...
```

## Usage

### 1. Streamlit UI (Research Desk)

```bash
uv run streamlit run app.py
```

Open the local URL, enter a research topic (or pick an example), and start researching. Results appear under **Final report** / **Raw output** and can be downloaded as Markdown. Completed runs are kept in session **Research history**.

Reports are also written to `output/market_research_report.md`; logs go to `logs/research.log`.

### 2. Classic crew (CLI)

Interactive entry point (`src/ai_market_research/main.py`):

```bash
uv run python -m ai_market_research.main
# or run the file after ensuring src/ is on PYTHONPATH
```

You will be prompted for a research topic (e.g. `Artificial Intelligence Market in Bangladesh`). The crew runs sequentially and saves the report under `output/`.

### 3. JSON-first crew

```bash
crewai run
```

Uses `crew.jsonc` (single **Senior Market Research Analyst** agent defined in `agents/senior_market_research_analyst.jsonc`). `crewai run` prompts for any `{placeholder}` inputs, such as `market_topic`.

> **Note:** `custom:<name>` tool references execute `tools/<name>.py` as local Python code when the crew loads. Only run crew projects from sources you trust.

## Project structure

```
.
├── app.py                          # Streamlit Research Desk UI
├── crew.jsonc                      # JSON-first crew definition
├── agents/                         # JSONC agent definitions
│   └── senior_market_research_analyst.jsonc
├── src/ai_market_research/
│   ├── crew.py                     # MarketResearchCrew (4 agents, sequential)
│   ├── main.py                     # CLI entry point
│   └── config/
│       ├── agents.yaml             # Agent roles, goals, backstories
│       └── tasks.yaml              # 4 tasks + context + output_file
├── knowledge/                      # Optional knowledge files for agents
├── skills/                         # CrewAI skills (optional)
├── tools/                          # Custom tools (Python)
├── output/                         # Generated reports (gitignored)
├── logs/                           # Runtime logs (gitignored)
├── pyproject.toml                  # Project metadata & dependencies
└── uv.lock                         # Locked dependencies
```

## How the workflow runs

| # | Task | Agent | Context from |
|---|------|--------|--------------|
| 1 | `market_research_task` | Senior Market Research Analyst | — |
| 2 | `competitor_analysis_task` | Competitor Intelligence Analyst | Task 1 |
| 3 | `customer_insights_task` | Customer Insights Analyst | Tasks 1–2 |
| 4 | `final_market_research_report_task` | Market Research Report Writer | Tasks 1–3 |

Process: **sequential**. The final task writes to `output/market_research_report.md` with sections from executive summary through references.

## Configuration notes

- **Agents / tasks (classic):** edit `src/ai_market_research/config/agents.yaml` and `tasks.yaml`. Placeholders like `{market_topic}` are filled from `kickoff(inputs={...})`.
- **JSON crew:** edit `crew.jsonc` and `agents/*.jsonc`. Tool refs: built-in names (e.g. `SerperDevTool`) or `custom:<name>` → `tools/<name>.py`.
- **Model / limits:** agent `llm`, `max_iter`, and `max_execution_time` are set in `crew.py` (and the JSONC agent file). The JSON agent currently targets `ollama/qwen3:1.7b`.
- **CrewAI docs:** https://docs.crewai.com — check the installed version (`uv run python -c "import crewai; print(crewai.__version__)"`) when API details matter.

## Troubleshooting

| Symptom | What to check |
|--------|----------------|
| `SERPER_API_KEY is missing` | `.env` in project root; restart the app after editing |
| Crew import error in the UI | Expand **Technical details**; confirm `uv sync` finished and `src/` package installs |
| Timeout / long runs | Agent `max_execution_time` in `crew.py`, network/LLM latency, topic scope |
| Empty or failed run | `logs/research.log`, API keys, model endpoint (`MODEL`, `API_BASE`) |

## Security

- Never commit `.env` or API keys.
- JSON `custom:` tools and Python refs in config execute local code — only run trusted projects.
- Deployment tokens (if you deploy to CrewAI AMP) belong in AMP settings, not in `.env` or the repo.

## License

MIT © 2026 Monower Hossen — see [LICENSE](LICENSE).
