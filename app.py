import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from main import run_analysis  # core CrewAI pipeline

# ---------------------------------------------------------------------------
# app.py is the presentation layer — it handles all UI rendering.
# Architecture is intentionally separated:
#   tools.py  → data fetching
#   agents.py → agent definitions
#   tasks.py  → task definitions
#   main.py   → orchestration
#   app.py    → UI only (this file)
# This separation makes it easy to swap the UI (e.g. FastAPI) without
# touching any of the core agent logic.
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Stock Research Assistant",
    page_icon="📈",
    layout="wide"  # wide layout makes better use of screen for charts + stats
)

st.title("AI Stock Research Assistant")
st.caption("Powered by CrewAI + Groq + Yahoo Finance")

# Text input for ticker symbol — user types e.g. AAPL, TSLA, NVDA
ticker_input = st.text_input("Enter Stock Ticker", placeholder="e.g. AAPL, TSLA, NVDA, MSFT")

# Only trigger analysis when button is clicked AND input is not empty
if st.button("Run Analysis", type="primary") and ticker_input:
    ticker = ticker_input.upper().strip()

    # -----------------------------------------------------------------------
    # Section 1: Price Chart + Quick Stats (renders instantly from yfinance)
    # This section loads before the AI report so the user sees something
    # immediately rather than staring at a blank screen for 30-60 seconds.
    # -----------------------------------------------------------------------
    col1, col2 = st.columns([2, 1])  # 2:1 ratio gives more space to the chart

    with col1:
        st.subheader(f"{ticker} — 3 Month Price History")
        stock = yf.Ticker(ticker)
        hist = stock.history(period="3mo")

        # Plotly used instead of Streamlit's built-in charts for more
        # control over styling — green line matches finance app conventions
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist['Close'],
            mode='lines', name='Close Price',
            line=dict(color='#00C805', width=2)  # green = standard for price charts
        ))
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Price (USD)",
            height=350,
            margin=dict(l=0, r=0, t=0, b=0)  # remove padding for cleaner look
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Quick Stats")
        info = stock.info

        # st.metric renders a clean card with label + value
        # .get() with fallback prevents crashes if yfinance doesn't return a field
        st.metric("Current Price", f"${info.get('currentPrice', 'N/A')}")
        st.metric("52W High", f"${info.get('fiftyTwoWeekHigh', 'N/A')}")
        st.metric("52W Low", f"${info.get('fiftyTwoWeekLow', 'N/A')}")
        # Dividing by 1e9 converts raw bytes to billions for readability
        st.metric("Market Cap", f"${info.get('marketCap', 0)/1e9:.1f}B")
        st.metric("P/E Ratio", f"{info.get('trailingPE', 'N/A')}")

    # -----------------------------------------------------------------------
    # Section 2: AI Research Report (takes 30-60 seconds to generate)
    # The spinner gives the user feedback that work is happening.
    # The entire CrewAI pipeline runs inside the try block so any agent
    # failures are caught gracefully and shown as user-friendly error messages
    # rather than crashing the app with a raw Python traceback.
    # -----------------------------------------------------------------------
    st.subheader("🤖 AI Research Report")
    with st.spinner("Agents are analyzing... this takes 30-60 seconds"):
        try:
            report = run_analysis(ticker)

            # Render report as markdown — agents naturally return formatted text
            st.markdown(report)

            # Download button lets users save the report as a .txt file
            # Useful for sharing or keeping a record of the analysis
            st.download_button(
                label="📥 Download Report",
                data=report,
                file_name=f"{ticker}_research_report.txt",
                mime="text/plain"
            )
        except Exception as e:
            # Show the actual error for debugging during development
            st.error(f"Analysis failed: {str(e)}")
            st.info("Try again or try a different ticker.")