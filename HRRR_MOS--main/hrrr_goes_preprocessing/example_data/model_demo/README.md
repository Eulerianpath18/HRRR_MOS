# Portable model demonstration

This folder copies the two real Denver smoke samples from `../denver_smoke`.
The measurements, labels, image arrays, and sample IDs are unchanged. Only
`manifest.json`'s supported lead and cycle lists were widened to match the
2021–24 trained bundle configuration. The folder still contains **only** the
2025-08-01 00 UTC cycle and 6/12-hour inputs. It is a software inference demo,
outside the evaluation year, and is not used in any research metric.

Open it through **View example** in `forecast_gui.py`. The included MOS numerical
bundle is loaded automatically. Click **Calculate forecast** to see the two
historical predictions; select **Satellite overview** to inspect the image.
The interface's live forecast acquisition requires network access separately.
