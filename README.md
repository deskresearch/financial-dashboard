# Financial Annual Report Dashboard Demo

A beginner-friendly financial dashboard built with Python, Streamlit, pandas, SQLite, yfinance, and Excel export.

## Features

- Fetches annual company financial statements
- Displays key revenue and profit metrics
- Shows revenue trend charts
- Stores fetched financial data in local SQLite tables
- Creates downloadable Excel reports
- Uses a GitHub-ready project structure
- Can be deployed later on Streamlit Community Cloud

## Project Structure

```text
financial-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── data/
├── exports/
├── database/
└── venv/
```

## Setup

Open PowerShell:

```powershell
cd "C:\Users\CBSL IT\Projects\financial-dashboard"
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate
```

Install packages:

```powershell
pip install -r requirements.txt
```

Run the app:

```powershell
streamlit run app.py
```

## Default Demo Company

The app uses HDFC Bank by default:

```text
HDFCBANK.NS
```

You can change the ticker in the Streamlit sidebar.

## Local Data

The app stores SQLite data locally at:

```text
database/financial_demo.db
```

Generated Excel reports are created in memory for download and are not committed to GitHub.

## Recommended Git Workflow

```powershell
git init
git add .
git commit -m "Initial financial dashboard scaffold"
git branch -M main
git remote add origin https://github.com/deskresearch/financial-dashboard.git
git push -u origin main
```

Before pushing, always run:

```powershell
git status
git diff --cached
```

Confirm no credentials, `.env` files, database files, or generated exports are staged.

## Deployment

Recommended deployment path:

```text
VS Code -> GitHub -> Streamlit Community Cloud
```

Deployment checklist:

- Confirm `.env` is not committed
- Confirm `.streamlit/secrets.toml` is not committed
- Confirm `requirements.txt` is up to date
- Use Streamlit Secrets Manager for any future secrets
- Review staged files before every push

## Future Improvements

- PDF annual report parsing
- AI financial summarization
- Ratio analysis
- Stock price charts
- Multi-company comparison
- FastAPI backend
- Portfolio analytics
