import streamlit as st
import pandas as pd

from src.services.market_data import get_latest_quote, get_stock_history

st.set_page_config(
    page_title="Personal Stock Dashboard",
    layout="wide"
)

st.title("Personal Stock Dashboard")

watchlist = {
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Google": "GOOGL",
    "Nvidia": "NVDA",
    "Advanced Micro Devices": "AMD",
    "Taiwan Semiconductor": "TSM",
}

period_options = {
    "1 Month": {
        "period": "1mo",
        "interval": "1d"
    },
    "6 Months": {
        "period": "6mo",
        "interval": "1d"
    },
    "1 Year": {
        "period": "1y",
        "interval": "1d"
    },
    "5 Years": {
        "period": "5y",
        "interval": "1wk"
    }
}


selected_name = st.sidebar.selectbox("Ticker", list(watchlist.keys()))
selected_symbol = watchlist[selected_name]

selected_period_label = st.sidebar.selectbox("Period",list(period_options.keys()))
selected_period = period_options[selected_period_label]["period"]
selected_interval = period_options[selected_period_label]["interval"]




try:
    quote = get_latest_quote(selected_symbol)
    history = get_stock_history(selected_symbol, period=selected_period, interval=selected_interval)

    st.subheader(f"{selected_name} ({selected_symbol})")

    col1, col2, col3 = st.columns(3)

    col1.metric("Price", quote["price"], quote["change"])
    col2.metric("Change %", f"{quote['change_pct']} %")
    col3.metric("Volume", f"{quote['volume']:,}")

    st.caption(f"Latest data date: {quote['date'].date()}")
    st.subheader(f"Price History - {selected_period_label}")
    st.line_chart(history.set_index("Date")["Close"])

    st.subheader("Raw Historical Data")
    st.dataframe(history.tail(20), use_container_width=True)

except Exception as e:
    st.error("Cannot fetch stock data")
    st.write(e)

st.subheader("Watchlist")

rows = []

for name, symbol in watchlist.items():
    try:
        q = get_latest_quote(symbol)

        rows.append({
            'name': name,
            'ticker': q['ticker'],
            'price': q['price'],
            'change': q['change'],
            'change_pct': q['change_pct'],
            'volume': q['volume'],
            'date': q['date'].date()
        })

    except Exception:
        rows.append({
            'name': name,
            'ticker': symbol,
            'price': None,
            'change': None,
            'change_pct': None,
            'volume': None,
            'date': None
        })

watchlist_df = pd.DataFrame(rows)
st.dataframe(watchlist_df, use_container_width=True)