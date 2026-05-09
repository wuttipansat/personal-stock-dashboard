import streamlit as st
import pandas as pd
import plotly.express as px
from src.services.market_data import get_latest_quote, get_stock_history
from src.utils.portfolio import load_portfolio, save_portfolio, market_link, check_columns, allocate_shares

st.set_page_config(
    page_title="Personal Stock Dashboard",
    layout="wide"
)
st.markdown(
    """
    <style>
        /* Main app padding */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 1rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }

        /* Reduce vertical spacing between components */
        div[data-testid="stVerticalBlock"] {
            gap: 0.6rem;
        }

        /* Compact tabs */
        button[data-baseweb="tab"] {
            padding-top: 0.4rem;
            padding-bottom: 0.4rem;
            height: 2.4rem;
        }

        /* Compact headings */
        h1 {
            margin-bottom: 0.4rem;
        }

        h2, h3 {
            margin-top: 0.4rem;
            margin-bottom: 0.3rem;
        }

        /* Compact metrics */
        div[data-testid="stMetric"] {
            padding: 0.4rem 0.6rem;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.3rem;
        }

        div[data-testid="stMetricLabel"] {
            font-size: 0.85rem;
        }

        /* Compact dataframe/table area */
        div[data-testid="stDataFrame"] {
            margin-top: 0.2rem;
            margin-bottom: 0.2rem;
        }

        /* Compact plotly chart spacing */
        div[data-testid="stPlotlyChart"] {
            margin-top: 0rem;
            margin-bottom: 0rem;
        }

        /* Compact widgets */
        div[data-testid="stSelectbox"],
        div[data-testid="stNumberInput"],
        div[data-testid="stTextInput"],
        div[data-testid="stRadio"] {
            margin-bottom: 0.2rem;
        }

        /* Sidebar compact */
        section[data-testid="stSidebar"] .block-container {
            padding-top: 1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)


st.title("Personal Stock Dashboard")
tab1, tab2 = st.tabs(["Stock Watchlist", "Stock Portfolio"])
with tab1:
    st.header("📈 Stock Watchlist")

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


    col1, col2 = st.columns(2)

    with col1:
        selected_name = st.selectbox("Ticker", list(watchlist.keys()))
        selected_symbol = watchlist[selected_name]
    with col2:
        selected_period_label = st.selectbox("Period",list(period_options.keys()))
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

with tab2:

    col1, col2 = st.columns(2)
    with col1:
        st.header("💼 Stock Portfolio")

        st.write("Add your purchased stocks and visualize your portfolio allocation.")

    with col2:

        if "portfolio" not in st.session_state:
            st.session_state.portfolio = load_portfolio()

        with st.form("add_stock_form"):

            col1, col2, col3 = st.columns(3)

            with col1:
                ticker = st.text_input("Stock Ticker", placeholder="Example: AAPL")

            with col2: 
                shares = st.number_input("Number of Shares", min_value=0.0, step=1.0)

            with col3:
                buy_price = st.number_input("Buy Price per Share", min_value=0.0, step=1.0)

            submitted = st.form_submit_button("Add to Portfolio")

            if submitted:
                if ticker and shares > 0 and buy_price > 0:
                    total_value = shares * buy_price

                    new_row = pd.DataFrame([{
                        "Ticker": ticker.upper(),
                        "Shares": shares,
                        "Buy Price": buy_price,
                        "Total Investment": total_value
                    }])
                    
                    st.session_state.portfolio = pd.concat([
                        st.session_state.portfolio, new_row
                    ], ignore_index=True)

                    save_portfolio(st.session_state.portfolio)

                    st.success(f"Added {ticker.upper()} to portfolio")
                    st.rerun()

                else:
                    st.warning("Please enter valid stock information.")

    portfolio_df = st.session_state.portfolio

    if not portfolio_df.empty:
        portfolio_df = market_link(portfolio_df)

        st.subheader("Portfolio Summary")
        
        total_invesment = portfolio_df["Total Investment"].sum()
        total_current_value = portfolio_df["Current Value"].sum()
        total_profit_loss = portfolio_df["Profit / Loss"].sum()

        if total_invesment > 0:
            total_profit_loss_pct = (total_profit_loss / total_invesment) * 100
        else:
            total_profit_loss_pct = 0

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Investment",
            f"${total_invesment:.2f}"
        )

        col2.metric(
            "Current Value",
            f"${total_current_value:.2f}"
        )

        col3.metric(
            "Profit / Loss",
            value=f"${total_profit_loss:,.2f}",
            delta=f"{total_profit_loss_pct:.2f}%"
        )


        fig = px.pie(
            portfolio_df,
            names='Ticker',
            values="Total Investment",
            title="Portfolio Allocation",
            hole=0.3
        )

        fig.update_layout(
            height=600,
            width=800
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Portfolio Information")

        st.dataframe(portfolio_df, use_container_width=True)

    else:
        st.info("No portfolio data yet.")        

    st.subheader("Manage Portfolio")

with st.expander("Remove or Reduce Stock Position"):
    portfolio_manage_df = check_columns(
        st.session_state.portfolio
    )

    if not portfolio_manage_df.empty:
        selected_index = st.selectbox(
            "Select stock row",
            options=portfolio_manage_df.index.tolist(),
            format_func=lambda idx: (
                f"Row {idx} | "
                f"{portfolio_manage_df.loc[idx, 'Ticker']} | "
                f"{portfolio_manage_df.loc[idx, 'Shares']} shares | "
                f"Buy Price: ${portfolio_manage_df.loc[idx, 'Buy Price']:,.2f}"
            )
        )

        selected_row = portfolio_manage_df.loc[selected_index]
        current_shares = float(selected_row["Shares"])

        action = st.radio(
            "Select action",
            [
                "Reduce shares",
                "Remove entire row"
            ],
            horizontal=True
        )

        if action == "Reduce shares":
            shares_to_remove = st.number_input(
                "Number of shares to remove",
                min_value=0.0,
                max_value=current_shares,
                value=1.0 if current_shares >= 1 else current_shares,
                step=1.0
            )

            st.caption(
                f"Current shares: {current_shares} | "
                f"Remaining after remove: {current_shares - shares_to_remove}"
            )

            if st.button("Remove Selected Shares"):
                st.session_state.portfolio = allocate_shares(
                    portfolio_df=st.session_state.portfolio,
                    selected_index=selected_index,
                    shares_to_remove=shares_to_remove,
                    remove_all=False
                )

                save_portfolio(st.session_state.portfolio)

                st.success("Selected shares removed successfully.")
                st.rerun()

        else:
            st.warning(
                "This will remove the selected row from your portfolio."
            )

            if st.button("Remove Entire Row"):
                st.session_state.portfolio = allocate_shares(
                    portfolio_df=st.session_state.portfolio,
                    selected_index=selected_index,
                    remove_all=True
                )

                save_portfolio(st.session_state.portfolio)

                st.success("Selected row removed successfully.")
                st.rerun()

    else:
        st.info("No portfolio data to manage.")


with st.sidebar:
    st.title("Personal Stock Dashboard")

    st.caption("Personal stock tracking app")

    st.caption("Developed by Wuttipan Satienpaisan.")