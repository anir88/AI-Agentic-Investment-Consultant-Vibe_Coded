"""Email handling module for sending investment analysis reports"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


class EmailHandler:
    """Handles sending investment analysis emails"""
    
    def __init__(self):
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
    
    def _validate_config(self):
        """Validate email configuration"""
        if not self.sender_email or not self.sender_password:
            return False, "Sender email or password not configured in .env file"
        return True, ""
    
    def send_analysis_email(self, recipient_email, ticker, analysis, stock_data):
        """
        Send investment analysis email
        
        Args:
            recipient_email: Email address to send to
            ticker: Stock ticker symbol
            analysis: AI analysis text
            stock_data: Dictionary with stock metrics
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        
        is_valid, error_msg = self._validate_config()
        if not is_valid:
            print(f"Email Configuration Error: {error_msg}")
            return False
        
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = f"NSE Investment Analysis: {ticker}"
            message["From"] = self.sender_email
            message["To"] = recipient_email
            
            # Create HTML email body
            html_body = self._create_html_body(ticker, analysis, stock_data)
            
            # Attach HTML
            part = MIMEText(html_body, "html")
            message.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())
            
            return True
        
        except smtplib.SMTPAuthenticationError:
            print("Error: Invalid email credentials. Check SENDER_EMAIL and SENDER_PASSWORD in .env")
            return False
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
    
    def _create_html_body(self, ticker, analysis, stock_data):
        """Create HTML email body"""
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; background-color: #f5f5f5; }}
                    .container {{ max-width: 800px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; }}
                    .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; text-align: center; }}
                    .metrics {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin: 20px 0; }}
                    .metric-box {{ background-color: #ecf0f1; padding: 15px; border-radius: 5px; border-left: 4px solid #3498db; }}
                    .metric-label {{ font-size: 12px; color: #7f8c8d; text-transform: uppercase; }}
                    .metric-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
                    .analysis {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; border-left: 4px solid #27ae60; margin: 20px 0; }}
                    .footer {{ text-align: center; color: #7f8c8d; font-size: 12px; margin-top: 20px; border-top: 1px solid #ecf0f1; padding-top: 10px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>📈 NSE Investment Analysis Report</h1>
                        <p>Stock Ticker: <strong>{ticker}</strong></p>
                    </div>
                    
                    <div class="metrics">
                        <div class="metric-box">
                            <div class="metric-label">Current Price</div>
                            <div class="metric-value">₹{stock_data.get('price', 'N/A')}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">52-Week High</div>
                            <div class="metric-value">₹{stock_data.get('high_52w', 'N/A')}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">52-Week Low</div>
                            <div class="metric-value">₹{stock_data.get('low_52w', 'N/A')}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">P/E Ratio</div>
                            <div class="metric-value">{stock_data.get('pe_ratio', 'N/A')}</div>
                        </div>
                    </div>
                    
                    <div class="analysis">
                        <h2>AI Investment Analysis</h2>
                        <p>{analysis.replace(chr(10), '<br>')}</p>
                    </div>
                    
                    <div class="footer">
                        <p>Generated on {timestamp}</p>
                        <p>This analysis is for informational purposes only. Please consult with a financial advisor before making investment decisions.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return html
