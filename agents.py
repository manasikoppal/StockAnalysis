from crewai import Agent, LLM
from tools import get_stock_data, get_financials, get_sec_filings, get_stock_news
import os
from dotenv import load_dotenv

# Load environment variables from .env file (GROQ_API_KEY)
# This keeps secrets out of the codebase — never hardcode API keys
load_dotenv()

# ---------------------------------------------------------------------------
# LLM Configuration
# Using Groq as our inference provider — it's free and significantly faster
# than OpenAI for the same model size. llama-3.3-70b-versatile is Groq's
# current recommended production model for tool-calling tasks.
# To switch providers, just change the model string e.g. "openai/gpt-4o"
# ---------------------------------------------------------------------------
llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)


def create_agents():
    # -----------------------------------------------------------------------
    # Agent 1: Stock Data Analyst
    # Responsibility: quantitative data only — prices, ratios, financials
    # Only given tools that fetch numbers, not news or qualitative info.
    # Separation of concerns makes each agent's output more focused and
    # reliable — agents perform better with narrow, well-defined scopes.
    # -----------------------------------------------------------------------
    data_analyst = Agent(
        role="Stock Data Analyst",
        goal="Fetch and analyze quantitative stock data including prices, volumes, and financial ratios",
        backstory="""You are an expert quantitative analyst with 10 years of experience 
        analyzing stock market data. You excel at interpreting financial metrics and 
        identifying trends from raw data.""",
        tools=[get_stock_data, get_financials],  # only quantitative tools
        llm=llm,
        verbose=True  # prints agent reasoning to terminal — useful for debugging
    )

    # -----------------------------------------------------------------------
    # Agent 2: Financial News Analyst
    # Responsibility: qualitative signals — news sentiment, business context
    # Given news and SEC tools so it focuses on narrative, not numbers.
    # Backstory is crafted to make the LLM adopt the right reasoning style —
    # "journalist turned analyst" primes it to think about signal vs noise.
    # -----------------------------------------------------------------------
    news_analyst = Agent(
        role="Financial News Analyst",
        goal="Analyze recent news and company background to assess sentiment and business health",
        backstory="""You are a financial journalist turned analyst who specializes in 
        understanding how news and business fundamentals impact stock performance. 
        You have a talent for cutting through noise to find signal.""",
        tools=[get_stock_news, get_sec_filings],  # only qualitative tools
        llm=llm,
        verbose=True
    )

    # -----------------------------------------------------------------------
    # Agent 3: Senior Research Analyst
    # Responsibility: synthesis only — no tools needed
    # This agent receives outputs from agents 1 and 2 via task context and
    # produces the final BUY/HOLD/SELL report. Giving it no tools forces it
    # to reason purely from what the other agents discovered, preventing it
    # from going off-track by fetching its own data.
    # -----------------------------------------------------------------------
    research_analyst = Agent(
        role="Senior Investment Research Analyst",
        goal="Synthesize all data into a comprehensive research report with a clear recommendation",
        backstory="""You are a senior analyst at a top investment bank with expertise in 
        producing clear, actionable research reports. You synthesize quantitative data, 
        news sentiment, and business fundamentals into buy/hold/sell recommendations.""",
        tools=[],  # intentionally no tools — synthesis agent only
        llm=llm,
        verbose=True
    )

    return data_analyst, news_analyst, research_analyst