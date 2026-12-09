# ARC experiment and desktop release checks

The historical `VALIDATION.md` and `VALIDATION.json` document the pre-cluster
software release and deliberately retain that earlier date and source fingerprint.
This document records subsequent real-data work and the completed desktop release.

## ARC outcomes reported by the run

- Synthetic cluster self-test job completed, including the source
  check with 48 planned rows, 46 labelled rows, and no source failures.
- The full import planned 140,256 station/cycle/lead rows and reported 138,281
  labelled rows. The accepted source-failure count was 39 (24 GOES patches,
  14 GOES scenes, one IEM source). The accepted dataset identity in the selected
  experiment is `351520bcd580abf070a5`.
- Full import/finalization job completed. The experiment chain ran training, selection, baseline fitting, evaluation and reporting. The user supplied Slurm
  confirmation that the report job completed with exit code `0:0`.
- The compact ARC output package contained 24 selected portable model bundles,
  `selected.json`, five metric tables, four figures, and `report.json`. Model
  exports and report summaries are included in this release. The full archive,
  per-case predictions, and training optimizer checkpoints remain on ARC.

## Desktop release checks

- The default `configs/live.yaml` is compatible with the exported model schema.
  A YAML integer-key versus JSON string-key mismatch in satellite lead
  footprints was fixed in the desktop configuration without changing the
  training package or model weights. Imported YAML integer keys are normalized
  in the GUI.
- The GUI opens with `mos_numeric_mlp_lr0.001_seed11.pt` loaded. The historical
  Denver demonstration retains its original measurements and images; its
  manifest's supported lead/cycle lists are broadened to match the full model
  schema while retaining only the actual two 6/12-hour rows. This example is
  excluded from all research metrics.
- A Linux desktop inspection confirmed the scrollable page, bottom forecast
  controls, horizontal results scroll area, and C13 preview. Windows display
  scaling and a contemporary network fetch were not directly tested here.
- All eight model families at seed 11 loaded and returned finite forecasts on
  the bundled historical input snapshot. The two default MOS bundles were
  compared against HRRR-plus-predicted-residual arithmetic in automated tests.
- `python -m pytest -q` on the completed release: 39 passed, one skipped. The
  same multiworker IPC skip described in the earlier validation still applies
  to this local Linux environment.

This is a retrospective software and statistical experiment. It does not
validate live GOES-19 transfer, arbitrary locations, or operational availability.
