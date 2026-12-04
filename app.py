
import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv


# =========================================================
# 1. PROJECT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"

REPORT_PATH = OUTPUT_DIR / "market_research_report.md"
LOG_PATH = LOG_DIR / "research.log"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

load_dotenv(BASE_DIR / ".env")

# API configuration flags — available throughout the app
serper_ready = bool(os.getenv("SERPER_API_KEY"))
groq_ready = bool(os.getenv("GROQ_API_KEY"))
gemini_ready = bool(os.getenv("GEMINI_API_KEY"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
    force=True,
)

logger = logging.getLogger("research_desk")

st.set_page_config(
    page_title="Research Desk",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. CREWAI IMPORT
# =========================================================

try:
    from ai_market_research.crew import MarketResearchCrew
    CREW_ERROR = None

except Exception as exc:
    MarketResearchCrew = None
    CREW_ERROR = str(exc)
    logger.exception("CrewAI import failed.")


# =========================================================
# 3. SESSION STATE
# =========================================================

DEFAULTS = {
    "page": "Research",
    "topic": "",
    "research_topic_input": "",
    "result": "",
    "history": [],
    "duration": None,
    "last_error": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 4. CUSTOM CSS — MINIMAL DARK DESIGN
# =========================================================

st.markdown(
    """
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600&display=swap'
    );

    :root {
        --background: #171918;
        --surface: #202321;
        --surface-hover: #272C28;
        --text: #E8E9E3;
        --muted: #929991;
        --border: #303632;
        --accent: #8DAA91;
        --accent-dark: #52745D;
    }

    /* Global */

    .stApp {
        background: var(--background);
        color: var(--text);
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 1000px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    /* Sidebar */

    section[data-testid="stSidebar"] {
        background: #1D211E;
        border-right: 1px solid var(--border);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    .sidebar-brand {
        font-size: 18px;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.6px;
    }

    .sidebar-caption {
        font-size: 11px;
        color: var(--muted);
        line-height: 1.7;
        margin-top: 5px;
        margin-bottom: 30px;
    }

    .sidebar-label {
        color: #737C74;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-top: 26px;
        margin-bottom: 10px;
    }

    .sidebar-info {
        padding: 13px;
        border: 1px solid var(--border);
        border-radius: 7px;
        background: #202521;
        margin-top: 15px;
    }

    .sidebar-info-title {
        color: var(--text);
        font-size: 11px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .sidebar-info-text {
        color: var(--muted);
        font-size: 10px;
        line-height: 1.9;
    }

    /* Header */

    .topline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 17px;
        border-bottom: 1px solid var(--border);
        margin-bottom: 65px;
    }

    .brand {
        color: var(--text);
        font-size: 13px;
        font-weight: 700;
        letter-spacing: -0.2px;
    }

    .brand-symbol {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 25px;
        height: 25px;
        background: #405B48;
        color: white;
        border-radius: 5px;
        margin-right: 8px;
        font-size: 12px;
    }

    .top-note {
        font-size: 10px;
        color: var(--muted);
    }

    /* Welcome */

    .eyebrow {
        font-size: 10px;
        color: var(--accent);
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 16px;
    }

    .main-heading {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 45px;
        font-weight: 500;
        line-height: 1.22;
        letter-spacing: -1px;
        color: var(--text);
        max-width: 650px;
        margin: 0 0 16px 0;
    }

    .intro-text {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.9;
        max-width: 570px;
        margin-bottom: 43px;
    }

    /* Section */

    .section-title {
        color: var(--text);
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 7px;
    }

    .section-description {
        color: var(--muted);
        font-size: 11px;
        line-height: 1.8;
        margin-bottom: 14px;
    }

    /* Text input */

    .stTextArea textarea {
        background: #202321 !important;
        color: var(--text) !important;
        border: 1px solid #343C36 !important;
        border-radius: 7px !important;
        padding: 15px !important;
        font-size: 13px !important;
        line-height: 1.8 !important;
    }

    .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: none !important;
    }

    .stTextArea textarea::placeholder {
        color: #747D75 !important;
    }

    /* Buttons */

    .stButton > button {
        min-height: 39px;
        border: 1px solid var(--border);
        border-radius: 6px;
        background: var(--surface);
        color: var(--text);
        font-size: 11px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background: var(--surface-hover);
        border-color: var(--accent);
        color: var(--accent);
    }

    .stButton > button[kind="primary"] {
        background: var(--accent-dark);
        border-color: var(--accent-dark);
        color: white;
    }

    .stButton > button[kind="primary"]:hover {
        background: #63866D;
        border-color: #63866D;
        color: white;
    }

    .stDownloadButton > button {
        background: var(--surface);
        color: var(--accent);
        border: 1px solid var(--border);
        border-radius: 6px;
        font-size: 11px;
    }

    /* Research ideas */

    .idea-item {
        padding: 14px 0;
        border-bottom: 1px solid var(--border);
    }

    .idea-title {
        color: var(--text);
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 5px;
    }

    .idea-description {
        color: var(--muted);
        font-size: 11px;
        line-height: 1.7;
    }

    /* Report */

    .report-heading {
        font-family: 'Playfair Display', Georgia, serif;
        color: var(--text);
        font-size: 31px;
        font-weight: 500;
        line-height: 1.4;
        margin-top: 45px;
        margin-bottom: 8px;
    }

    .report-meta {
        color: var(--muted);
        font-size: 10px;
        line-height: 1.8;
        margin-bottom: 25px;
    }

    .stMarkdown {
        color: var(--text);
        line-height: 1.8;
    }

    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3,
    .stMarkdown h4 {
        color: var(--text);
    }

    .stMarkdown a {
        color: var(--accent);
    }

    .stMarkdown code {
        background: #29312B;
        color: #D6E4D6;
    }

    /* Tabs */

    div[data-testid="stTabs"] button {
        color: var(--muted);
        font-size: 11px;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background: var(--accent);
    }

    /* Expander */

    div[data-testid="stExpander"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 7px;
    }

    /* Footer */

    .footer {
        border-top: 1px solid var(--border);
        margin-top: 65px;
        padding-top: 17px;
        color: #737C74;
        font-size: 10px;
        line-height: 1.8;
    }

    /* Divider */

    hr {
        border-color: var(--border);
    }

    /* Alerts */

    div[data-testid="stAlert"] {
        border-radius: 7px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def execute_research(topic: str) -> str:
    """Run the CrewAI market research workflow."""

    if MarketResearchCrew is None:
        raise RuntimeError(
            f"CrewAI import failed: {CREW_ERROR}"
        )

    start_time = time.perf_counter()

    logger.info("=" * 60)
    logger.info("Starting research: %s", topic)

    try:
        crew_instance = MarketResearchCrew()

        logger.info("Crew instance initialized.")
        logger.info("Starting CrewAI kickoff.")

        response = crew_instance.crew().kickoff(
            inputs={
                "market_topic": topic
            }
        )

        logger.info("CrewAI kickoff completed.")

        raw_output = getattr(response, "raw", None)

        if raw_output:
            result = str(raw_output)

        else:
            task_outputs = getattr(
                response,
                "tasks_output",
                None
            )

            if task_outputs:
                final_output = getattr(
                    task_outputs[-1],
                    "raw",
                    None
                )

                result = (
                    str(final_output)
                    if final_output
                    else str(task_outputs[-1])
                )

            else:
                result = str(response)

        if not result.strip():
            raise RuntimeError(
                "The research workflow returned an empty result."
            )

        duration = time.perf_counter() - start_time

        logger.info(
            "Research completed in %.2f seconds.",
            duration
        )

        return result

    except TimeoutError as exc:

        duration = time.perf_counter() - start_time

        logger.exception(
            "Research timed out after %.2f seconds.",
            duration
        )

        raise TimeoutError(
            f"CrewAI execution timed out after "
            f"{duration:.2f} seconds. "
            "Check max_execution_time in crew.py."
        ) from exc

    except Exception:
        logger.exception("Research execution failed.")
        raise


def save_report(content: str):
    """Save research output as a Markdown file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    REPORT_PATH.write_text(
        content,
        encoding="utf-8",
    )

    logger.info("Report saved: %s", REPORT_PATH)


def add_to_history(topic, result, duration):
    """Save completed research in session history."""

    st.session_state.history.insert(
        0,
        {
            "topic": topic,
            "result": result,
            "duration": duration,
            "date": datetime.now().strftime(
                "%d %B %Y, %I:%M %p"
            ),
        },
    )

    st.session_state.history = st.session_state.history[:20]


def set_research_topic(topic: str):
    """Set the research topic before Streamlit recreates the text-area widget."""
    st.session_state.research_topic_input = topic
    st.session_state.topic = topic
    st.session_state.page = "Research"


def open_history_item(index: int):
    """Load a history item before the Research page widgets are instantiated."""
    item = st.session_state.history[index]
    st.session_state.topic = item["topic"]
    st.session_state.research_topic_input = item["topic"]
    st.session_state.result = item["result"]
    st.session_state.duration = item["duration"]
    st.session_state.page = "Research"


# =========================================================
# 6. SIDEBAR
# =========================================================

with st.sidebar:

    st.html(
        """
        <div class="sidebar-brand">Research Desk</div>

        <div class="sidebar-caption">
            A quieter way to understand the market.
        </div>
        """
    )

    st.html(
        '<div class="sidebar-label">Workspace</div>'
    )

    if st.button(
        "＋  New research",
        use_container_width=True,
        type="primary",
    ):
        st.session_state.page = "Research"
        st.rerun()

    if st.button(
        "◷  Research history",
        use_container_width=True,
    ):
        st.session_state.page = "History"
        st.rerun()


# =========================================================
# 7. TOP HEADER
# =========================================================

st.html(
    """
    <div class="topline">

        <div class="brand">
            <span class="brand-symbol">R</span>
            Research Desk
        </div>

        <div class="top-note">
            Market research &nbsp; / &nbsp; Intelligence
        </div>

    </div>
    """
)


# =========================================================
# 8. RESEARCH WORKSPACE
# =========================================================

if st.session_state.page == "Research":

    st.html(
        """
        <div class="eyebrow">The research workspace</div>

        <div class="main-heading">
            Good research starts<br>
            with a good question.
        </div>

        <div class="intro-text">
            Tell us what you want to explore.
            We'll look into the market, understand the competition
            and bring the important findings together.
        </div>
        """
    )

    st.html(
        '<div class="section-title">What are you researching?</div>'
    )

    st.html(
        '<div class="section-description">A topic, an industry or simply a question.</div>'
    )

    topic = st.text_area(
        "Research topic",
        placeholder=(
            "For example: Explore the global AI Agents market in 2026, "
            "its major competitors, market growth and business opportunities..."
        ),
        height=125,
        label_visibility="collapsed",
        key="research_topic_input",
    )

    col1, col2 = st.columns([1, 3])

    with col1:

        run_button = st.button(
            "Start researching →",
            type="primary",
            use_container_width=True,
        )

    with col2:

        st.caption(
            "Research may take a few minutes depending on the topic."
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.html(
        '<div class="section-title">Looking for inspiration?</div>'
    )

    st.html(
        '<div class="section-description">A few starting points for your next research.</div>'
    )

    examples = [
        (
            "The AI Agents industry",
            "Explore market size, leading companies, growth forecasts "
            "and opportunities in the AI Agents market.",
        ),
        (
            "Generative AI businesses",
            "Understand the competitive landscape, business models "
            "and enterprise adoption of Generative AI.",
        ),
        (
            "AI startup opportunities",
            "Find customer problems, market gaps and promising "
            "business opportunities for AI startups.",
        ),
    ]

    for index, (title, description) in enumerate(examples):

        st.html(
            f"""
            <div class="idea-item">

                <div class="idea-title">{title}</div>

                <div class="idea-description">{description}</div>

            </div>
            """
        )

        st.button(
            "Use this topic",
            key=f"idea_{index}",
            on_click=set_research_topic,
            args=(description,),
        )

    # -----------------------------------------------------
    # Research execution
    # -----------------------------------------------------

    if run_button:

        research_topic = topic.strip()

        if not research_topic:

            st.warning(
                "Add a research topic to get started."
            )

        elif MarketResearchCrew is None:

            st.error(
                "The CrewAI research engine could not be loaded."
            )

            with st.expander("Technical details"):
                st.code(CREW_ERROR or "Unknown import error")

        elif not serper_ready:

            st.error(
                "SERPER_API_KEY is missing from your .env file."
            )

        else:

            start_time = time.perf_counter()

            try:

                with st.spinner(
                    "Your research is underway. Please wait..."
                ):

                    result = execute_research(research_topic)

                    if not result.strip():
                        raise RuntimeError(
                            "The research workflow returned an empty result."
                        )

                    duration = round(
                        time.perf_counter() - start_time,
                        2,
                    )

                    save_report(result)

                    add_to_history(
                        research_topic,
                        result,
                        duration,
                    )

                    st.session_state.result = result
                    st.session_state.topic = research_topic
                    # Keep research_topic_input unchanged: its text-area widget
                    # has already been instantiated during this script run.
                    st.session_state.duration = duration
                    st.session_state.last_error = None

                st.success("Your research is ready.")

                st.rerun()

            except TimeoutError as exc:

                st.session_state.last_error = str(exc)

                logger.exception(
                    "Research timeout in Streamlit."
                )

                st.error(
                    "The research process exceeded an agent's "
                    "execution time limit."
                )

                st.warning(
                    "Check max_execution_time in crew.py, "
                    "LLM response time, and the research task scope."
                )

                with st.expander("Technical details"):
                    st.exception(exc)

            except Exception as exc:

                st.session_state.last_error = str(exc)

                logger.exception(
                    "Research failed in Streamlit."
                )

                st.error(
                    "The research could not be completed."
                )

                with st.expander("Technical details"):
                    st.exception(exc)

    # -----------------------------------------------------
    # Research result
    # -----------------------------------------------------

    if st.session_state.result:

        st.markdown("---")

        st.html(
            '<div class="eyebrow">Completed research</div>'
        )

        st.html(
            '<div class="report-heading">Your research report</div>'
        )

        report_topic = st.session_state.topic.replace(
            "&", "&amp;"
        ).replace("<", "&lt;").replace(">", "&gt;")

        st.html(
            f"""
            <div class="report-meta">

                {report_topic}

                <br>

                Completed in {st.session_state.duration} seconds

            </div>
            """
        )

        report_tab, output_tab = st.tabs(
            [
                "Final report",
                "Raw output",
            ]
        )

        with report_tab:

            st.markdown(
                st.session_state.result
            )

        with output_tab:

            st.code(
                st.session_state.result,
                language="markdown",
            )

        st.download_button(
            "Download report ↓",
            data=st.session_state.result,
            file_name="market_research_report.md",
            mime="text/markdown",
        )


# =========================================================
# 9. RESEARCH HISTORY
# =========================================================

elif st.session_state.page == "History":

    st.html(
        """
        <div class="eyebrow">Your research archive</div>

        <div class="main-heading">
            Work worth coming back to.
        </div>

        <div class="intro-text">
            Here are the research projects you've completed
            during this session.
        </div>
        """
    )

    history = st.session_state.history

    if not history:

        st.info(
            "No research yet. Your completed projects will appear here."
        )

        if st.button(
            "Start a new research project",
            type="primary",
        ):

            st.session_state.page = "Research"
            st.rerun()

    else:

        st.caption(
            f"{len(history)} completed research project(s)"
        )

        for index, item in enumerate(history):

            with st.expander(
                item["topic"],
                expanded=(index == 0),
            ):

                st.caption(
                    f"{item['date']} · {item['duration']} seconds"
                )

                st.markdown(item["result"])

                st.download_button(
                    "Download report",
                    data=item["result"],
                    file_name=f"research_report_{index + 1}.md",
                    mime="text/markdown",
                    key=f"history_download_{index}",
                )

                st.button(
                    "Open this research",
                    key=f"history_open_{index}",
                    on_click=open_history_item,
                    args=(index,),
                )


# =========================================================
# 10. FOOTER
# =========================================================

st.html(
    """
    <div class="footer">

        Research Desk

        &nbsp; · &nbsp;

        Thoughtful research. Clearer decisions.

    </div>
    """
)
