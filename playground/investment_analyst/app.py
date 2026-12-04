# Flask backend for Sequential Task Agent – Investment Analyst
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import json

app = Flask(__name__)
CORS(app)

# Configure Gemini API
GEMINI_API_KEY = "AQ.Ab8RN6I-zCRaJo5BwYRUb5wTnt4Hifl0RQHFMZizPX-DFXQIbQ"
GEMINI_MODEL = "gemini-2.0-flash-lite"

genai.configure(api_key=GEMINI_API_KEY)

# Investment analysis task pipeline
INVESTMENT_TASKS = [
    {
        "id": "market_overview",
        "name": "Market Overview",
        "description": "Analyze the current market conditions and macro-economic environment",
        "icon": "📊",
        "prompt_template": """You are a senior investment analyst. Provide a comprehensive market overview for: {ticker}
        
        Cover:
        1. Current market conditions (bullish/bearish/neutral)
        2. Macro-economic factors (interest rates, inflation, GDP trends)
        3. Sector performance relevant to this asset
        4. Key market indices and their movements
        5. Market sentiment indicators
        
        Be concise, data-driven, and professional. Format with clear sections."""
    },
    {
        "id": "fundamental_analysis",
        "name": "Fundamental Analysis",
        "description": "Deep dive into company financials and intrinsic value",
        "icon": "💰",
        "prompt_template": """You are a CFA-level fundamental analyst. Perform fundamental analysis for: {ticker}
        
        Analyze:
        1. Revenue growth trends and projections
        2. Profitability metrics (P/E, EPS, ROE, ROA, margins)
        3. Balance sheet strength (debt/equity, current ratio, cash flow)
        4. Valuation multiples vs industry peers
        5. Dividend history and yield (if applicable)
        6. Intrinsic value estimate using DCF framework
        
        Context from previous analysis: {prev_context}
        
        Provide specific numbers and clear buy/hold/sell recommendation."""
    },
    {
        "id": "technical_analysis",
        "name": "Technical Analysis",
        "description": "Chart patterns, momentum indicators, and price action",
        "icon": "📈",
        "prompt_template": """You are a technical analysis expert. Conduct technical analysis for: {ticker}
        
        Cover:
        1. Price trend (short/medium/long-term)
        2. Key support and resistance levels
        3. Moving averages (50-day, 200-day) and crossovers
        4. RSI, MACD, Bollinger Bands signals
        5. Volume analysis and patterns
        6. Chart patterns (head & shoulders, cup & handle, etc.)
        7. Projected price targets (1-month, 3-month, 6-month)
        
        Context from previous analyses: {prev_context}
        
        Include entry/exit points and stop-loss recommendations."""
    },
    {
        "id": "risk_assessment",
        "name": "Risk Assessment",
        "description": "Identify and quantify investment risks",
        "icon": "⚠️",
        "prompt_template": """You are a risk management specialist. Assess investment risks for: {ticker}
        
        Evaluate:
        1. Market risk (beta, volatility, correlation)
        2. Business/operational risks
        3. Regulatory and compliance risks
        4. Geopolitical and macroeconomic risks
        5. Liquidity risk
        6. Concentration risk
        7. Black swan scenarios
        8. Risk score (1-10 scale with justification)
        
        Context from previous analyses: {prev_context}
        
        Provide risk mitigation strategies for each identified risk."""
    },
    {
        "id": "competitor_analysis",
        "name": "Competitor Analysis",
        "description": "Competitive landscape and market positioning",
        "icon": "🏆",
        "prompt_template": """You are a competitive intelligence analyst. Analyze the competitive landscape for: {ticker}
        
        Cover:
        1. Top 5 direct competitors with key metrics
        2. Market share and positioning
        3. Competitive advantages (moat analysis)
        4. Porter's Five Forces assessment
        5. SWOT analysis
        6. Industry disruption threats
        7. Competitive ranking and market leadership assessment
        
        Context from previous analyses: {prev_context}
        
        Conclude with competitive advantage sustainability rating."""
    },
    {
        "id": "investment_recommendation",
        "name": "Final Investment Recommendation",
        "description": "Synthesize all analyses into actionable investment decision",
        "icon": "🎯",
        "prompt_template": """You are a Chief Investment Officer. Based on comprehensive research, provide final investment recommendation for: {ticker}
        
        Synthesize all previous analyses:
        {prev_context}
        
        Deliver:
        1. FINAL RECOMMENDATION: Strong Buy / Buy / Hold / Sell / Strong Sell
        2. Price Target (12-month)
        3. Confidence Level (%)
        4. Investment Thesis (3-5 key points)
        5. Portfolio Allocation Suggestion (% of portfolio)
        6. Time Horizon
        7. Key Catalysts (upside)
        8. Key Risks (downside)
        9. Exit Strategy
        10. Executive Summary (2-3 sentences for non-technical stakeholders)
        
        Format as a professional investment research report."""
    }
]


def get_model():
    """Initialize and return the Gemini model."""
    try:
        model = genai.GenerativeModel(GEMINI_MODEL)
        return model
    except Exception:
        # Fallback to available model
        model = genai.GenerativeModel("gemini-1.5-flash")
        return model


def run_task(task, ticker, prev_context=""):
    """Execute a single analysis task using Gemini."""
    prompt = task["prompt_template"].format(
        ticker=ticker,
        prev_context=prev_context if prev_context else "No previous context available."
    )
    model = get_model()
    response = model.generate_content(prompt)
    return response.text


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "model": GEMINI_MODEL})


@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Return the list of analysis tasks."""
    tasks_info = [
        {
            "id": t["id"],
            "name": t["name"],
            "description": t["description"],
            "icon": t["icon"]
        }
        for t in INVESTMENT_TASKS
    ]
    return jsonify({"tasks": tasks_info})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Run all sequential analysis tasks for a given ticker."""
    data = request.get_json()
    ticker = data.get("ticker", "").upper().strip()
    
    if not ticker:
        return jsonify({"error": "Ticker symbol is required"}), 400

    results = []
    full_context = ""

    for task in INVESTMENT_TASKS:
        try:
            result_text = run_task(task, ticker, full_context)
            result = {
                "id": task["id"],
                "name": task["name"],
                "icon": task["icon"],
                "status": "completed",
                "result": result_text
            }
            # Append summary to context for next task
            full_context += f"\n\n=== {task['name']} ===\n{result_text[:800]}..."
        except Exception as e:
            result = {
                "id": task["id"],
                "name": task["name"],
                "icon": task["icon"],
                "status": "error",
                "result": f"Error during {task['name']}: {str(e)}"
            }

        results.append(result)

    return jsonify({
        "ticker": ticker,
        "tasks": results,
        "total_tasks": len(results),
        "completed": sum(1 for r in results if r["status"] == "completed")
    })


@app.route("/api/analyze/task", methods=["POST"])
def analyze_single_task():
    """Run a single analysis task."""
    data = request.get_json()
    ticker = data.get("ticker", "").upper().strip()
    task_id = data.get("task_id", "")
    prev_context = data.get("prev_context", "")

    if not ticker:
        return jsonify({"error": "Ticker symbol is required"}), 400

    task = next((t for t in INVESTMENT_TASKS if t["id"] == task_id), None)
    if not task:
        return jsonify({"error": f"Task '{task_id}' not found"}), 404

    try:
        result_text = run_task(task, ticker, prev_context)
        return jsonify({
            "id": task["id"],
            "name": task["name"],
            "icon": task["icon"],
            "status": "completed",
            "result": result_text
        })
    except Exception as e:
        return jsonify({
            "id": task["id"],
            "name": task["name"],
            "icon": task["icon"],
            "status": "error",
            "result": str(e)
        }), 500


@app.route("/api/quick_insight", methods=["POST"])
def quick_insight():
    """Get a quick one-shot insight for a custom question."""
    data = request.get_json()
    ticker = data.get("ticker", "").upper().strip()
    question = data.get("question", "")

    if not ticker or not question:
        return jsonify({"error": "Ticker and question are required"}), 400

    prompt = f"""You are a professional investment analyst. Answer the following question about {ticker}:

{question}

Provide a clear, concise, and professional response with specific data points where possible."""

    try:
        model = get_model()
        response = model.generate_content(prompt)
        return jsonify({
            "ticker": ticker,
            "question": question,
            "answer": response.text
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
