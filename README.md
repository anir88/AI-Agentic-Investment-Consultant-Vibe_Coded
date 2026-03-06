# NSE Investment Advisor 📈

An AI-powered investment analysis tool for NSE stocks using Ollama LLM, Streamlit UI, and automated email reporting.

## Features

- 🤖 **AI Investment Analysis**: Uses Ollama LLM to provide detailed investment advice
- 📊 **Real-time Stock Data**: Integrates with Yahoo Finance for current market data
- 🎨 **Interactive Streamlit UI**: Beautiful, user-friendly web interface
- 📧 **Email Reports**: Automatically send analysis reports via email
- 📈 **Price Charts**: Historical price visualization
- 💾 **Analysis History**: Track all previous analyses in the session
- 📱 **Mobile Responsive**: Works perfectly on Android phones and tablets

## Mobile/Android Support 📱

This app works seamlessly on Android devices! Here are your options:

### Quick Start (Recommended):
1. **Deploy to Streamlit Cloud** (Free, 5 minutes)
2. **Access via mobile browser** on your Android phone
3. **Full functionality** - analyze stocks anywhere!

### Detailed Android Guide:
See [ANDROID_DEPLOYMENT.md](ANDROID_DEPLOYMENT.md) for complete mobile deployment instructions.

## Installation

1. **Clone/Setup the project**:
   ```bash
   cd "AI Agentic Investment Consultant"
   ```

2. **Create a virtual environment** (if not already created):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your email configuration:
   ```
   SENDER_EMAIL=your-email@gmail.com
   SENDER_PASSWORD=your-app-password
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   ```

## Setup Instructions

### For Gmail Users:
1. Enable 2-Factor Authentication on your Gmail account
2. Go to [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Select "Mail" and "Windows Computer" (or your device)
4. Copy the 16-character password
5. Paste it as `SENDER_PASSWORD` in your `.env` file

### For Other Email Providers:
- **Outlook/Office365**: `smtp.office365.com:587`
- **Yahoo**: `smtp.mail.yahoo.com:587`
- **Custom SMTP**: Update `SMTP_SERVER` and `SMTP_PORT` accordingly

## Running the Application

1. **Make sure Ollama is running** with your chosen model:
   ```bash
   ollama serve
   # In another terminal, pull the model if needed:
   ollama pull qwen3.5:2b
   ```

2. **Run the Streamlit app**:
   ```bash
   streamlit run main.py
   ```

3. **Access the app**:
   - Open your browser to `http://localhost:8501`
   - Enter a stock ticker (e.g., TCS, INFY, RELIANCE)
   - Click "Analyze Stock"

## Usage

### Basic Analysis:
1. Enter a valid NSE stock ticker
2. Select historical data period (1mo to 5y)
3. Click "Analyze Stock"
4. View AI analysis and price charts

### Send Analysis via Email:
1. Enable "Email Notifications" in the sidebar
2. Enter recipient email address
3. Click "Analyze Stock" (auto-sends if email is configured)
4. Or use the "Send via Email" button after analysis

### Configuration Options:
- **Ollama Model**: Change the model used for analysis
- **Historical Data Period**: Adjust the timeframe for historical analysis
- **Email Settings**: Toggle email notifications and specify recipient

## File Structure

```
AI Agentic Investment Consultant/
├── main.py                 # Streamlit web application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment configuration template
├── .env                   # Your actual environment configuration (create from .env.example)
├── utils/
│   ├── __init__.py
│   └── email_handler.py   # Email sending functionality
└── README.md              # This file
```

## Dependencies

- **langchain**: LLM framework
- **langchain-ollama**: Ollama integration
- **streamlit**: Web UI framework
- **yfinance**: Stock data retrieval
- **python-dotenv**: Environment variable management
- **pandas**: Data manipulation
- **matplotlib**: Charting

## Troubleshooting

### "Ollama model not found"
- Make sure Ollama is running: `ollama serve`
- Pull the model: `ollama pull qwen3.5:2b`
- Check the model name in sidebar settings

### "Email sending failed"
- Verify `.env` file has correct email/password
- For Gmail: Check if App Password is used (not regular password)
- Check internet connection
- Try sending a test email

### "Stock data not available"
- Verify the ticker is correct
- Check ticker is listed on NSE (Indian stocks)
- Some stocks may have limited historical data

## Investment Disclaimer

This tool provides AI-generated investment analysis for informational purposes only. It is NOT financial advice. Always consult with a qualified financial advisor before making investment decisions. Past performance does not guarantee future results.

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, refer to the documentation above or check the application logs in the terminal.
