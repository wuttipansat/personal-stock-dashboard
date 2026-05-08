import requests
import pandas as pd


def fetch(symbol: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"

    params = {
        "range": period,
        "interval": interval,
        "events": "history",
        "includeAdjustedClose": "true"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 Personal Stock Dashboard"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=(5, 30)
    )
    response.raise_for_status()

    data = response.json()

    chart = data.get("chart", {})
    error = chart.get("error")

    if error:
        raise ValueError(f"Yahoo Finance error for {symbol}: {error}")

    results = chart.get("result")

    if not results:
        raise ValueError(f"No data found for {symbol}")

    result = results[0]

    timestamps = result.get("timestamp", [])
    quote = result.get("indicators", {}).get("quote", [{}])[0]

    if not timestamps or not quote:
        raise ValueError(f"Invalid Yahoo response for {symbol}")

    df = pd.DataFrame({
        "Date": pd.to_datetime(timestamps, unit="s"),
        "Open": quote.get("open"),
        "High": quote.get("high"),
        "Low": quote.get("low"),
        "Close": quote.get("close"),
        "Volume": quote.get("volume")
    })

    df = df.dropna(subset=["Close"])
    df = df.sort_values("Date")

    if df.empty:
        raise ValueError(f"No valid price data for {symbol}")

    return df