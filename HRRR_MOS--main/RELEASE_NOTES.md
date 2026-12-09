# Public release audit

This revision preserves the completed 2021–2024 HRRR–GOES study. It does not incorporate the separate continental HGAT project.

## Changes

- Added a root-level README with the actual held-out test metrics, research report, diagrams, reproducibility limits, and first-time installation steps.
- Added a headless historical example using the bundled numerical MOS model and restricted PyTorch weights-only loading. The original GUI remains available.
- Added root ignore rules and SHA-256 checksums for the distributed model bundles.
- Removed machine-specific station-list paths from six example JSON files and all 24 portable model bundles, and internal scheduler job IDs from the production validation notes. Original provenance fingerprints were retained as historical identifiers; path sanitization changes the distribution-file hashes, not the training-data identity. The example snapshots are not intended for resuming the original full import.
- Preserved the original project structure, all model parameters, research PDF and LaTeX, metric tables, and training source.

## Checks completed in this audit

- All 20 `forecastprep/*.py` files match the original uploaded archive byte-for-byte. The original source fingerprint is `d8ddc72e9d9c2c2b6cab`, matching all 24 bundles. Preserve LF line endings for package Python files.
- All 24 model archives were checked structurally. The only pickle opcode changes were the station-list metadata strings; all non-pickle ZIP members (including tensor storages) are byte-identical. This check did not execute the legacy pickle payloads.
- All 18 non-masked model bundles loaded with `torch.load(..., weights_only=True)` on CPU; their model tensors were finite and the source identifiers matched. The six masked bundles include fitted policy objects and were checked structurally, not executed.
- Python syntax checks passed for all Python files. The test suite collected 40 tests. A targeted subset of 13 tests passed, covering Slurm submission dependencies, initialization cutoffs, time alignment, spatial geometry, configuration guards and related checks.
- The new headless demo reached the Parquet input loader, but full inference could not be rerun because this audit environment lacks `pyarrow`/`fastparquet`. Full dependency installation, the complete test suite, live weather acquisition and GUI rendering were not revalidated here. The original completed release reports 39 passing tests and one environment-dependent skip; those are historical checks, not a new full-suite result.
- The source archive is not a complete production dataset. Exact test-score replication requires reconstructing or recovering the original archive and per-case predictions.

## Before publishing

Confirm attribution and the redistribution terms for the included artifacts and third-party data. Select a license only if you wish to grant reuse rights. The report currently has an empty author field; add the appropriate author attribution before using it as a personal research paper.

If an earlier revision was pushed to GitHub, these changes clean the current snapshot only. Historical commits, forks and downloaded archives may still contain the original machine paths. Review the repository history separately if removal from history is required.
