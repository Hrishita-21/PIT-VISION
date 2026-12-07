"""Return a small, consistent telemetry table from FastF1 or demo data."""

from __future__ import annotations

from typing import Tuple

import numpy as np
import pandas as pd

try:
    import fastf1
except Exception:  # FastF1 is optional at runtime; the demo must still work.
    fastf1 = None


COMPOUND_OFFSET = {"SOFT": 0.0, "MEDIUM": 0.65, "HARD": 1.2}


def synthetic_telemetry(driver: str = "VER", laps: int = 48) -> pd.DataFrame:
    """Generate believable telemetry with two stints and a visible degradation curve."""
    rng = np.random.default_rng(19)
    rows = []
    stint_starts = [(1, "SOFT"), (18, "MEDIUM"), (35, "HARD")]

    for lap in range(1, laps + 1):
        start, compound = max((item for item in stint_starts if item[0] <= lap), key=lambda x: x[0])
        stint_lap = lap - start + 1
        baseline = 82.1 + COMPOUND_OFFSET[compound]
        degradation = 0.075 * stint_lap + 0.0065 * (stint_lap**2)
        lap_time = baseline + degradation + rng.normal(0, 0.12)
        speed = 319 - (0.55 * stint_lap) + rng.normal(0, 1.3)
        position = int(np.clip(2 + round(rng.normal(0, 0.35)), 1, 6))
        event = ""
        if lap in (18, 35):
            event = "PIT STOP"
        elif lap == 12:
            event = "DRS TRAIN"
        elif lap == 28:
            event = "CLEAN AIR"
        rows.append(
            {
                "lap": lap,
                "driver": driver,
                "lap_time": round(float(lap_time), 3),
                "pace_loss": round(float(degradation), 3),
                "speed": round(float(speed), 1),
                "compound": compound,
                "stint_lap": stint_lap,
                "tyre_life": stint_lap,
                "position": position,
                "event": event,
            }
        )
    return pd.DataFrame(rows)


def _fastf1_telemetry(year: int, grand_prix: str, session_name: str, driver: str) -> pd.DataFrame:
    """Load completed-session laps and normalize them into the app's table."""
    if fastf1 is None:
        raise RuntimeError("FastF1 is not installed")

    session = fastf1.get_session(year, grand_prix, session_name)
    session.load(telemetry=False, laps=True, weather=False, messages=False)
    laps = session.laps.pick_driver(driver).pick_quicklaps().copy()
    if laps.empty:
        raise RuntimeError(f"No usable laps found for {driver}")

    laps = laps.sort_values("LapNumber").tail(48)
    lap_times = laps["LapTime"].dt.total_seconds()
    base = float(lap_times.min())
    compound = laps["Compound"].fillna("MEDIUM").str.upper()
    if "TyreLife" in laps.columns:
        stint_lap = laps["TyreLife"].fillna(1).astype(int)
    else:
        stint_lap = laps.groupby("Stint").cumcount() + 1
    speed = laps["SpeedST"].fillna(0).astype(float)
    event = [
        "PIT STOP" if ("PitInTime" in laps and pd.notna(row.PitInTime)) else ""
        for row in laps.itertuples()
    ]
    return pd.DataFrame(
        {
            "lap": laps["LapNumber"].astype(int).to_numpy(),
            "driver": driver,
            "lap_time": lap_times.round(3).to_numpy(),
            "pace_loss": (lap_times - base).round(3).to_numpy(),
            "speed": speed.round(1).to_numpy(),
            "compound": compound.to_numpy(),
            "stint_lap": stint_lap.to_numpy(),
            "tyre_life": stint_lap.to_numpy(),
            "position": laps["Position"].fillna(1).astype(int).to_numpy(),
            "event": event,
        }
    )


def load_telemetry(
    source: str = "Demo telemetry",
    year: int = 2024,
    grand_prix: str = "Belgian Grand Prix",
    session_name: str = "Race",
    driver: str = "VER",
) -> Tuple[pd.DataFrame, str]:
    """Return telemetry plus a short source label for the UI."""
    if source == "FastF1 session":
        try:
            return _fastf1_telemetry(year, grand_prix, session_name, driver), "FastF1 session"
        except Exception as exc:
            fallback = synthetic_telemetry(driver)
            return fallback, f"Synthetic fallback · {type(exc).__name__}"
    return synthetic_telemetry(driver), "Synthetic race model"
