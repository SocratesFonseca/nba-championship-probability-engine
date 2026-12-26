import json
import math

from app.scripts import export_static as export_module
from app.services import prediction_service


def test_export_writes_every_season(tmp_path, monkeypatch):
    settings = prediction_service.settings
    monkeypatch.setattr(
        settings, "nba_model_output_dir", str(export_module.ARTIFACTS_DIR)
    )
    monkeypatch.setattr(
        settings,
        "nba_prediction_data_path",
        str(export_module.ARTIFACTS_DIR / "prediction_features.csv"),
    )
    prediction_service.clear_prediction_caches()
    try:
        seasons = export_module.export_static(tmp_path)
    finally:
        prediction_service.clear_prediction_caches()

    assert len(seasons) == 41
    for season in seasons:
        data = json.loads((tmp_path / "predictions" / f"{season}.json").read_text())
        total = sum(team["championship_probability"] for team in data["teams"])
        assert math.isclose(total, 1.0, abs_tol=1e-9)
        assert sum(team["actual_champion"] for team in data["teams"]) == 1

    latest = json.loads((tmp_path / "predictions" / "latest.json").read_text())
    assert latest["season"] == seasons[-1]
