# Desktop forecasts

The GUI runs locally on the CPU. It can import a YAML configuration, choose a
weather station, download inputs for the latest eligible HRRR cycle, display the
satellite image, edit numerical inputs, and use a trained model for prediction.
This release includes the selected exported models; the full training archive
stays on ARC. A vertical scroll area keeps controls reachable on smaller screens
or with Windows display scaling. The forecast table scrolls horizontally.

## Open it

For a fresh install, follow the [repository quick start](../README.md#quick-start-offline-demonstration). Only load `.pt` files you trust: the legacy GUI uses pickle deserialization. The numerical offline CLI demo uses weights-only loading.

In PowerShell, from this project's folder with your existing environment:

```powershell
.\.venv\Scripts\python.exe forecast_gui.py
```

Alternatively, run `forecast_gui.py` in PyCharm using the project interpreter.
`launch_gui.bat` provides a double-click launcher when `.venv` is in this folder.
If extracting this release into a new directory, select the working interpreter
you already installed; do not create another environment unnecessarily. Install
the updated package into that interpreter once with `python -m pip install -e .`
if it still points to an older project directory. On Windows use that interpreter's
full path instead of `python` if Python is not on PATH.

The included MOS numerical model (`mos_numeric_mlp_lr0.001_seed11.pt`) loads
automatically. Click **View example** to open the included August 2025 Denver
snapshot, **Calculate forecast** to see the two historical 6/12-hour forecasts,
and **Satellite overview** to inspect its infrared image. The example is outside
the evaluation cohort and is a software demonstration, not a new skill test.
The source measurements are unchanged; see `example_data/model_demo/README.md`.

## Use a trained model

The ARC report job exported 24 selected neural models into `gui_models/` in this
release. Each `.pt` bundle includes weights, training
normalization, feature definitions and (for masked models) the fitted policy.
You do not need the training dataset, optimizer checkpoints or a GPU on your PC.

1. The numerical MOS seed 11 bundle is loaded at startup. To compare models,
   click **Load model...** and choose another `.pt` file from `gui_models`. The
   filename identifies mode, architecture, and seed. The GUI uses one seed at a
   time, not a seed ensemble; the default seed is a convenience choice, not a
   test-selected seed. The overview hybrid has lower aggregate error at the two
   geographic holdouts in this experiment, but that is not a validated
   deployment rule for new sites.
2. Choose a **Location**.
3. Click **Load latest forecast inputs**. Initial downloads can take several
   minutes. The interface stays responsive and prevents conflicting edits while
   a request runs. A completed cycle is reused from the local cache.
4. Inspect the numerical inputs and satellite image, select forecast leads,
   and click **Calculate forecast**.
5. **Save results...** exports predictions, station ID, cycle/valid times, raw
   HRRR values, MOS corrections and optional acquisition cost to CSV.

Use this version of the project locally. Model compatibility checks reject a
different package-source version. `best.pt` and `last.pt` are training
checkpoints, not portable GUI bundles. To export manually on ARC:

```bash
source arc/config.sh
"$FORECAST_ENV/bin/python" -m forecastprep.cli export-gui "$FORECAST_DATA" --runs "$FORECAST_RUNS" --output "$FORECAST_RUNS/gui_models"
```

## Locations and configurations

The default dropdown contains the 12 stations from `configs/stations_research.csv`.
**Load stations...** imports another station CSV with these exact columns:

```csv
station_id,latitude,longitude,iem_network
DEN,39.8328,-104.6575,CO_ASOS
COS,38.8058,-104.7008,CO_ASOS
```

Use the actual IEM station identifier, coordinates and network. This is a
station-based interface, not a worldwide city geocoder. HRRR coverage, nearby
grid cells, station observations and usable GOES imagery are required. Selecting
a new station does not establish model accuracy there. The GUI flags stations
outside the fitting station set, including the designated geographic holdouts.

**Load config...** accepts the project's YAML format, including its station CSV
reference. Relative CSV paths are resolved against the YAML file's directory.
Integer or quoted-string keys for satellite lead footprints are both accepted.
The default `configs/live.yaml` retains the research features, geometry and
6/12/24/48-hour leads, and uses GOES-19 for contemporary acquisition. Dates in this
file are replaced by the selected recent cycle; historical train/val splits are
not applied to GUI downloads. A loaded model rejects incompatible feature or
image configurations. Loading a configuration clears previous inputs and results.

**Open saved inputs...** reopens a completed single-cycle folder, for example a
subfolder of `data/gui_cache`. Keep the whole folder, including its image files
and manifest. A full multi-cycle training archive is not a GUI input snapshot.
Switching stations clears manual edits and predictions; a snapshot from another
station cannot silently be used for the newly selected location.

## Time alignment and interpretation

"Latest" means the most recent configured 00/12 UTC initialization whose assumed
90-minute HRRR publication delay has elapsed. Observations and satellite scans
are restricted to their initialization-time cutoffs, matching training. It does
not combine a forecast from an old cycle with observations collected at click
time. All displayed times are UTC. Lead hours are measured from initialization,
so a short lead can already be in the past when you open the GUI; check the valid
time. The application does not automatically switch to hourly cycles that were
absent from training.

The 2021–24 research archive uses GOES-16. GOES-19 became operational GOES-East
on 7 April 2025 ([NOAA notice](https://www.noaa.gov/news-release/noaas-goes-19-satellite-now-operational-providing-critical-new-data-to-forecasters)).
The live configuration therefore uses GOES-19. The importer preserves the same
channels, physical units and geometry, but transfer accuracy across satellites
and years still needs evaluation. The GUI is a research interface, not a
validated operational weather service.

Double-click a numerical row to edit it. Edits apply to that lead's input vector
only, are held in memory, clear old predictions, and mark the saved prediction
as edited. Reopening or downloading inputs resets them. Editing a temperature
does not update the satellite scene; use edits as hypothetical scenarios.

MOS predicts a residual and adds it to HRRR exactly once. Direct models predict
temperature directly. The **Policy budget** and strategy affect masked models;
fixed models use their configured feature set. Costs are the experiment's
relative compute proxies, not seconds or a download-byte limit. Downloading a
snapshot prepares candidate inputs before policy inference.

## Failure handling

Missing required inputs, incompatible models/configurations, unsupported leads,
invalid edits and nonfinite predictions produce visible errors rather than a
fabricated forecast. Input downloads retain the pipeline's completed-cycle
checkpoints and cache; an interrupted unfinished cycle can be retried. Training
checkpoints and ARC recovery remain unchanged; see `docs/RECOVERY.md`.

Network access is needed only to fetch inputs. Model inference and inspection of
complete cached inputs work offline. The downloaded single-cycle folder is much
smaller than the research archive, although raw HRRR/GOES files can still be large.
You may remove obsolete `data/gui_cache` folders while the GUI is closed; the GUI
does not automatically erase them.
