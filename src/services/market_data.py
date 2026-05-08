import streamlit as st

from src.scrapers.scraper import fetch


@st.cache_data(ttl=300)
def get_stock_history(symbol: str, period: str = "1y", interval: str = "1d"):
    return fetch(symbol, period=period, interval=interval)


def get_latest_quote(symbol: str):
    df = get_stock_history(symbol, period="1mo", interval="1d")

    if len(df) < 2:
        raise ValueError(f"Not enough data for {symbol}")

    latest = df.iloc[-1]
    previous = df.iloc[-2]

    price = latest["Close"]
    prev_price = previous["Close"]

    change = price - prev_price
    change_pct = (change / prev_price) * 100

    return {
        "ticker": symbol,
        "price": round(price, 2),
        "change": round(change, 2),
        "change_pct": round(change_pct, 2),
        "volume": int(latest["Volume"]),
        "date": latest["Date"]
    }