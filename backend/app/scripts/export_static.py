"""Export every API response the dashboard needs as static JSON.

Predictions only cover completed seasons, so the responses never change between
model versions. Exporting them lets the frontend run on free static hosting
with no backend or database.

Run from the backend directory after retraining:

    python -m app.scripts.export_static
"""

from __future__ import annotations

import json
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = BACKEND_DIR / "runtime_artifacts"
DEFAULT_OUTPUT_DIR = BACKEND_DIR.parent / "frontend" / "public" / "data"

os.environ.setdefault("NBA_MODEL_OUTPUT_DIR", str(ARTIFACTS_DIR))
os.environ.setdefault(
    "NBA_PREDICTION_DATA_PATH", str(ARTIFACTS_DIR / "prediction_features.csv")
)

from app.schemas.predictions import (  # noqa: E402
    ModelStatusResponse,
    SeasonPredictionResponse,
)
from app.services.baseline_model import season_start_year  # noqa: E402
from app.services.prediction_service import (  # noqa: E402
    get_model_status,
    latest_available_season,
    load_processed_data,
    predict_season,
)


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


def export_static(output_dir: Path = DEFAULT_OUTPUT_DIR) -> list[str]:
    status = ModelStatusResponse.model_validate(get_model_status())
    if not status.available:
        raise RuntimeError(status.message)
    _write(output_dir / "models" / "status.json", status.model_dump(mode="json"))

    frame = load_processed_data()
    seasons = sorted(frame["season"].astype(str).unique(), key=season_start_year)
    latest = latest_available_season()
    for season in seasons:
        payload = SeasonPredictionResponse.model_validate(
            predict_season(season)
        ).model_dump(mode="json")
        _write(output_dir / "predictions" / f"{season}.json", payload)
        if season == latest:
            _write(output_dir / "predictions" / "latest.json", payload)

    _write(
        output_dir / "data" / "status.json",
        {
            "training_dataset_available": True,
            "season_range": {"start": seasons[0], "end": seasons[-1]},
            "row_count": int(len(frame)),
            "messages": ["Exported from the validated prediction dataset."],
        },
    )
    _write(output_dir / "health.json", {"status": "ok", "environment": "static"})
    return seasons


if __name__ == "__main__":
    exported = export_static()
    print(f"Exported {len(exported)} seasons: {exported[0]} to {exported[-1]}")
