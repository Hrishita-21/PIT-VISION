# PIT-VISION delivery tasks

- [ ] Build a polished, responsive Streamlit dashboard using an elegant shades-of-red visual system, with live status, race context, headline KPIs, and interviewer-friendly navigation.
- [ ] Use FastF1 session and telemetry ingestion when available, with graceful error handling and automatic synthetic sample telemetry fallback so the app remains fully demonstrable without credentials or an active race.
- [ ] Add interactive Plotly telemetry views for lap pace, speed, tire compound and stint context, degradation trends, and notable race events.
- [ ] Include a compact Random Forest regression pipeline that forecasts tire and pace degradation from recent telemetry and explains its inputs and prediction output clearly.
- [ ] Detect and visually alert on pit-stop windows when forecast or observed pace degradation exceeds 1.5 seconds per lap.
- [ ] Include a LangChain and FAISS retrieval pipeline that indexes race and telemetry context and produces real-time commentary overlays grounded in detected events.
- [ ] Provide Analyst, Casual, and Beginner audience controls that adapt terminology, depth, and explanation style without changing the underlying telemetry evidence.
- [ ] Add transparent sample fan signals, a fan propensity score, a greater-than-70% purchase-likelihood trigger, and targeted Formula 1 merchandise offer cards alongside personalized commentary.
- [ ] Keep the Python project structure concise and explainable, with separate telemetry, prediction, commentary, and propensity modules plus a clear synthetic-data path.
- [ ] Provide clear setup/run instructions, dependency configuration, fallback behavior documentation, and concise comments suitable for an interview walkthrough.
