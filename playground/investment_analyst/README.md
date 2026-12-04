# 📊 Sequential Task Agent – Investment Analyst

A professional AI-powered investment research platform that runs a **6-stage sequential analysis pipeline** using Google Gemini AI, built with **Python Flask** (backend) and **Streamlit** (frontend).

---

## 🚀 Quick Start

### Option 1 — Python launcher (recommended)
```bash
cd investment_analyst
python run.py
```

### Option 2 — Windows batch file
```
Double-click  start.bat
```

### Option 3 — Manual (two terminals)
**Terminal 1 – Flask backend:**
```bash
python app.py
```

**Terminal 2 – Streamlit frontend:**
```bash
streamlit run streamlit_app.py
```

Then open: **http://localhost:8501**

---

## 📦 Installation

```bash
pip install -r requirements.txt
```

---

## 🧠 Analysis Pipeline

The agent runs **6 sequential AI tasks**, each receiving the full context of all previous steps:

| # | Task | What It Analyzes |
|---|------|-----------------|
| 1 | 📊 **Market Overview** | Macro conditions, interest rates, sector trends, sentiment |
| 2 | 💰 **Fundamental Analysis** | P/E, EPS, DCF valuation, balance sheet, cash flow |
| 3 | 📈 **Technical Analysis** | RSI, MACD, moving averages, support/resistance, price targets |
| 4 | ⚠️ **Risk Assessment** | Market risk, business risk, geopolitical risks, risk score |
| 5 | 🏆 **Competitor Analysis** | SWOT, Porter's Five Forces, market share, moat analysis |
| 6 | 🎯 **Final Recommendation** | Buy/Hold/Sell, price target, portfolio allocation, exit strategy |

---

## ⚡ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **AI Model** | Google Gemini 2.0 Flash Lite | Investment analysis reasoning |
| **Backend** | Python Flask 3.0 | REST API + task orchestration |
| **Frontend** | Streamlit 1.35 | Interactive UI |
| **Charts** | Plotly 5.x | Data visualization |
| **HTTP** | Requests + CORS | Frontend↔Backend communication |

---

## 🗂️ Project Structure

```
investment_analyst/
├── app.py              # Flask backend REST API
├── streamlit_app.py    # Streamlit frontend UI
├── run.py              # Python launcher (starts both services)
├── start.bat           # Windows batch launcher
├── requirements.txt    # All Python dependencies
├── .env                # Environment variables (API key)
└── README.md           # This file
```

---

## 🔌 API Endpoints (Flask)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check & model info |
| GET | `/api/tasks` | List all analysis tasks |
| POST | `/api/analyze` | Run full 6-task pipeline |
| POST | `/api/analyze/task` | Run a single task |
| POST | `/api/quick_insight` | Ask a custom question |

### Example Request
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL"}'
```

---

## 🎨 UI Features

- 🔄 **Real-time progress** tracking with live task status updates
- 💬 **AI Chat Assistant** with quick-question shortcuts
- 📥 **Export** full report as `.txt` or `.json`
- 🔖 **20+ popular tickers** as one-click shortcuts
- 🌙 **Dark professional theme** optimized for financial data

---

## ⚠️ Disclaimer

> This tool is for **educational and informational purposes only**.  
> It does not constitute financial advice.  
> Always consult a licensed financial advisor before making investment decisions.

---

## 🔧 Configuration

Edit `.env` to change settings:
```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.0-flash-lite
FLASK_PORT=5000
STREAMLIT_PORT=8501
```
