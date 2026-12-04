# AI Market Research and Competitive Intelligence Crew

An AI-powered market research and competitive intelligence system built with [CrewAI](https://docs.crewai.com). It uses a sequential multi-agent workflow to research industries, analyze competitors, understand customer behavior, and generate structured, evidence-based market research reports.

The project includes a Streamlit-based **Research Desk**, a traditional Python CrewAI implementation, and a JSON-first crew configuration.

**Author:** Monower Hossen
**License:** [MIT](LICENSE)

---

## Features

- **Multi-Agent Research Workflow:** Four specialized AI agents collaborate sequentially to produce comprehensive research reports.

  1. **Senior Market Research Analyst** – Defines the industry, evaluates market size, analyzes growth patterns, identifies trends, and assesses future opportunities.
  2. **Competitor Intelligence Analyst** – Researches competitors, business models, market positioning, competitive advantages, and SWOT insights.
  3. **Customer Insights Analyst** – Identifies customer segments, market demand, customer pain points, and adoption barriers.
  4. **Market Research Report Writer** – Combines research findings into a structured Markdown report with references.

- **Web Research Integration:** Uses `SerperDevTool` for web searches and `ScrapeWebsiteTool` for extracting information from relevant websites.

- **Research Desk UI:** A Streamlit interface featuring topic suggestions, research execution, run history, report previews, and Markdown downloads.

- **Dual Crew Architecture:** Supports both classic YAML-based crew configuration and JSON-first crew definitions.

- **Evidence-Based Research:** Agent instructions emphasize source verification, accurate statistics, publication dates, and reference URLs.

- **Report Generation:** Produces structured market research reports in Markdown format.

- **Local Report Storage:** Saves generated reports and application logs locally.

---

## Technology Stack

| Technology        | Purpose                               |
| ----------------- | ------------------------------------- |
| Python            | Core programming language             |
| CrewAI            | Multi-agent orchestration             |
| Streamlit         | Research Desk interface               |
| Serper.dev        | Web search integration                |
| ScrapeWebsiteTool | Website content extraction            |
| Ollama            | Optional local LLM inference          |
| YAML              | Classic agent and task configuration  |
| JSONC             | JSON-first crew configuration         |
| uv                | Dependency and environment management |

---

## Requirements

- Python 3.10–3.13
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- [Serper.dev API Key](https://serper.dev) for web search
- An LLM provider configured through environment variables

**Optional:**

- [Ollama](https://ollama.com) for local model inference.
- Groq or Gemini API keys for compatible LLM configurations.

The JSON-first agent currently defaults to `ollama/qwen3:1.7b`.

---

## Installation

### 1. Clone the Repository

```bash
git clone <repo-url>
cd AI-Market-Research-and-Competitive-Intelligence-Crew
```

### 2. Install Dependencies

Using uv:

```bash
uv sync
```

Alternatively, using pip:

```bash
pip install -r requirements.txt
```

Or install the project in editable mode:

```bash
pip install -e .
```

### 3. Configure Environment Variables

Create a `.env` file in the project root.

```env
# Required: Web Search
SERPER_API_KEY=your_serper_api_key

# LLM Configuration
MODEL=your_model_name
API_BASE=your_api_base_url

# Optional: LLM Provider Credentials
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder values with your actual credentials and model configuration.

**Security:** Never commit `.env` files, API keys, or other sensitive credentials to GitHub.

---

## Usage

The project supports three execution methods.

### 1. Streamlit Research Desk

Launch the web interface:

```bash
uv run streamlit run app.py
```

Open the local URL provided by Streamlit.

From the Research Desk, you can:

- Enter a custom market research topic.
- Select from suggested research topics.
- Start a multi-agent research workflow.
- Preview generated research reports.
- View raw agent outputs.
- Access previous research runs during the session.
- Download completed reports in Markdown format.

Generated reports are saved to:

```text
output/market_research_report.md
```

Application logs are stored in:

```text
logs/research.log
```

### 2. Classic CrewAI Implementation

Run the interactive CLI application:

```bash
uv run python -m ai_market_research.main
```

The application prompts you to enter a research topic.

Example:

```text
Artificial Intelligence Market in Bangladesh
```

The four specialized agents execute sequentially and generate a structured market research report.

**Entry point:**

```text
src/ai_market_research/main.py
```

### 3. JSON-First Crew

Run the JSON-first crew configuration:

```bash
crewai run
```

This implementation uses:

- `crew.jsonc` – Main crew definition.
- `agents/senior_market_research_analyst.jsonc` – Agent configuration.

The CLI prompts for required placeholder inputs, such as:

```text
market_topic
```

**Security Note:** Custom tool references such as `custom:<name>` execute local Python code from the corresponding `tools/<name>.py` file. Only execute configurations from trusted sources.

---

## Project Structure

```text
AI-Market-Research-and-Competitive-Intelligence-Crew/
│
├── app.py
│
├── crew.jsonc
│
├── agents/
│   └── senior_market_research_analyst.jsonc
│
├── src/
│   └── ai_market_research/
│       ├── crew.py
│       ├── main.py
│       │
│       └── config/
│           ├── agents.yaml
│           └── tasks.yaml
│
├── knowledge/
│   └── Optional knowledge files
│
├── skills/
│   └── Optional CrewAI skills
│
├── tools/
│   └── Custom Python tools
│
├── output/
│   └── Generated research reports
│
├── logs/
│   └── Application logs
│
├── pyproject.toml
├── uv.lock
├── README.md
└── LICENSE
```

---

## Multi-Agent Workflow

The system follows a sequential execution process in which each agent builds upon the research completed by previous agents.

| Step | Task                                | Assigned Agent                  | Context          |
| ---- | ----------------------------------- | ------------------------------- | ---------------- |
| 01   | `market_research_task`              | Senior Market Research Analyst  | Initial research |
| 02   | `competitor_analysis_task`          | Competitor Intelligence Analyst | Task 1           |
| 03   | `customer_insights_task`            | Customer Insights Analyst       | Tasks 1–2        |
| 04   | `final_market_research_report_task` | Market Research Report Writer   | Tasks 1–3        |

**Execution Process:** Sequential

\<pre> Research Topic       │       ▼ Senior Market Research Analyst       │       ▼ Competitor Intelligence Analyst       │       ▼ Customer Insights Analyst       │       ▼ Market Research Report Writer       │       ▼ Final Market Research Report       │       ▼ Markdown Output + References \</pre>

The final report is written to:

```text
output/market_research_report.md
```

The report includes sections ranging from an executive summary and market overview to competitive analysis, customer insights, opportunities, risks, and references.

---

## Configuration

### Classic YAML Configuration

The classic CrewAI implementation uses two primary configuration files.

**Agent configuration:**

```text
src/ai_market_research/config/agents.yaml
```

Defines agent roles, goals, backstories, and LLM-related settings.

**Task configuration:**

```text
src/ai_market_research/config/tasks.yaml
```

Defines task descriptions, expected outputs, context dependencies, and report output paths.

Dynamic placeholders such as `{market_topic}` are populated through:

```python
kickoff(inputs={"market_topic": topic})
```

### JSON-First Configuration

The JSON-first implementation uses:

```text
crew.jsonc
agents/
└── senior_market_research_analyst.jsonc
```

Supported tool references include:

- Built-in tools, such as `SerperDevTool`.
- Custom tools, referenced through `custom:<name>`.

Custom Python tools are loaded from the `tools/` directory.

### LLM Configuration

Model settings are configured through the relevant agent definitions and Python crew implementation.

Important settings include:

- `llm`
- `max_iter`
- `max_execution_time`

The classic crew configuration and JSON-first configuration may use different model settings.

## Screenshots

### 1. Research Desk
![Research Desk](screenshots/research-desk.png)

### 2. Generated Research Report
![Research Report](screenshots/research-report.png)

---

## Troubleshooting

| Problem                         | Possible Solution                                                                           |
| ------------------------------- | ------------------------------------------------------------------------------------------- |
| `SERPER_API_KEY is missing`     | Verify that `.env` exists in the project root and contains a valid API key.                 |
| Crew import error in Streamlit  | Run `uv sync` and verify that the `src/` package is correctly installed.                    |
| Long execution time             | Review agent execution limits, network connectivity, LLM latency, and research topic scope. |
| Empty or failed research output | Check API credentials, model configuration, and application logs.                           |
| Model connection failure        | Verify `MODEL`, `API_BASE`, and the availability of the configured LLM provider.            |

To inspect the installed CrewAI version:

```bash
uv run python -c "import crewai; print(crewai.__version__)"
```

For additional details, inspect:

```text
logs/research.log
```

---

## Security

- Never commit `.env` files or API credentials.
- Keep API keys private and use environment variables for configuration.
- Review custom Python tools before execution.
- Only run CrewAI projects and configurations from trusted sources.
- Store deployment credentials securely in the appropriate deployment platform.
- Do not expose sensitive configuration values in application logs or generated reports.

---

## Documentation

- [CrewAI Documentation](https://docs.crewai.com)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Serper.dev](https://serper.dev)
- [Ollama Documentation](https://docs.ollama.com)
- [uv Documentation](https://docs.astral.sh/uv/)

---

## License

This project is licensed under the MIT License.

Copyright © 2026 Monower Hossen.

See the [LICENSE](LICENSE) file for details.
