# HRRR temperature forecast post-processing with GOES imagery

**Station-level model output statistics (MOS), satellite-assisted neural forecasting, and budgeted feature acquisition**

A retrospective research project comparing statistical and neural post-processors for near-surface temperature forecasts. The pipeline combines NOAA High-Resolution Rapid Refresh (HRRR) forecasts, station observations, and GOES-16 infrared/water-vapour imagery. It includes an end-to-end data pipeline, PyTorch models, Slurm workflows, an empirical research report, and a desktop forecasting demonstration.

**[Read the research report (PDF)](hrrr_goes_preprocessing/docs/RESEARCH_REPORT.pdf)** · [Experiment design](hrrr_goes_preprocessing/docs/EXPERIMENTS.md) · [Results (CSV)](hrrr_goes_preprocessing/results/metrics_across_seeds.csv) · [Desktop guide](hrrr_goes_preprocessing/GUI_GUIDE.md)

## Results

The experiment uses 2021–2022 for fitting, 2023 for validation, and 2024 for retrospective testing, with boundary purging. Two stations (IML and LBF) are excluded from fitting and evaluated separately in 2024.

| Model | Temporal test RMSE (°C) | Two-station geographic test RMSE (°C) |
|---|---:|---:|
| Raw HRRR | 2.302 | 2.315 |
| Bias MOS | 2.233 | 2.250 |
| Numerical MOS MLP | **2.108** | 2.217 |
| GOES overview MOS hybrid | 2.134 | **2.126** |
| Full GOES MOS hybrid | 2.135 | 2.145 |

Neural entries are means of RMSE across three training seeds at validation-selected hyperparameters; raw HRRR and bias MOS are single baselines. The numerical MLP reduces RMSE by **8.43%** relative to raw HRRR on 28,835 temporal-test cases. The overview hybrid reduces RMSE by **8.19%** on 5,620 cases at the two withheld sites. Bold denotes the best among the displayed methods, not a claim about every model in the full experiment. The geographic cohort is small; neither result establishes transfer to arbitrary locations.

![Temporal test RMSE by forecast lead](hrrr_goes_preprocessing/results/rmse_by_lead_test.png)

The numerical model outperformed the satellite hybrids on the temporal cohort; satellite context was associated with lower aggregate error at the two withheld sites. Learned feature acquisition did not demonstrate an advantage over random acquisition at comparable proxy cost. See the [report](hrrr_goes_preprocessing/docs/RESEARCH_REPORT.pdf) for paired time-block uncertainty, seed variability, and the full comparisons.

## Methodology

- **Data:** 12 stations; 00 and 12 UTC cycles; 6, 12, 24 and 48-hour lead times; 140,256 planned station/cycle/lead rows, 138,281 labelled after acquisition.
- **Models:** persistence, climatology, statistical MOS, numerical MLP and CNN-based satellite hybrids; direct temperature and residual-correction modes.
- **Evaluation:** chronological and geographic holdouts, train-only scaling, three seeds, validation-based hyperparameter selection, and paired seven-day block bootstrap.
- **Computing:** checkpointed training and acquisition on the University of Calgary ARC cluster with Slurm.

![Model architecture schematic](hrrr_goes_preprocessing/results/report_figures/architecture.png)

## Quick start (offline demonstration)

Use Python 3.12 (the originally tested version family). No GPU or weather downloads are required for the bundled historical example. Installation requires internet access to obtain dependencies.

```bash
git clone https://github.com/Eulerianpath18/HRRR_MOS-.git
cd HRRR_MOS-/hrrr_goes_preprocessing
python -m venv .venv
```

Activate on Linux/macOS with `source .venv/bin/activate`; in Windows Command Prompt use `.venv\Scripts\activate.bat`. Then install the CPU Torch wheel and project dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -c constraints-tested.txt -e ".[test]"
python -m pip check
python examples/portable_demo.py
```

The demo prints raw HRRR and corrected temperature predictions for two historical Denver forecasts (6h and 12h). These August 2025 examples are outside the research test cohort. They demonstrate inference, not measured forecast skill. The pinned constraints document the original Linux/Python 3.12 environment; platform-specific installation compatibility may vary. On macOS, install the appropriate PyTorch wheel from the standard package index instead.

To open the desktop interface, run `python forecast_gui.py` and click **View example** followed by **Calculate forecast**. Tkinter is required for the desktop app (on some Linux distributions install the OS `python3-tk` package). The GUI includes location selection, recent-input retrieval, infrared previews, numerical edits and CSV output. Only load model bundles from trusted sources: the legacy GUI loader uses Python pickle deserialization.

## Repository map

All implementation files remain under [`hrrr_goes_preprocessing/`](hrrr_goes_preprocessing/), preserving the original model/source compatibility.

| Path inside project | Purpose |
|---|---|
| `forecastprep/` | Data alignment, image preprocessing, feature acquisition, training and evaluation |
| `configs/` | Station inventory and experiment settings |
| `arc/` | Slurm submission and environment setup |
| `examples/`, `tests/` | Local demos, source checks and automated tests |
| `gui_models/` | 24 portable trained model bundles |
| `example_data/` | Small historical snapshots for software checks |
| `results/` | Published metric tables and plots |
| `docs/` | Research report, LaTeX source, methodology and recovery instructions |

## Reproducibility and limitations

See the [full project README](hrrr_goes_preprocessing/README.md), [ARC guide](hrrr_goes_preprocessing/START_HERE_ARC.md), and [production validation notes](hrrr_goes_preprocessing/docs/PRODUCTION_VALIDATION.md). The original completed release recorded 39 passing tests and one environment-dependent skip; the current release audit is documented [here](RELEASE_NOTES.md). The full meteorological archive, per-case predictions, and optimizer checkpoints are not included; exact independent recomputation of every reported metric requires those artifacts or reconstruction of the historical data. The published code and compact models allow local inference and software tests.

This is research software, not an operational weather product. Live GOES-19 transfer, arbitrary sites, operational availability and proxy acquisition costs are not independently validated. No external operational post-processor such as NBM was evaluated.

Primary data sources: [NOAA HRRR](https://rapidrefresh.noaa.gov/hrrr/), [NOAA GOES ABI](https://www.nesdis.noaa.gov/our-satellites/currently-flying/goes-east-west/abi-scan-mode-information-and-channel-summary), [Iowa Environmental Mesonet ASOS archive](https://mesonet.agron.iastate.edu/request/download.phtml). Refer to the research report for literature and methods.

## License and attribution

No explicit open-source license has been selected for this release. Public availability does not itself grant redistribution or reuse rights. Third-party data and software retain their respective terms. Please contact the repository owner about reuse or collaboration.
