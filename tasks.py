from crewai import Task

# ---------------------------------------------------------------------------
# Tasks define WHAT each agent needs to do and WHAT output is expected.
# Think of tasks as job descriptions handed to each agent.
# The order tasks are created matters — context chaining depends on it.
# ---------------------------------------------------------------------------

def create_tasks(data_analyst, news_analyst, research_analyst, ticker: str):

    # -----------------------------------------------------------------------
    # Task 1: Quantitative Data Collection
    # Assigned to data_analyst — fetches and interprets raw financial numbers.
    # The ticker is injected into the description via f-string so the agent
    # knows exactly which stock to research without any ambiguity.
    # -----------------------------------------------------------------------
    data_task = Task(
        description=f"""
        Analyze the stock {ticker}. Use your tools to:
        1. Fetch current price, 52-week range, volume and market cap
        2. Get key financial ratios (PE, ROE, margins, growth)
        3. Summarize the quantitative health of this stock
        Ticker symbol: {ticker}
        """,
        # expected_output guides the LLM on the format and depth of response
        # — more specific = more consistent outputs across different tickers
        expected_output="A structured summary of all quantitative metrics and what they indicate",
        agent=data_analyst
    )

    # -----------------------------------------------------------------------
    # Task 2: News & Sentiment Analysis
    # Assigned to news_analyst — runs in parallel with data_task conceptually
    # but sequentially in execution. Keeps qualitative research separate from
    # quantitative so the final report has clearly sourced insights.
    # -----------------------------------------------------------------------
    news_task = Task(
        description=f"""
        Research the news and business background for {ticker}. Use your tools to:
        1. Fetch the 5 most recent news headlines
        2. Get the company business description and sector info
        3. Assess overall news sentiment (positive/negative/neutral)
        Ticker symbol: {ticker}
        """,
        expected_output="A sentiment summary and key business context points",
        agent=news_analyst
    )

    # -----------------------------------------------------------------------
    # Task 3: Final Research Report (Synthesis)
    # Assigned to research_analyst — this is the most important task.
    # context=[data_task, news_task] is the key CrewAI pattern here:
    # it passes the completed outputs of both previous tasks as input,
    # allowing the research analyst to synthesize everything into one report.
    # Without context chaining, the third agent would have no data to work with.
    # -----------------------------------------------------------------------
    report_task = Task(
        description=f"""
        Using the quantitative analysis and news sentiment provided by your colleagues,
        write a comprehensive 1-page investment research report for {ticker} that includes:
        1. Executive Summary (2-3 sentences)
        2. Key Financial Metrics (bullet points)
        3. News Sentiment & Business Outlook
        4. Risks to consider
        5. Recommendation: BUY / HOLD / SELL with reasoning

        Be specific, professional, and concise.
        """,
        expected_output="A complete investment research report with a clear BUY/HOLD/SELL recommendation",
        agent=research_analyst,
        # context chains the outputs of data_task and news_task into this task
        # this is what makes the pipeline work as a team, not just 3 solo agents
        context=[data_task, news_task]
    )

    return data_task, news_task, report_task