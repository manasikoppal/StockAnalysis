from crewai import Crew, Process
from agents import create_agents
from tasks import create_tasks

# ---------------------------------------------------------------------------
# main.py is the orchestration layer — it wires agents and tasks together
# into a Crew and kicks off execution. This is also the entry point when
# running from the terminal directly (python main.py).
# app.py (Streamlit) imports run_analysis() from here for the UI layer.
# ---------------------------------------------------------------------------


def run_analysis(ticker: str) -> str:
    ticker = ticker.upper().strip()

    # Instantiate fresh agents and tasks for each run
    # This avoids state leaking between analyses if the user
    # runs multiple tickers in the same session
    data_analyst, news_analyst, research_analyst = create_agents()
    data_task, news_task, report_task = create_tasks(
        data_analyst, news_analyst, research_analyst, ticker
    )

    # -----------------------------------------------------------------------
    # Crew is the top-level orchestrator in CrewAI.
    # It manages agent execution, task sequencing, and context passing.
    #
    # Process.sequential = tasks run one after another in the order listed:
    #   data_task → news_task → report_task
    #
    # Alternative: Process.hierarchical uses a manager agent to delegate,
    # but sequential is simpler and sufficient for this 3-agent pipeline.
    # -----------------------------------------------------------------------
    crew = Crew(
        agents=[data_analyst, news_analyst, research_analyst],
        tasks=[data_task, news_task, report_task],
        process=Process.sequential,
        verbose=True  # logs each agent's reasoning steps to the terminal
    )

    # kickoff() starts the crew execution and blocks until all tasks complete
    # returns a CrewOutput object — converting to str gives the final report text
    result = crew.kickoff()
    return str(result)


# ---------------------------------------------------------------------------
# CLI entry point — allows running analysis directly from the terminal:
#   python main.py
# When imported by app.py, this block is skipped automatically.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    ticker = input("Enter stock ticker (e.g. AAPL, TSLA, NVDA): ")
    report = run_analysis(ticker)

    # Visual separator to clearly mark where agent logs end and report begins
    print("\n" + "="*60)
    print(report)