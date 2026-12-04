"""
Sequential Task Agent – Investment Analyst
Streamlit Frontend UI
"""
import streamlit as st
import requests
import time
import json
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sequential Task Agent – Investment Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Main background */
.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2a 50%, #0a1628 100%);
    color: #e0e6f0;
}

/* Header */
.main-header {
    background: linear-gradient(90deg, #1a2744 0%, #0d2137 100%);
    border: 1px solid #2a4a7f;
    border-radius: 12px;
    padding: 24px 32px;
    margin-bottom: 24px;
    text-align: center;
    box-shadow: 0 4px 24px rgba(59, 130, 212, 0.15);
}

.main-header h1 {
    color: #60a5fa;
    font-size: 2.2rem;
    font-weight: 700;
    margin: 0 0 8px 0;
    letter-spacing: -0.5px;
}

.main-header p {
    color: #94a3b8;
    font-size: 1rem;
    margin: 0;
}

/* Task cards */
.task-card {
    background: #111827;
    border: 1px solid #1e3a5f;
    border-radius: 10px;
    padding: 16px 20px;
    margin: 8px 0;
    transition: all 0.3s ease;
}

.task-card-pending {
    border-left: 4px solid #374151;
    opacity: 0.7;
}

.task-card-running {
    border-left: 4px solid #f59e0b;
    animation: pulse 1.5s infinite;
    background: #1a1a0d;
}

.task-card-completed {
    border-left: 4px solid #10b981;
    background: #0d1a14;
}

.task-card-error {
    border-left: 4px solid #ef4444;
    background: #1a0d0d;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
}

/* Result box */
.result-box {
    background: #0f1623;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 20px;
    margin-top: 12px;
    font-size: 0.92rem;
    line-height: 1.7;
    color: #cbd5e1;
    white-space: pre-wrap;
    max-height: 400px;
    overflow-y: auto;
}

/* Metric cards */
.metric-card {
    background: #111827;
    border: 1px solid #1e3a5f;
    border-radius: 10px;
    padding: 16px;
    text-align: center;
}

/* Sidebar */
.css-1d391kg {
    background: #0a0e1a !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #2563eb);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 24px;
    transition: all 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #2563eb, #3b82f6);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(59, 130, 212, 0.4);
}

/* Progress */
.stProgress > div > div {
    background: linear-gradient(90deg, #2563eb, #10b981);
}

/* Input fields */
.stTextInput > div > div > input {
    background: #111827;
    border: 1px solid #2a4a7f;
    color: #e0e6f0;
    border-radius: 8px;
}

/* Expander */
.streamlit-expanderHeader {
    background: #111827;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    color: #60a5fa !important;
}

/* Badge */
.badge-buy { color: #10b981; font-weight: 700; }
.badge-sell { color: #ef4444; font-weight: 700; }
.badge-hold { color: #f59e0b; font-weight: 700; }

.status-dot-pending { color: #6b7280; }
.status-dot-running { color: #f59e0b; }
.status-dot-completed { color: #10b981; }
.status-dot-error { color: #ef4444; }

hr { border-color: #1e3a5f; }
</style>
""", unsafe_allow_html=True)

# ─── Constants ────────────────────────────────────────────────────────────────
FLASK_URL = "http://localhost:5000"

TASK_INFO = [
    {"id": "market_overview",          "name": "Market Overview",             "icon": "📊", "desc": "Macro & market conditions"},
    {"id": "fundamental_analysis",     "name": "Fundamental Analysis",        "icon": "💰", "desc": "Financials & intrinsic value"},
    {"id": "technical_analysis",       "name": "Technical Analysis",          "icon": "📈", "desc": "Charts, patterns & targets"},
    {"id": "risk_assessment",          "name": "Risk Assessment",             "icon": "⚠️",  "desc": "Risk identification & scoring"},
    {"id": "competitor_analysis",      "name": "Competitor Analysis",         "icon": "🏆", "desc": "Competitive landscape & SWOT"},
    {"id": "investment_recommendation","name": "Final Recommendation",        "icon": "🎯", "desc": "Actionable investment decision"},
]

POPULAR_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "BRK.B", "JPM", "V",
                   "NFLX", "AMD", "INTC", "PYPL", "DIS", "BAC", "WMT", "JNJ", "PG", "KO"]

# ─── Session State Init ────────────────────────────────────────────────────────
for key, default in {
    "analysis_results": {},
    "task_statuses": {t["id"]: "pending" for t in TASK_INFO},
    "is_analyzing": False,
    "current_ticker": "",
    "analysis_complete": False,
    "cumulative_context": "",
    "chat_history": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ─── Helper Functions ──────────────────────────────────────────────────────────
def check_backend():
    try:
        r = requests.get(f"{FLASK_URL}/api/health", timeout=3)
        return r.status_code == 200, r.json() if r.status_code == 200 else {}
    except Exception:
        return False, {}


def run_single_task(ticker, task_id, prev_context=""):
    try:
        r = requests.post(
            f"{FLASK_URL}/api/analyze/task",
            json={"ticker": ticker, "task_id": task_id, "prev_context": prev_context},
            timeout=120
        )
        if r.status_code == 200:
            return r.json()
        return {"status": "error", "result": f"HTTP {r.status_code}: {r.text}"}
    except Exception as e:
        return {"status": "error", "result": str(e)}


def ask_quick_insight(ticker, question):
    try:
        r = requests.post(
            f"{FLASK_URL}/api/quick_insight",
            json={"ticker": ticker, "question": question},
            timeout=60
        )
        if r.status_code == 200:
            return r.json().get("answer", "No response")
        return f"Error: {r.text}"
    except Exception as e:
        return f"Error: {str(e)}"


def reset_analysis():
    st.session_state.analysis_results = {}
    st.session_state.task_statuses = {t["id"]: "pending" for t in TASK_INFO}
    st.session_state.is_analyzing = False
    st.session_state.analysis_complete = False
    st.session_state.cumulative_context = ""


def status_icon(status):
    return {"pending": "⏳", "running": "🔄", "completed": "✅", "error": "❌"}.get(status, "⏳")


def make_donut_chart(completed, total):
    fig = go.Figure(go.Pie(
        values=[completed, total - completed],
        labels=["Completed", "Remaining"],
        hole=0.65,
        marker=dict(colors=["#10b981", "#1e3a5f"]),
        textinfo="none",
        hoverinfo="label+value"
    ))
    fig.update_layout(
        showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10),
        height=160,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        annotations=[dict(
            text=f"<b>{completed}/{total}</b>",
            x=0.5, y=0.5, font_size=18,
            showarrow=False,
            font_color="#60a5fa"
        )]
    )
    return fig


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏦 Investment Analyst")
    st.markdown("---")

    # Backend status
    backend_ok, backend_info = check_backend()
    if backend_ok:
        st.success(f"✅ Backend Connected\nModel: {backend_info.get('model', 'gemini')}")
    else:
        st.error("❌ Backend Offline\nStart `app.py` first")

    st.markdown("---")
    st.markdown("### 📋 Analysis Pipeline")
    for i, task in enumerate(TASK_INFO):
        status = st.session_state.task_statuses.get(task["id"], "pending")
        icon = status_icon(status)
        st.markdown(f"{icon} **{i+1}.** {task['icon']} {task['name']}")

    st.markdown("---")
    st.markdown("### 🔖 Popular Tickers")
    cols = st.columns(4)
    for idx, ticker in enumerate(POPULAR_TICKERS[:16]):
        with cols[idx % 4]:
            if st.button(ticker, key=f"quick_{ticker}", use_container_width=True):
                st.session_state.current_ticker = ticker
                reset_analysis()

    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    st.caption(f"Model: gemini-2.0-flash-lite")
    st.caption(f"Tasks: {len(TASK_INFO)} sequential steps")
    st.caption(f"© {datetime.now().year} Investment Analyst AI")


# ─── Main Content ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>📊 Sequential Task Agent</h1>
    <p>Investment Analyst AI · Powered by Gemini · 6-Stage Deep Research Pipeline</p>
</div>
""", unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3 = st.tabs(["🔍 Analysis Engine", "💬 AI Chat Assistant", "📚 About"])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 – ANALYSIS ENGINE
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    # Ticker input
    col_input, col_btn, col_reset = st.columns([3, 1, 1])
    with col_input:
        ticker_input = st.text_input(
            "Enter Stock / Crypto / ETF Ticker",
            value=st.session_state.current_ticker,
            placeholder="e.g. AAPL, MSFT, BTC-USD, SPY",
            help="Enter any publicly traded ticker symbol"
        )
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_btn = st.button("🚀 Analyze", use_container_width=True, disabled=not backend_ok)
    with col_reset:
        st.markdown("<br>", unsafe_allow_html=True)
        reset_btn = st.button("🔄 Reset", use_container_width=True)

    if reset_btn:
        reset_analysis()
        st.session_state.current_ticker = ""
        st.rerun()

    # Progress summary row
    if st.session_state.analysis_results or st.session_state.is_analyzing:
        completed_count = sum(1 for s in st.session_state.task_statuses.values() if s == "completed")
        total_count = len(TASK_INFO)

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Ticker", st.session_state.current_ticker or "—")
        with m2:
            st.metric("Tasks Completed", f"{completed_count} / {total_count}")
        with m3:
            pct = int(completed_count / total_count * 100) if total_count else 0
            st.metric("Progress", f"{pct}%")
        with m4:
            status_label = "✅ Done" if st.session_state.analysis_complete else ("🔄 Running..." if st.session_state.is_analyzing else "⏸ Paused")
            st.metric("Status", status_label)

        st.progress(completed_count / total_count if total_count else 0)
        st.markdown("---")

    # ── Run Analysis ──────────────────────────────────────────────────────────
    if analyze_btn and ticker_input.strip():
        ticker = ticker_input.strip().upper()
        if ticker != st.session_state.current_ticker:
            reset_analysis()
        st.session_state.current_ticker = ticker
        st.session_state.is_analyzing = True

        # Task execution loop — stream results live
        context_so_far = ""
        task_placeholder = st.empty()

        for i, task in enumerate(TASK_INFO):
            st.session_state.task_statuses[task["id"]] = "running"

            with task_placeholder.container():
                st.info(f"{task['icon']} Running **{task['name']}** ({i+1}/{len(TASK_INFO)})…")
                prog = st.progress((i) / len(TASK_INFO))

            result = run_single_task(ticker, task["id"], context_so_far)

            if result.get("status") == "completed":
                st.session_state.task_statuses[task["id"]] = "completed"
                st.session_state.analysis_results[task["id"]] = result
                context_so_far += f"\n\n=== {task['name']} ===\n{result.get('result', '')[:600]}..."
            else:
                st.session_state.task_statuses[task["id"]] = "error"
                st.session_state.analysis_results[task["id"]] = result

        task_placeholder.empty()
        st.session_state.cumulative_context = context_so_far
        st.session_state.is_analyzing = False
        st.session_state.analysis_complete = True
        st.rerun()

    # ── Show Results ──────────────────────────────────────────────────────────
    if st.session_state.analysis_results:
        st.markdown(f"### 📋 Analysis Results — `{st.session_state.current_ticker}`")

        for task in TASK_INFO:
            task_id = task["id"]
            status = st.session_state.task_statuses.get(task_id, "pending")
            result_data = st.session_state.analysis_results.get(task_id)

            icon = status_icon(status)

            with st.expander(
                f"{icon} {task['icon']} {task['name']} — {task['desc']}",
                expanded=(task_id == "investment_recommendation" and status == "completed")
            ):
                if result_data:
                    if status == "completed":
                        st.markdown(result_data.get("result", ""), unsafe_allow_html=False)
                    elif status == "error":
                        st.error(f"⚠️ {result_data.get('result', 'Unknown error')}")
                else:
                    st.caption("Waiting to run…")

        # Export button
        if st.session_state.analysis_complete:
            st.markdown("---")
            export_col1, export_col2 = st.columns(2)
            with export_col1:
                full_report = f"# Investment Analysis Report\n## Ticker: {st.session_state.current_ticker}\n## Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                for task in TASK_INFO:
                    r = st.session_state.analysis_results.get(task["id"], {})
                    full_report += f"---\n## {task['icon']} {task['name']}\n\n{r.get('result', 'N/A')}\n\n"
                st.download_button(
                    "⬇️ Download Full Report (.txt)",
                    data=full_report,
                    file_name=f"{st.session_state.current_ticker}_analysis_{datetime.now().strftime('%Y%m%d')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with export_col2:
                st.download_button(
                    "⬇️ Download JSON Data",
                    data=json.dumps(st.session_state.analysis_results, indent=2),
                    file_name=f"{st.session_state.current_ticker}_data_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True
                )

    elif not analyze_btn:
        # Empty state
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color: #4b5563;">
            <div style="font-size: 4rem; margin-bottom: 16px;">📊</div>
            <h3 style="color: #60a5fa; margin-bottom: 12px;">Ready to Analyze</h3>
            <p style="color: #6b7280; max-width: 480px; margin: 0 auto;">
                Enter any stock ticker (e.g. <strong>AAPL</strong>, <strong>TSLA</strong>, <strong>NVDA</strong>) 
                and click <strong>Analyze</strong> to run the full 6-stage AI investment research pipeline.
            </p>
            <br>
            <p style="color: #374151; font-size: 0.85rem;">
                📊 Market Overview → 💰 Fundamentals → 📈 Technicals → ⚠️ Risks → 🏆 Competitors → 🎯 Recommendation
            </p>
        </div>
        """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 – AI CHAT ASSISTANT
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 💬 AI Investment Chat Assistant")
    st.caption("Ask any investment question about a specific ticker or general market topics.")

    chat_col, context_col = st.columns([2, 1])

    with context_col:
        chat_ticker = st.text_input(
            "Ticker Context",
            value=st.session_state.current_ticker,
            placeholder="e.g. AAPL",
            key="chat_ticker"
        )
        st.markdown("**Quick Questions:**")
        quick_questions = [
            "What is the current P/E ratio and is it overvalued?",
            "What are the top 3 risks I should know about?",
            "Should I buy now or wait for a better entry point?",
            "What's the analyst consensus price target?",
            "How does this compare to its main competitor?",
            "What are the upcoming catalysts for this stock?",
        ]
        for q in quick_questions:
            if st.button(q, key=f"qq_{q[:20]}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("Thinking…"):
                    answer = ask_quick_insight(chat_ticker or "AAPL", q)
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                st.rerun()

    with chat_col:
        # Chat display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_history:
                st.info("👋 Hi! Ask me anything about investments, stocks, or financial analysis.")
            else:
                for msg in st.session_state.chat_history[-20:]:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div style="background:#1e3a5f;padding:12px 16px;border-radius:10px 10px 2px 10px;margin:8px 0;text-align:right;color:#e0e6f0">
                            👤 {msg['content']}
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="background:#111827;padding:12px 16px;border-radius:10px 10px 10px 2px;margin:8px 0;color:#cbd5e1;border-left:3px solid #10b981">
                            🤖 {msg['content']}
                        </div>""", unsafe_allow_html=True)

        # Input
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input("Your question:", placeholder="Ask anything about investing…", label_visibility="collapsed")
            send_col, clear_col = st.columns([3, 1])
            with send_col:
                submitted = st.form_submit_button("Send 📤", use_container_width=True)
            with clear_col:
                cleared = st.form_submit_button("Clear 🗑️", use_container_width=True)

        if submitted and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("Analyzing…"):
                answer = ask_quick_insight(chat_ticker or "general market", user_input)
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

        if cleared:
            st.session_state.chat_history = []
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 – ABOUT
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 📚 About Sequential Task Agent – Investment Analyst")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("""
        #### 🧠 How It Works
        The agent runs **6 sequential AI tasks**, each building on the previous analysis to produce a comprehensive investment report:
        
        | Step | Task | Focus |
        |------|------|-------|
        | 1 | 📊 Market Overview | Macro conditions & sentiment |
        | 2 | 💰 Fundamental Analysis | Financials & valuation |
        | 3 | 📈 Technical Analysis | Price action & targets |
        | 4 | ⚠️ Risk Assessment | Risk scoring & mitigation |
        | 5 | 🏆 Competitor Analysis | SWOT & competitive moat |
        | 6 | 🎯 Final Recommendation | Buy/Hold/Sell decision |
        
        Each task receives context from all previous tasks, creating a **coherent, compounding analysis**.
        """)

    with col_b:
        st.markdown("""
        #### ⚡ Technology Stack
        
        | Layer | Technology |
        |-------|-----------|
        | AI Model | Google Gemini |
        | Backend | Python Flask |
        | Frontend | Streamlit |
        | Charts | Plotly |
        | HTTP | Requests |
        
        #### 📋 Features
        - ✅ 6-stage sequential AI analysis pipeline
        - ✅ Real-time task progress tracking
        - ✅ Cumulative context passing between tasks
        - ✅ Interactive AI chat assistant
        - ✅ Report export (TXT & JSON)
        - ✅ 20+ popular ticker shortcuts
        - ✅ Dark professional UI theme
        
        #### ⚠️ Disclaimer
        > This tool is for **educational and informational purposes only**. 
        > It does not constitute financial advice. 
        > Always consult a licensed financial advisor before investing.
        """)
