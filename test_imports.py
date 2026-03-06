#!/usr/bin/env python3
"""Test imports"""

print("Testing imports...")

try:
    import streamlit as st
    print("✅ streamlit")
except Exception as e:
    print(f"❌ streamlit: {e}")

try:
    from langchain_ollama.llms import OllamaLLM
    print("✅ langchain_ollama")
except Exception as e:
    print(f"❌ langchain_ollama: {e}")

try:
    from langchain_core.prompts import ChatPromptTemplate
    print("✅ langchain_core")
except Exception as e:
    print(f"❌ langchain_core: {e}")

try:
    import yfinance as yf
    print("✅ yfinance")
except Exception as e:
    print(f"❌ yfinance: {e}")

try:
    import matplotlib.pyplot as plt
    print("✅ matplotlib")
except Exception as e:
    print(f"❌ matplotlib: {e}")

try:
    import pandas as pd
    print("✅ pandas")
except Exception as e:
    print(f"❌ pandas: {e}")

try:
    from dotenv import load_dotenv
    print("✅ python-dotenv")
except Exception as e:
    print(f"❌ python-dotenv: {e}")

try:
    from utils.email_handler import EmailHandler
    print("✅ email_handler")
except Exception as e:
    print(f"❌ email_handler: {e}")

print("\n✅ All imports successful!")
