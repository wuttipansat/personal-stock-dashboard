import streamlit as st
import pandas as pd
import plotly.express as px
from src.services.market_data import get_latest_quote, get_stock_history
from src.utils.portfolio import load_portfolio, save_portfolio, market_link, check_columns, allocate_shares

st.set_page_config(
    page_title="Personal Stock Dashboard",
    layout="wide"
)

if "page" not in st.session_state:
    st.session_state.page = "Watchlist"

page = st.session_state.page

st.markdown(
    f"""
    <style>
        section[data-testid="stSidebar"] div[data-testid="stButton"] button {{
            background-color: transparent !important;
            color: #6b7280 !important;
            border: none !important;
            box-shadow: none !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stButton"] button:hover {{
            background-color: transparent !important;
            color: #14B8A6 !important;
            border: none !important;
        }}

        div.st-key-menu_watchlist button {{
            color: {"#14B8A6" if page == "Watchlist" else "#6b7280"} !important;
            font-weight: {"700" if page == "Watchlist" else "500"} !important;
        }}

        div.st-key-menu_portfolio button {{
            color: {"#14B8A6" if page == "Portfolio" else "#6b7280"} !important;
            font-weight: {"700" if page == "Portfolio" else "500"} !important;
        }}

        
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <style>
        div[data-testid="stMetric"] {
            min-height: 105px;
        }
        .block-container {
            padding-top: 1.35rem !important;
        }
    </style>
    """,
    
    unsafe_allow_html=True
)

st.markdown(
    """
    <style>
        section[data-testid="stSidebar"] {
            width: 150px !important;
            min-width: 150px !important;
        }

        section[data-testid="stSidebar"] > div {
            width: 150px !important;
            min-width: 150px !important;
        }

        section[data-testid="stSidebar"] .block-container {
            padding-left: 0.7rem !important;
            padding-right: 0.5rem !important;
        }

        section[data-testid="stSidebar"] h1 {
            font-size: 1.1rem !important;
            line-height: 1.2 !important;
        }

        section[data-testid="stSidebar"] h3 {
            font-size: 0.9rem !important;
        }

        section[data-testid="stSidebar"] div[data-testid="stButton"] button {
            font-size: 0.8rem !important;
            padding-left: 0rem !important;
            padding-right: 0rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    st.title("Personal Stock Dashboard")

    st.markdown("### Menu")

    if st.button("⌘  Watchlist", key="menu_watchlist", width="stretch"):
        st.session_state.page = "Watchlist"
        st.rerun()

    if st.button("▣  Portfolio", key="menu_portfolio", width="stretch"):
        st.session_state.page = "Portfolio"
        st.rerun()


if page == "Watchlist":
    st.header("Stock Watchlist")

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

elif page == "Portfolio":

    st.header("Portfolio Summary")

    if "portfolio" not in st.session_state:
        st.session_state.portfolio = load_portfolio()

    portfolio_df = st.session_state.portfolio


    if not portfolio_df.empty:
        portfolio_df = market_link(portfolio_df)

        total_invesment = portfolio_df["Total Investment"].sum()
        total_current_value = portfolio_df["Current Value"].sum()
        total_profit_loss = portfolio_df["Profit / Loss"].sum()

        if total_invesment > 0:
            total_profit_loss_pct = (total_profit_loss / total_invesment) * 100
        else:
            total_profit_loss_pct = 0

        col1, col2, col3 = st.columns(3)

        with col1:
            with st.container(border=True):
                st.metric(
                    "Total Investment",
                    f"${total_invesment:,.2f}",
                    delta=" ",
                    delta_color="off"
                )

        with col2:
            with st.container(border=True):
                st.metric(
                    "Current Value",
                    f"${total_current_value:,.2f}",
                    delta=" ",
                    delta_color="off"
                )

        with col3:
            with st.container(border=True):
                st.metric(
                    "Profit / Loss",
                    value=f"${total_profit_loss:,.2f}",
                    delta=f"{total_profit_loss_pct:.2f}%"
                )

    else:
        st.info("No portfolio data yet.")

    LOWER_CARD_HEIGHT = 760
    PIE_HEIGHT = 610
    TABLE_HEIGHT = 230
    col1, col2 = st.columns(2)

    with col1:
        if not portfolio_df.empty:
            with st.container(border=True, height=LOWER_CARD_HEIGHT):
                st.subheader("Portfolio Allocation")

                fig = px.pie(
                    portfolio_df,
                    names="Ticker",
                    values="Total Investment",
                    title="",
                    hole=0.3,
                    color_discrete_sequence=[
                        "#0f4d5c",
                        "#1a7d8e",
                        "#26a9ba",
                        "#4dcfe0",
                        "#9ef0ff"
                    ]
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent+label",
                    textfont_size=16,
                    marker=dict(
                        line=dict(
                            color="white",
                            width=2
                        )
                    )
                )

                fig.update_layout(
                    height=PIE_HEIGHT,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(
                        size=16,
                        color="#111827"
                    ),
                    legend=dict(
                        font=dict(
                            size=14,
                            color="#374151"
                        ),
                        orientation="v",
                        yanchor="middle",
                        y=0.5,
                        xanchor="left",
                        x=1.02
                    ),
                    margin=dict(
                        l=20,
                        r=20,
                        t=0,
                        b=20
                    )
                )

                st.plotly_chart(fig, use_container_width=True)

    with col2:
        with st.container(border=True, height=LOWER_CARD_HEIGHT):

            if not portfolio_df.empty:
                st.subheader("Portfolio Information")

                st.dataframe(
                    portfolio_df,
                    use_container_width=True,
                    height=TABLE_HEIGHT
                )

                st.divider()

            st.subheader("Manage Portfolio")

            portfolio_manage_df = check_columns(st.session_state.portfolio)

            if portfolio_manage_df.empty:
                action_options = ["Add stock"]
            else:
                action_options = [
                    "Add stock",
                    "Reduce shares",
                    "Remove entire row"
                ]

            action = st.segmented_control(
                "Choose action",
                options=action_options,
                default="Add stock",
                label_visibility="collapsed"
            )


            if action == "Add stock":
                st.markdown("#### Add New Stock")

                with st.form("add_stock_form", clear_on_submit=True):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        ticker = st.text_input(
                            "Stock Ticker",
                            placeholder="Example: AAPL"
                        )

                    with col2:
                        shares = st.number_input(
                            "Number of Shares",
                            min_value=0.0,
                            step=1.0
                        )

                    with col3:
                        buy_price = st.number_input(
                            "Buy Price per Share",
                            min_value=0.0,
                            step=1.0
                        )

                    total_value = shares * buy_price

                    st.caption(f"Total Investment: ${total_value:,.2f}")

                    submitted = st.form_submit_button(
                        "Add to Portfolio",
                        width="stretch"
                    )

                    if submitted:
                        if ticker and shares > 0 and buy_price > 0:
                            new_row = pd.DataFrame([{
                                "Ticker": ticker.upper(),
                                "Shares": shares,
                                "Buy Price": buy_price,
                                "Total Investment": total_value
                            }])

                            st.session_state.portfolio = pd.concat(
                                [st.session_state.portfolio, new_row],
                                ignore_index=True
                            )

                            save_portfolio(st.session_state.portfolio)

                            st.success(f"Added {ticker.upper()} to portfolio")
                            st.rerun()

                        else:
                            st.warning("Please enter valid stock information.")

            elif action == "Reduce shares":
                st.markdown("#### Reduce Shares")

                selected_index = st.selectbox(
                    "Select stock position",
                    options=portfolio_manage_df.index.tolist(),
                    format_func=lambda idx: (
                        f"{portfolio_manage_df.loc[idx, 'Ticker']} | "
                        f"{portfolio_manage_df.loc[idx, 'Shares']} shares | "
                        f"Buy Price: ${portfolio_manage_df.loc[idx, 'Buy Price']:,.2f}"
                    ),
                    key="reduce_selected_index"
                )

                selected_row = portfolio_manage_df.loc[selected_index]
                current_shares = float(selected_row["Shares"])

                col1, col2, col3 = st.columns(3)

                col1.metric("Ticker", selected_row["Ticker"])
                col2.metric("Current Shares", f"{current_shares:g}")
                col3.metric("Buy Price", f"${selected_row['Buy Price']:,.2f}")

                with st.form("reduce_stock_form"):
                    shares_to_remove = st.number_input(
                        "Shares to remove",
                        min_value=0.0,
                        max_value=current_shares,
                        value=1.0 if current_shares >= 1 else current_shares,
                        step=1.0
                    )

                    remaining_shares = current_shares - shares_to_remove

                    st.caption(
                        f"Remaining shares after removal: {remaining_shares:g}"
                    )

                    submitted = st.form_submit_button(
                        "Reduce Selected Shares",
                        width="stretch"
                    )

                    if submitted:
                        if shares_to_remove <= 0:
                            st.warning("Please enter shares greater than 0.")

                        else:
                            st.session_state.portfolio = allocate_shares(
                                portfolio_df=st.session_state.portfolio,
                                selected_index=selected_index,
                                shares_to_remove=shares_to_remove,
                                remove_all=False
                            )

                            save_portfolio(st.session_state.portfolio)

                            st.success("Selected shares reduced successfully.")
                            st.rerun()


            elif action == "Remove entire row":
                st.markdown("#### Remove Entire Stock Position")

                selected_index = st.selectbox(
                    "Select stock position",
                    options=portfolio_manage_df.index.tolist(),
                    format_func=lambda idx: (
                        f"{portfolio_manage_df.loc[idx, 'Ticker']} | "
                        f"{portfolio_manage_df.loc[idx, 'Shares']} shares | "
                        f"Buy Price: ${portfolio_manage_df.loc[idx, 'Buy Price']:,.2f}"
                    ),
                    key="remove_selected_index"
                )

                selected_row = portfolio_manage_df.loc[selected_index]

                col1, col2, col3 = st.columns(3)

                col1.metric("Ticker", selected_row["Ticker"])
                col2.metric("Shares", f"{float(selected_row['Shares']):g}")
                col3.metric("Investment", f"${selected_row['Total Investment']:,.2f}")

                st.warning("This action will remove the selected row from your portfolio.")

                with st.form("remove_stock_form"):
                    confirm_remove = st.checkbox(
                        "I confirm that I want to remove this stock position."
                    )

                    submitted = st.form_submit_button(
                        "Remove Entire Row",
                        width="stretch"
                    )

                    if submitted:
                        if not confirm_remove:
                            st.warning("Please confirm before removing.")

                        else:
                            st.session_state.portfolio = allocate_shares(
                                portfolio_df=st.session_state.portfolio,
                                selected_index=selected_index,
                                remove_all=True
                            )

                            save_portfolio(st.session_state.portfolio)

                            st.success("Selected row removed successfully.")
                            st.rerun()

        