# PIT-VISION — Live F1 Telemetry & Fan Engagement Desk

PIT-VISION turns race telemetry into three useful decisions: **when pace is degrading**, **how to explain the moment to different fans**, and **when an offer is relevant**.

## Run locally
& "C:\Projects\pitnew\.venv\Scripts\python.exe" "C:\Projects\pitnew\run_app.py"
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run_app.py
```

Open `http://localhost:8501`.

## Data behavior

The app tries FastF1 first. If FastF1 cannot reach a session, if no session is selected, or if a session has no usable telemetry, the app uses a deterministic synthetic race model. That makes the dashboard easy to demo in an interview without an API key or an active race weekend.

## Interview walkthrough

1. `data/telemetry.py` returns one consistent dataframe contract, whether the source is FastF1 or synthetic data.
2. `models/pit_window.py` trains a small Random Forest on lap number, compound, stint age, and speed. It forecasts next-lap degradation and checks the 1.5s/lap decision threshold.
3. `services/commentary.py` retrieves the most relevant telemetry facts with FAISS when the LangChain dependencies are available, then formats the same evidence for Analyst, Casual, or Beginner audiences.
4. `services/fan_propensity.py` uses visible, weighted signals to calculate purchase likelihood and trigger targeted merchandise when the score is above 70%.
5. `app.py` keeps the UI layer thin: controls call the modules, and Plotly renders the data.

## Stack

Python · Streamlit · FastF1 · Plotly · scikit-learn Random Forest · LangChain · FAISS
