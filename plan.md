# PIT-VISION implementation plan

## Product scope
PIT-VISION is an interview-ready Formula 1 telemetry and fan-engagement desk. It runs as a complete Python/Streamlit application, keeps FastF1, Plotly, scikit-learn Random Forest, LangChain, and FAISS in the stack, and stays fully demoable with deterministic synthetic telemetry when live data is unavailable.

## Architecture
- `app.py`: Streamlit page composition, controls, KPI cards, charts, commentary, strategy, and commerce surfaces.
- `data/telemetry.py`: FastF1 adapter plus deterministic synthetic fallback. Both return the same small dataframe contract so the UI stays simple.
- `models/pit_window.py`: Random Forest regressor for next-lap degradation and a transparent threshold rule for pit-window detection.
- `services/commentary.py`: LangChain + FAISS context index when installed, with a readable token-overlap fallback. The same telemetry facts are formatted for Analyst, Casual, and Beginner personas.
- `services/fan_propensity.py`: small weighted propensity score using explainable fan signals and a >70% commerce trigger.
- `assets/styles.css`: red editorial visual system loaded by Streamlit.
- `public/manus-routes.json`: route manifest for the hosted preview.

## Design direction
- **Design movement:** editorial motorsport control room — premium paddock intelligence with a sharp broadcast layer.
- **Core principles:** high contrast, information hierarchy, restrained motion, and visible provenance for every insight.
- **Color philosophy:** near-black graphite grounds the dense telemetry; oxblood and Ferrari-like scarlet create urgency; warm ivory and muted rose keep the page elegant rather than noisy.
- **Layout paradigm:** left rail for session control, wide telemetry canvas in the center, and a narrow insight rail that behaves like a strategist's desk.
- **Signature elements:** thin red telemetry rails, pill-shaped live state markers, and large editorial numerals for lap/race context.
- **Interaction philosophy:** controls feel like a race engineer's console; changing persona or session updates the same evidence rather than hiding it.
- **Animation:** subtle pulse for live status, gentle lift on insight cards, and no distracting chart motion.
- **Typography:** Manrope for data and DM Serif Display for the wordmark and major editorial headlines.
- **Brand essence:** a compact telemetry-to-engagement desk that turns race data into strategic and fan-ready decisions; precise, cinematic, explainable.
- **Brand voice:** confident, concise, and evidence-led. Example lines: “The degradation curve has crossed the decision line.” and “Same data, a clearer story for every fan.”
- **Wordmark:** PIT-VISION uses a custom inline slash mark suggesting a pit-lane entry and telemetry spike.
- **Signature brand color:** `#E22D4F`, a deep scarlet signal that reads as both race urgency and premium editorial accent.

## Serving and constraints
The configured Preview runtime is port 3000. Streamlit listens on `0.0.0.0` and honors `PORT` when provided. No login or database is needed. `requirements.txt` pins the named Python stack and keeps optional live-data/vector dependencies graceful. The app never needs a provider key for the demo path.
