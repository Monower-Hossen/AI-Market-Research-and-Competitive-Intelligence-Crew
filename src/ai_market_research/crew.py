
from pathlib import Path

from dotenv import load_dotenv
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool


# --------------------------------------------------
# ENVIRONMENT
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


# --------------------------------------------------
# SHARED SEARCH TOOL
# --------------------------------------------------

search_tool = SerperDevTool(n_results=5)


@CrewBase
class MarketResearchCrew:
    """AI Market Research and Competitive Intelligence Crew."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # --------------------------------------------------
    # AGENT 1: MARKET RESEARCH
    # --------------------------------------------------

    @agent
    def senior_market_research_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config[
                "senior_market_research_analyst"
            ],
            tools=[search_tool],
            verbose=True,
            allow_delegation=False,
            max_iter=6,
            max_execution_time=900,
            max_retry_limit=1,
            reasoning=False,
            inject_date=True,
            respect_context_window=True,
        )

    # --------------------------------------------------
    # AGENT 2: COMPETITOR INTELLIGENCE
    # --------------------------------------------------

    @agent
    def competitor_intelligence_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config[
                "competitor_intelligence_analyst"
            ],
            tools=[search_tool],
            verbose=True,
            allow_delegation=False,
            max_iter=6,
            max_execution_time=600,
            max_retry_limit=1,
            reasoning=False,
            inject_date=True,
            respect_context_window=True,
        )

    # --------------------------------------------------
    # AGENT 3: CUSTOMER INSIGHTS
    # --------------------------------------------------

    @agent
    def customer_insights_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config[
                "customer_insights_analyst"
            ],
            tools=[search_tool],
            verbose=True,
            allow_delegation=False,
            max_iter=5,
            max_execution_time=600,
            max_retry_limit=1,
            reasoning=False,
            inject_date=True,
            respect_context_window=True,
        )

    # --------------------------------------------------
    # AGENT 4: REPORT WRITER
    # --------------------------------------------------

    @agent
    def market_research_report_writer(self) -> Agent:
        return Agent(
            config=self.agents_config[
                "market_research_report_writer"
            ],
            verbose=True,
            allow_delegation=False,
            max_iter=5,
            max_execution_time=600,
            max_retry_limit=1,
            reasoning=False,
            respect_context_window=True,
        )

    # --------------------------------------------------
    # TASK 1
    # --------------------------------------------------

    @task
    def market_research_task(self) -> Task:
        return Task(
            config=self.tasks_config["market_research_task"],
        )

    # --------------------------------------------------
    # TASK 2
    # --------------------------------------------------

    @task
    def competitor_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config["competitor_analysis_task"],
        )

    # --------------------------------------------------
    # TASK 3
    # --------------------------------------------------

    @task
    def customer_insights_task(self) -> Task:
        return Task(
            config=self.tasks_config["customer_insights_task"],
        )

    # --------------------------------------------------
    # TASK 4
    # --------------------------------------------------

    @task
    def final_market_research_report_task(self) -> Task:
        return Task(
            config=self.tasks_config[
                "final_market_research_report_task"
            ],
        )

    # --------------------------------------------------
    # CREW CONFIGURATION
    # --------------------------------------------------

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            memory=False,
        )
