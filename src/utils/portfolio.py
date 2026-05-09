import pandas as pd
from pathlib import Path
from src.services.market_data import get_latest_quote

def load_portfolio(portfolio_path: str = "data/portfolio.csv") -> pd.DataFrame:

    if Path(portfolio_path).exists():
        return pd.read_csv(portfolio_path)
    
    return pd.DataFrame(
        columns=[
            "Ticker",
            "Shares",
            "Buy Price",
            "Total Investment"
        ]
    )


def save_portfolio(portfolio_df: pd.DataFrame, portfolio_path: str = "data/portfolio.csv") -> None:

    Path(portfolio_path).parent.mkdir(parents=True, exist_ok=True)
    portfolio_df.to_csv(Path(portfolio_path), index=False)


def market_link(portfolio_df: pd.DataFrame) -> pd.DataFrame:

    if portfolio_df.empty:
        return portfolio_df
    
    portfolio_df = portfolio_df.copy()

    portfolio_df["Shares"] = pd.to_numeric(portfolio_df['Shares'], errors='coerce')
    portfolio_df['Buy Price'] = pd.to_numeric(portfolio_df['Buy Price'], errors="coerce")
    portfolio_df["Total Investment"] = portfolio_df["Shares"] * portfolio_df["Buy Price"]

    current_prices = []
    current_values = []
    profit_losses = []
    profit_losses_pcts = []

    for _, row in portfolio_df.iterrows():
        ticker = row['Ticker']
        shares = row['Shares']
        total_investment = row['Total Investment']

        try:
            quote = get_latest_quote(ticker)
            current_price = quote['price']

            current_value = shares * current_price
            profit_loss = current_value - total_investment

            if total_investment > 0:
                profit_loss_pct = (profit_loss / total_investment) * 100

            else:
                profit_loss_pct = 0

        except Exception:
            current_price = None
            current_value = None
            profit_loss = None
            profit_loss_pct = None

        current_prices.append(current_price)
        current_values.append(current_value)
        profit_losses.append(profit_loss)
        profit_losses_pcts.append(profit_loss_pct)

    portfolio_df["Current Price"] = current_prices
    portfolio_df["Current Value"] = current_values
    portfolio_df["Profit / Loss"] = profit_losses
    portfolio_df["Profit / Loss %"] = profit_losses_pcts


    return portfolio_df

def check_columns(portfolio_df: pd.DataFrame) -> pd.DataFrame:

    portfolio_df = portfolio_df.copy()

    required_columns = [
        "Ticker",
        "Shares",
        "Buy Price",
        "Total Investment"
    ]

    for col in required_columns:
        if col not in portfolio_df.columns:
            portfolio_df[col] = None

    portfolio_df["Shares"] = pd.to_numeric(portfolio_df['Shares'], errors='coerce')
    portfolio_df['Buy Price'] = pd.to_numeric(portfolio_df['Buy Price'], errors="coerce")
    portfolio_df["Total Investment"] = portfolio_df["Shares"] * portfolio_df["Buy Price"]

    return portfolio_df[required_columns]

def allocate_shares(portfolio_df: pd.DataFrame, selected_index: int, shares_to_remove: float = 0, remove_all=False) -> pd.DataFrame:
    portfolio_df = check_columns(portfolio_df)

    if selected_index not in portfolio_df.index:
        return portfolio_df
    
    if remove_all:
        portfolio_df = portfolio_df.drop(index=selected_index)

    else:
        current_shares = float(portfolio_df.loc[selected_index, "Shares"]) 
        shares_to_remove = float(shares_to_remove)

        if shares_to_remove <= 0:
            return portfolio_df
        
        if shares_to_remove >= current_shares:
            portfolio_df = portfolio_df.drop(index=selected_index)

        else:
            remaining_shares = current_shares - shares_to_remove
            buy_price = float(portfolio_df.loc[selected_index, "Buy Price"])

            portfolio_df.loc[selected_index, "Shares"] = remaining_shares
            portfolio_df.loc[selected_index, "Total Investment"] = remaining_shares * buy_price
            

    portfolio_df = portfolio_df.reset_index(drop=True)

    return portfolio_df
