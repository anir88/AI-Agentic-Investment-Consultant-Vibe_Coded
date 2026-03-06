#Python code to get the NSE stock listings based on the user prompt and get the investment advise by AI models

import streamlit as st
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from utils.email_handler import EmailHandler

# Load environment variables
load_dotenv()

# Page configuration (must be first Streamlit call)
st.set_page_config(
    page_title="NSE Investment Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cache the LLM analysis to avoid re-running for same ticker
@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_ai_analysis(ticker, price, high_52w, low_52w, ytd_change, market_cap, pe_ratio, model_name):
    """Get AI analysis from Ollama (cached for 1 hour)"""
    model = OllamaLLM(model=model_name)
    template = """You are a financial advisor specializing in NSE stocks.
Based on the stock data provided, provide a direct investment analysis report.

Stock Ticker: {ticker}
Current Price: {price}
52-week High: {high_52w}
52-week Low: {low_52w}
YTD Change: {ytd_change}
Market Cap: {market_cap}
P/E Ratio: {pe_ratio}

Provide a complete analysis report with:
1. Current market position and performance summary
2. Clear Buy/Sell/Hold recommendation with reasoning
3. Key risk factors identified
4. Price target range for next 6-12 months
5. Investment outlook and key drivers

Be direct and provide actionable insights without asking for additional user information."""
    
    ticker_prompt = ChatPromptTemplate.from_template(template)
    chain = ticker_prompt | model
    
    response = chain.invoke({
        "ticker": ticker,
        "price": price,
        "high_52w": high_52w,
        "low_52w": low_52w,
        "ytd_change": f"{ytd_change}%" if ytd_change != 'N/A' else ytd_change,
        "market_cap": market_cap,
        "pe_ratio": pe_ratio
    })
    
    return response


def main():
    """Main application function"""
    
    # Custom CSS
    st.markdown("""
        <style>
        /* Mobile responsiveness improvements */
        @media (max-width: 768px) {
            .main {
                padding: 1rem !important;
            }
            .stMetric {
                font-size: 14px !important;
                padding: 8px !important;
            }
            .stButton button {
                width: 100% !important;
                margin: 2px 0 !important;
            }
            .stTextInput input {
                font-size: 16px !important; /* Prevents zoom on iOS */
            }
        }
        /* General styles */
        .main {
            padding: 2rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            padding: 10px;
            border-radius: 5px;
        }
        </style>
    """, unsafe_allow_html=True)

    # Initialize session state
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []

    # Header
    st.title("📈 NSE Investment Advisor")
    st.markdown("AI-powered investment analysis for NSE stocks using financial data and LLM insights")

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        model_name = st.text_input(
            "Ollama Model",
            value="qwen3.5:2b",
            help="Enter the Ollama model name to use"
        )
        
        period = st.selectbox(
            "Historical Data Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            index=3,
            help="Period for historical stock data"
        )
        
        st.divider()
        st.subheader("📧 Email Settings")
        email_enabled = st.checkbox("Enable Email Notifications", value=False)
        
        if email_enabled:
            recipient_email = st.text_input("Recipient Email", placeholder="user@example.com")
        else:
            recipient_email = None
        
        st.divider()
        st.subheader("⚡ Performance")
        st.info("💡 **Tip:** Analysis results are cached for 1 hour. Repeated analyses of the same stock will be instant!")

    # Main content
    col1, col2 = st.columns([2, 1])

    with col1:
        ticker_input = st.text_input(
            "Enter Stock Ticker",
            placeholder="e.g., TCS, INFY, RELIANCE",
            help="NSE stock ticker symbol (with or without .NS suffix)"
        ).upper()

    with col2:
        analyze_button = st.button("🔍 Analyze Stock", use_container_width=True)

    st.divider()

    if analyze_button and ticker_input:
        progress_placeholder = st.empty()
        status_placeholder = st.empty()
        
        try:
            # Add .NS suffix for NSE stocks if not already present
            ticker = ticker_input if '.' in ticker_input else f"{ticker_input}.NS"
            
            # Step 1: Fetch stock data
            progress_placeholder.progress(20, text="📊 Fetching stock data...")
            
            try:
                stock = yf.Ticker(ticker)
                stock_info = stock.info
                
                # Check if we got valid data
                if not stock_info or 'regularMarketPrice' not in stock_info and 'currentPrice' not in stock_info:
                    raise ValueError("No data found")
                    
            except Exception as yahoo_error:
                # Try without .NS suffix if it failed
                if ticker.endswith('.NS'):
                    ticker_fallback = ticker.replace('.NS', '')
                    stock = yf.Ticker(ticker_fallback)
                    stock_info = stock.info
                else:
                    st.error(f"❌ Stock not found: {ticker_input}")
                    st.info("📝 For NSE stocks, try using the format: `TCS.NS` or just `TCS`")
                    st.warning("Common NSE tickers: TCS, INFY, RELIANCE, HDFC, ITC, LT, BAJAJ")
                    st.stop()
            
            # Step 2: Calculate metrics
            progress_placeholder.progress(40, text="📈 Calculating metrics...")
            
            current_price = stock_info.get('currentPrice') or stock_info.get('regularMarketPrice', 'N/A')
            high_52w = stock_info.get('fiftyTwoWeekHigh', 'N/A')
            low_52w = stock_info.get('fiftyTwoWeekLow', 'N/A')
            market_cap = stock_info.get('marketCap', 'N/A')
            pe_ratio = stock_info.get('trailingPE', 'N/A')
            
            # Get historical data for YTD change
            hist_data = stock.history(period=period)
            ytd_start = datetime.now().replace(month=1, day=1)
            ytd_data = stock.history(start=ytd_start)
            
            if len(ytd_data) > 0:
                ytd_change = ((current_price - ytd_data.iloc[0]['Close']) / ytd_data.iloc[0]['Close'] * 100) if current_price != 'N/A' else 'N/A'
            else:
                ytd_change = 'N/A'
            
            # Step 3: Get AI analysis (this is the slowest part)
            progress_placeholder.progress(60, text="🤖 Generating AI analysis (this may take 30-120 seconds)...")
            status_placeholder.info("ℹ️ Ollama is generating the analysis. Please wait...")
            
            response = get_ai_analysis(
                ticker=ticker,
                price=current_price,
                high_52w=high_52w,
                low_52w=low_52w,
                ytd_change=ytd_change,
                market_cap=market_cap,
                pe_ratio=pe_ratio,
                model_name=model_name
            )
            
            progress_placeholder.progress(100, text="✅ Analysis complete!")
            status_placeholder.empty()
            
            # Display metrics
            metric_cols = st.columns(5)
            with metric_cols[0]:
                st.metric("Current Price", f"₹{current_price}" if current_price != 'N/A' else 'N/A')
            with metric_cols[1]:
                st.metric("52W High", f"₹{high_52w}" if high_52w != 'N/A' else 'N/A')
            with metric_cols[2]:
                st.metric("52W Low", f"₹{low_52w}" if low_52w != 'N/A' else 'N/A')
            with metric_cols[3]:
                st.metric("YTD Change", f"{ytd_change}%" if ytd_change != 'N/A' else 'N/A')
            with metric_cols[4]:
                st.metric("P/E Ratio", pe_ratio if pe_ratio != 'N/A' else 'N/A')
            
            st.divider()
            
            # Display AI Analysis
            st.subheader(f"🤖 AI Investment Analysis for {ticker}")
            st.write(response)
            
            # Display historical chart
            if len(hist_data) > 0:
                st.subheader("📊 Price History")
                st.line_chart(hist_data['Close'])
            
            # Store in history
            analysis_record = {
                "timestamp": datetime.now(),
                "ticker": ticker,
                "price": current_price,
                "analysis": response,
                "email_sent": False
            }
            st.session_state.analysis_history.append(analysis_record)
            
            # Email functionality
            if email_enabled and recipient_email:
                progress_placeholder.progress(90, text="📧 Sending email...")
                
                email_handler = EmailHandler()
                success = email_handler.send_analysis_email(
                    recipient_email=recipient_email,
                    ticker=ticker,
                    analysis=response,
                    stock_data={
                        "price": current_price,
                        "high_52w": high_52w,
                        "low_52w": low_52w,
                        "ytd_change": ytd_change,
                        "pe_ratio": pe_ratio
                    }
                )
                
                if success:
                    st.success(f"✅ Analysis email sent to {recipient_email}")
                    analysis_record["email_sent"] = True
                else:
                    st.error("❌ Failed to send email. Check your .env configuration.")
            
            # Clear progress
            progress_placeholder.empty()
            
            st.divider()
            
            # Action buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("💾 Save Analysis", use_container_width=True):
                    st.success("Analysis saved to history")
            with col2:
                if st.button("📧 Send via Email", use_container_width=True):
                    if recipient_email:
                        email_handler = EmailHandler()
                        success = email_handler.send_analysis_email(
                            recipient_email=recipient_email,
                            ticker=ticker,
                            analysis=response,
                            stock_data={
                                "price": current_price,
                                "high_52w": high_52w,
                                "low_52w": low_52w,
                                "ytd_change": ytd_change,
                                "pe_ratio": pe_ratio
                            }
                        )
                        if success:
                            st.success(f"Email sent to {recipient_email}")
                        else:
                            st.error("Failed to send email")
                    else:
                        st.warning("Please enable email and enter recipient")
            with col3:
                if st.button("🔄 New Analysis", use_container_width=True):
                    st.rerun()
        
        except Exception as e:
            progress_placeholder.empty()
            status_placeholder.empty()
            st.error(f"❌ Error: {str(e)}")
            st.info("Make sure Ollama is running with the specified model")

    # Show analysis history
    if st.session_state.analysis_history:
        st.divider()
        st.subheader("📜 Analysis History")
        
        for i, record in enumerate(reversed(st.session_state.analysis_history)):
            with st.expander(f"{record['ticker']} - {record['timestamp'].strftime('%Y-%m-%d %H:%M')}"):
                st.write(f"**Price:** ₹{record['price']}")
                st.write(record['analysis'])
                if record['email_sent']:
                    st.success("✅ Email sent")


if __name__ == "__main__":
    main()
