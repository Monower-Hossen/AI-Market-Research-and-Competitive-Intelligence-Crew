import sys
from pathlib import Path

from dotenv import load_dotenv

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables before importing the Crew
load_dotenv(PROJECT_ROOT / ".env")

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ai_market_research.crew import MarketResearchCrew


# --------------------------------------------------
# MAIN RESEARCH FUNCTION
# --------------------------------------------------

def run():
    """Run the AI Market Research and Competitive Intelligence Crew."""

    print("\n" + "=" * 75)
    print("       AI MARKET RESEARCH & COMPETITIVE INTELLIGENCE SYSTEM")
    print("=" * 75)

    # Check API configuration
    import os

    if not os.getenv("SERPER_API_KEY"):
        print("\nERROR: SERPER_API_KEY not found in .env file.")
        sys.exit(1)

    # Get research topic
    print("\nEnter your market research topic.")
    print("Example: Artificial Intelligence Market in Bangladesh")

    market_topic = input("\nResearch Topic: ").strip()

    if not market_topic:
        print("\nERROR: Research topic cannot be empty.")
        sys.exit(1)

    # Prepare output directory
    output_dir = PROJECT_ROOT / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Crew inputs
    inputs = {
        "market_topic": market_topic,
    }

    try:
        print("\n" + "=" * 75)
        print("             DEEP MARKET RESEARCH STARTED")
        print("=" * 75)

        print(f"\nResearch Topic: {market_topic}")

        print("\nActive AI Agents:")
        print("1. Senior Market Research Analyst")
        print("2. Competitor Intelligence Analyst")
        print("3. Customer Insights Analyst")
        print("4. Market Research Report Writer")

        print("\nResearch workflow is starting...")
        print("Agents are collecting and analyzing market information.")
        print("Please wait. This may take several minutes.\n")

        # Execute CrewAI workflow
        result = MarketResearchCrew().crew().kickoff(
            inputs=inputs
        )

        # Save final report
        report_path = output_dir / "market_research_report.md"

        if not report_path.exists():
            report_path.write_text(
                str(result),
                encoding="utf-8",
            )

        print("\n" + "=" * 75)
        print("              MARKET RESEARCH COMPLETED")
        print("=" * 75)

        print(f"\nResearch Topic: {market_topic}")
        print(f"\nReport Location: {report_path.resolve()}")

        print("\nFinal Research Report:\n")
        print(result)

        print("\n" + "=" * 75)
        print("                 SUCCESS")
        print("=" * 75)

    except KeyboardInterrupt:
        print("\n\nResearch interrupted by user.")
        sys.exit(1)

    except Exception as error:
        print("\n" + "=" * 75)
        print("                 RESEARCH FAILED")
        print("=" * 75)

        print(f"\nError: {error}")
        print("\nCheck your API keys, CrewAI configuration,")
        print("agent settings, task configuration, and logs.")

        sys.exit(1)


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    run()
