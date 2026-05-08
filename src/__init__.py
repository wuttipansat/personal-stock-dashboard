import requests
import pandas as pd
from io import StringIO

def fetch(symbol: str) -> pd.DataFrame:

    url = f"https://stooq.com/q/d/l/?s={symbol.lower()}&i=d"

    headers = {
        "User-Agent": "Mozilla/5.0 Personal Stock Dashboard"
    }

    response = requests.get(url, header=headers, timeout=10)
    response.raise_for_status()

    df = pd.read_csv(StringIO(response.text))

    if df.empty:
        raise ValueError(f"No data found for {symbol}")
    
    required_columns = {"Date", "Open", "High", "Low", "Close", "Volume"}

    if not required_columns.issubset(df.columns):
        raise ValueError(f"Invaalid data format for {symbol}")
    
    df["Date"] = pd.to_datetime(df['Date'])

    return df

