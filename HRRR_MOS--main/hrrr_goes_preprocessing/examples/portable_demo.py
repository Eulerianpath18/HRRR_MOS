"""Offline inference with the included numerical MOS model (no downloads)."""
from pathlib import Path
import json
import math
import torch
from forecastprep.desktop import forecast
from forecastprep.runtime import source_id


def main():
    project = Path(__file__).resolve().parents[1]
    model_path = project / "gui_models/mos_numeric_mlp_lr0.001_seed11.pt"
    bundle = torch.load(model_path, map_location="cpu", weights_only=True)
    if bundle.get("format") != "forecastprep-gui-v1" or bundle.get("source_id") != source_id():
        raise ValueError("Model and package source are incompatible")
    rows = forecast(bundle, project / "example_data/model_demo", [6, 12], station_id="DEN")
    assert [r["lead_h"] for r in rows] == [6, 12]
    assert all(math.isfinite(r["prediction_c"]) for r in rows)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
