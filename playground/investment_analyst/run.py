#!/usr/bin/env python3
"""
Launcher for Sequential Task Agent – Investment Analyst
Starts both Flask backend and Streamlit frontend.
Usage: python run.py
"""
import subprocess
import sys
import os
import time
import webbrowser
from threading import Thread


def install_requirements():
    """Install required packages."""
    print("📦 Installing dependencies...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--quiet"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"⚠️  Warning: Some packages may not have installed correctly:\n{result.stderr}")
    else:
        print("✅ Dependencies ready.")


def start_flask():
    """Start the Flask backend."""
    print("🚀 Starting Flask backend on http://localhost:5000 ...")
    env = os.environ.copy()
    env["FLASK_ENV"] = "development"
    subprocess.Popen(
        [sys.executable, "app.py"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )


def start_streamlit():
    """Start the Streamlit frontend."""
    print("🎨 Starting Streamlit frontend on http://localhost:8501 ...")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
        "--server.port", "8501",
        "--server.headless", "false",
        "--browser.gatherUsageStats", "false",
        "--theme.base", "dark",
        "--theme.primaryColor", "#3b82f6",
        "--theme.backgroundColor", "#0a0e1a",
        "--theme.secondaryBackgroundColor", "#111827",
        "--theme.textColor", "#e0e6f0"
    ])


def open_browser():
    """Open browser after delay."""
    time.sleep(5)
    webbrowser.open("http://localhost:8501")


if __name__ == "__main__":
    print()
    print("=" * 60)
    print("  📊 Sequential Task Agent – Investment Analyst")
    print("  🤖 Powered by Google Gemini AI")
    print("=" * 60)
    print()

    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Install dependencies
    install_requirements()

    # Start Flask backend in background thread
    flask_thread = Thread(target=start_flask, daemon=True)
    flask_thread.start()

    # Wait for Flask to initialize
    print("⏳ Waiting for backend to initialize...")
    time.sleep(3)

    # Open browser
    browser_thread = Thread(target=open_browser, daemon=True)
    browser_thread.start()

    print()
    print("=" * 60)
    print("  🌐 Frontend: http://localhost:8501")
    print("  🔧 Backend:  http://localhost:5000")
    print("  Press Ctrl+C to stop")
    print("=" * 60)
    print()

    # Start Streamlit (blocking)
    start_streamlit()
