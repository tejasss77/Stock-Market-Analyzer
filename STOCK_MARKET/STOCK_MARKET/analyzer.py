import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import StringIO

# ---------------- Core Functions ----------------

def enrich(df: pd.DataFrame) -> pd.DataFrame:
    df["pct_change"] = (df["Close"] - df["Open"]) / df["Open"] * 100
    df["candle"] = np.where(df["Close"] > df["Open"], "Bullish",
                     np.where(df["Close"] < df["Open"], "Bearish", "Doji"))
    df["MA7"] = df["Close"].rolling(7).mean()
    df["MA30"] = df["Close"].rolling(30).mean()
    df["log_ret"] = np.log(df["Close"]).diff()
    return df

def key_stats(df: pd.DataFrame) -> dict:
    return {
        "Date range": f"{df['Date'].min().date()} → {df['Date'].max().date()}",
        "Highest price": float(df["High"].max()),
        "Lowest price": float(df["Low"].min()),
        "Average close": float(df["Close"].mean()),
        "Max up day (%)": float(df["pct_change"].max()),
        "Max down day (%)": float(df["pct_change"].min()),
        "Bullish days": int((df['candle'] == 'Bullish').sum()),
        "Bearish days": int((df['candle'] == 'Bearish').sum()),
        "Doji days": int((df['candle'] == 'Doji').sum()),
        "Annualized volatility (%)": float(df["log_ret"].std(ddof=1) * np.sqrt(252) * 100)
    }

def generate_summary_text(stats: dict, suggestion: str) -> str:
    lines = ["Stock Market Candle Data Analyzer Summary", "========================================="]
    for k, v in stats.items():
        lines.append(f"{k}: {v}")
    lines.append(f"\nBuy/Sell Suggestion: {suggestion}")
    lines.append("\nNotes:")
    lines.append("- pct_change is computed from Open to Close.")
    lines.append("- Annualized volatility uses log returns with 252 trading days.")
    return "\n".join(lines)

# ---------------- Streamlit App ----------------

st.set_page_config(page_title="Stock Analyzer", layout="wide")
st.title("📈 Stock Market Candle Data Analyzer")

uploaded_file = st.file_uploader("Upload your CSV file", type="csv")

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.sort_values("Date").reset_index(drop=True)
        
        df = enrich(df)
        stats = key_stats(df)

        # ---------------- Buy/Sell Suggestion ----------------
        last_row = df.iloc[-1]
        if last_row["Close"] > last_row["MA7"] > last_row["MA30"] and last_row["pct_change"] > 0:
            suggestion = "✅ Strong Buy"
        elif last_row["Close"] < last_row["MA7"] < last_row["MA30"] and last_row["pct_change"] < 0:
            suggestion = "❌ Sell / Wait"
        else:
            suggestion = "⚪ Hold / Neutral"

        # Show key stats
        st.subheader("Key Stock Stats")
        for k, v in stats.items():
            st.write(f"**{k}:** {v}")

        st.subheader("💡 Buy/Sell Suggestion")
        st.write(f"Based on the latest data: **{suggestion}**")
        
        # Generate summary text for download
        summary_text = generate_summary_text(stats, suggestion)
        st.download_button(
            label="📥 Download Summary as TXT",
            data=summary_text,
            file_name="summary.txt",
            mime="text/plain"
        )
        
        # Charts
        st.subheader("Closing Price with Moving Averages")
        fig, ax = plt.subplots(figsize=(10,5))
        ax.plot(df["Date"], df["Close"], label="Close", linewidth=2)
        ax.plot(df["Date"], df["MA7"], label="MA7", linestyle="--")
        ax.plot(df["Date"], df["MA30"], label="MA30", linestyle="--")
        ax.set_xlabel("Date"); ax.set_ylabel("Price")
        ax.legend()
        st.pyplot(fig)
        
        st.subheader("Volume Traded Over Time")
        fig, ax = plt.subplots(figsize=(10,4))
        ax.bar(df["Date"], df["Volume"])
        ax.set_xlabel("Date"); ax.set_ylabel("Volume")
        st.pyplot(fig)
        
        st.subheader("Histogram of Daily % Change")
        fig, ax = plt.subplots(figsize=(8,5))
        df["pct_change"].hist(bins=40, ax=ax)
        ax.set_xlabel("% Change")
        ax.set_ylabel("Frequency")
        st.pyplot(fig)
        
    except Exception as e:
        st.error(f"Error processing file: {e}")
else:
    st.info("Please upload a CSV file to analyze.")