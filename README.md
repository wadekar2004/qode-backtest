# 📈 Equity Backtesting Platform

A full-stack equity backtesting platform developed as part of the **Qode Full Stack Developer Assignment**.

The application enables users to create, configure, and evaluate custom equity investment strategies using historical market data and fundamental financial metrics. It provides a modern web interface for configuring strategies, executing historical backtests, and analyzing portfolio performance.

---

# 🚀 Features

## Strategy Configuration

- User-defined Start Date & End Date
- Portfolio Size Selection
- Initial Capital Input
- Multiple Rebalancing Frequencies
  - Monthly
  - Quarterly
  - Yearly

---

## Filtering System

Apply investment universe filters before ranking.

Supported filters include:

- Market Capitalization
- Profit After Tax (PAT)
- Financial Metrics
- Extendable filtering architecture

---

## Ranking Engine

Supports ranking stocks using:

- Single Metric Ranking
- High → Low Ranking
- Low → High Ranking
- Composite Ranking
- Multiple Ranking Weights

---

## Portfolio Construction

Supported allocation methods:

- Equal Weighted Portfolio
- Market Cap Weighted (Architecture Ready)
- Metric Weighted (Architecture Ready)

---

## Performance Analytics

The application calculates:

- Equity Curve
- Drawdown Analysis
- CAGR
- Sharpe Ratio
- Maximum Drawdown
- Total Return
- Annual Return
- Portfolio Volatility

---

## Portfolio Logs

Displays

- Rebalance Dates
- Selected Stocks
- Portfolio Weights
- Returns
- Performance History

---

## Export

Users can export results as

- CSV
- Excel (Extensible)

---

# 🏗 Project Architecture

```
                React.js Frontend
                        │
                        │
                        ▼
                FastAPI REST API
                        │
                        │
                        ▼
             Python Backtesting Engine
                        │
                        │
                        ▼
         SQLite (Development Database)
                        │
                        ▼
     PostgreSQL Supported (Production)
```

---

# 🛠 Tech Stack

## Frontend

- React.js
- Tailwind CSS
- Vite
- JavaScript

## Backend

- Python
- FastAPI
- SQLAlchemy
- Pandas
- NumPy
- Pydantic

## Database

- SQLite (Development)
- PostgreSQL (Production Supported)

## Data Source

- Yahoo Finance API

---

# 📂 Project Structure

```
Equity-Backtesting-Platform/

│

├── backend/

│   ├── app/

│   │   ├── api/

│   │   ├── backtest/

│   │   ├── database/

│   │   ├── models/

│   │   ├── services/

│   │   ├── schemas/

│   │   ├── utils/

│   │   └── main.py

│   │

│   ├── tests/

│   ├── requirements.txt

│   └── qode_backtest.db

│

├── frontend/

│   ├── src/

│   ├── public/

│   ├── package.json

│   └── vite.config.js

│

├── README.md

├── Documentation.pdf

└── .gitignore
```

---

# ⚙ Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/Equity-Backtesting-Platform.git
```

```bash
cd Equity-Backtesting-Platform
```

---

# Backend Setup

Navigate to backend

```bash
cd backend
```

Create Virtual Environment

```bash
python -m venv venv
```

Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

Run Backend

```bash
uvicorn app.main:app --reload
```

Backend URL

```
http://127.0.0.1:8000
```

Swagger Documentation

```
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

Navigate to frontend

```bash
cd frontend
```

Install Packages

```bash
npm install
```

Run Application

```bash
npm run dev
```

Frontend URL

```
http://127.0.0.1:5173
```

---

# API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/stocks | Fetch Available Stocks |
| POST | /api/backtest | Execute Backtesting |
| GET | /docs | Swagger Documentation |

---

# How the Backtesting Works

1. User selects the investment period.
2. User configures portfolio size.
3. User selects rebalance frequency.
4. User applies financial filters.
5. User selects ranking methodology.
6. User chooses position sizing.
7. Frontend sends request to FastAPI.
8. Backend loads historical stock data.
9. Filters are applied.
10. Stocks are ranked.
11. Portfolio is constructed.
12. Returns are calculated.
13. Portfolio is rebalanced periodically.
14. Performance metrics are generated.
15. Results are returned to the frontend.

---

# Local Development Notes

During local development:

- SQLite is used as the default database.
- PostgreSQL is supported through configuration changes.
- Docker Compose was not used because Docker daemon was unavailable in the local environment.
- Backend test suite completed successfully.
- Frontend build completed successfully.

---

# Screenshots

Add screenshots here.

Example

```
screenshots/home.png

screenshots/results.png

screenshots/swagger.png
```

---

# Future Enhancements

- User Authentication
- Live Market Data
- Benchmark Comparison (Nifty 50)
- AI Strategy Suggestions
- Strategy Comparison
- Portfolio Optimization
- Risk Analysis
- Cloud Deployment
- Docker Deployment
- CI/CD Pipeline

---

# Assignment Deliverables

✔ Full Stack React Application

✔ FastAPI Backend

✔ Python Backtesting Engine

✔ Database Integration

✔ Historical Strategy Testing

✔ Performance Metrics

✔ Interactive Dashboard

✔ REST APIs

✔ Documentation

✔ Video Demonstration

---

# Testing

Backend tests executed successfully.

```
10 Tests Passed
```

Frontend production build completed successfully.

---

# Author

**Aditya Wadekar**

Final Year Engineering Student

GitHub:
https://github.com/YOUR_USERNAME

LinkedIn:
https://linkedin.com/in/YOUR_LINKEDIN

Email:
YOUR_EMAIL@gmail.com

---

# Acknowledgements

Developed as part of the **Qode Full Stack Developer Assignment**.

Special thanks to the open-source community and the following technologies:

- React.js
- FastAPI
- SQLAlchemy
- Pandas
- NumPy
- Tailwind CSS
- Yahoo Finance
