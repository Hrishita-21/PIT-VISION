"""Explainable Random Forest forecasting for the next-lap pit decision."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


DEGRADATION_THRESHOLD = 1.5
COMPOUND_CODE = {"SOFT": 0, "MEDIUM": 1, "HARD": 2}


@dataclass
class PitWindowResult:
    predicted_loss: float
    threshold: float
    pit_window_open: bool
    current_lap: int
    next_lap: int
    features: list[str]


def forecast_pit_window(telemetry: pd.DataFrame) -> PitWindowResult:
    """Train on the same session and forecast degradation for the next lap."""
    data = telemetry.copy()
    data["compound_code"] = data["compound"].map(COMPOUND_CODE).fillna(1)
    features = ["lap", "compound_code", "stint_lap", "speed"]
    target = "pace_loss"

    model = RandomForestRegressor(n_estimators=80, random_state=11, min_samples_leaf=2)
    model.fit(data[features], data[target])
    current = data.iloc[-1]
    next_row = pd.DataFrame(
        [
            {
                "lap": current["lap"] + 1,
                "compound_code": current["compound_code"],
                "stint_lap": current["stint_lap"] + 1,
                "speed": current["speed"] - 0.4,
            }
        ]
    )
    predicted = float(model.predict(next_row)[0])
    return PitWindowResult(
        predicted_loss=round(predicted, 2),
        threshold=DEGRADATION_THRESHOLD,
        pit_window_open=predicted > DEGRADATION_THRESHOLD,
        current_lap=int(current["lap"]),
        next_lap=int(current["lap"] + 1),
        features=features,
    )
