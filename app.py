from io import BytesIO
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import yfinance as yf
from sqlalchemy import create_engine


BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "financial_demo.db"
DEFAULT_COMPANY = "HDFCBANK.NS"


st.set_page_config(
    page_title="Financial Dashboard Demo",
    layout="wide",
)

st.title("Financial Annual Report Dashboard")
st.write("Demo financial dashboard using company annual data.")


with st.sidebar:
    st.header("Company")
    company = st.text_input("Ticker symbol", value=DEFAULT_COMPANY).strip().upper()
    st.caption("Example: HDFCBANK.NS, RELIANCE.NS, AAPL, MSFT")


@st.cache_data(ttl=60 * 60)
def fetch_financials(ticker_symbol: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ticker = yf.Ticker(ticker_symbol)

    income_statement = ticker.financials.T
    balance_sheet = ticker.balance_sheet.T
    cashflow = ticker.cashflow.T

    return income_statement, balance_sheet, cashflow


def clean_table_name(ticker_symbol: str, suffix: str) -> str:
    safe_ticker = "".join(character if character.isalnum() else "_" for character in ticker_symbol)
    return f"{safe_ticker}_{suffix}".lower()


def store_financials(
    ticker_symbol: str,
    income_statement: pd.DataFrame,
    balance_sheet: pd.DataFrame,
    cashflow: pd.DataFrame,
) -> None:
    DATABASE_DIR.mkdir(exist_ok=True)
    engine = create_engine(f"sqlite:///{DATABASE_PATH}")

    income_statement.to_sql(
        clean_table_name(ticker_symbol, "income"),
        engine,
        if_exists="replace",
    )
    balance_sheet.to_sql(
        clean_table_name(ticker_symbol, "balance"),
        engine,
        if_exists="replace",
    )
    cashflow.to_sql(
        clean_table_name(ticker_symbol, "cashflow"),
        engine,
        if_exists="replace",
    )


def format_money(value: float | int) -> str:
    return f"${value:,.0f}"


def show_key_metrics(income_statement: pd.DataFrame) -> None:
    st.subheader("Key Financial Metrics")

    col1, col2, col3 = st.columns(3)

    try:
        revenue = income_statement["Total Revenue"].iloc[0]
        net_income = income_statement["Net Income"].iloc[0]
        operating_income = income_statement["Operating Income"].iloc[0]

        col1.metric("Revenue", format_money(revenue))
        col2.metric("Net Income", format_money(net_income))
        col3.metric("Operating Income", format_money(operating_income))
    except KeyError:
        st.warning("Some financial metric columns are unavailable for this company.")
    except IndexError:
        st.warning("Financial metric rows are unavailable for this company.")


def show_revenue_chart(income_statement: pd.DataFrame) -> None:
    try:
        revenue_series = pd.to_numeric(income_statement["Total Revenue"], errors="coerce")
        revenue_series = revenue_series.replace([float("inf"), float("-inf")], pd.NA)
        revenue_series = revenue_series.dropna().sort_index()
    except KeyError:
        st.warning("Revenue chart unavailable because Total Revenue is missing.")
        return

    if revenue_series.empty:
        st.warning("Revenue chart unavailable because revenue data is empty.")
        return

    st.subheader("Revenue Trend")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(revenue_series.index.astype(str), revenue_series.values, marker="o")
    ax.set_xlabel("Year")
    ax.set_ylabel("Revenue")
    ax.ticklabel_format(style="plain", axis="y")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    plt.close(fig)


def create_excel_file(
    income_statement: pd.DataFrame,
    balance_sheet: pd.DataFrame,
    cashflow: pd.DataFrame,
) -> bytes:
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        income_statement.to_excel(writer, sheet_name="Income Statement")
        balance_sheet.to_excel(writer, sheet_name="Balance Sheet")
        cashflow.to_excel(writer, sheet_name="Cash Flow")

    return output.getvalue()


if not company:
    st.warning("Enter a ticker symbol to load financial data.")
    st.stop()

st.info(f"Demo company loaded: {company}")

try:
    income_stmt, balance_sheet, cashflow = fetch_financials(company)

    if income_stmt.empty and balance_sheet.empty and cashflow.empty:
        st.warning("No financial data was returned. Try another ticker symbol.")
        st.stop()

    st.success(f"Loaded financial data for {company}")

    store_financials(company, income_stmt, balance_sheet, cashflow)

    show_key_metrics(income_stmt)
    show_revenue_chart(income_stmt)

    st.subheader("Income Statement")
    st.dataframe(income_stmt, use_container_width=True)

    st.subheader("Balance Sheet")
    st.dataframe(balance_sheet, use_container_width=True)

    st.subheader("Cash Flow")
    st.dataframe(cashflow, use_container_width=True)

    excel_data = create_excel_file(income_stmt, balance_sheet, cashflow)

    st.download_button(
        label="Download Annual Report Excel",
        data=excel_data,
        file_name=f"{company.replace('.', '_')}_annual_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

except Exception as error:
    st.error(f"Error loading data: {error}")
