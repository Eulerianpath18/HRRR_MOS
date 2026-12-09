# Research report

The full research paper is [RESEARCH_REPORT.tex](RESEARCH_REPORT.tex). Its compiled version is [RESEARCH_REPORT.pdf](RESEARCH_REPORT.pdf), and [RESEARCH_REPORT_OVERLEAF.zip](RESEARCH_REPORT_OVERLEAF.zip) includes `main.tex` and the raster figures for direct Overleaf import. The CNN and model-flow schematics are vector TikZ drawings inside the LaTeX source.

The report describes the 2021--2024 HRRR, GOES-16, and station-observation experiment; ARC import and PyTorch training; mathematical model; chronological and geographic tests; budgeted optional-feature policy; results; limitations; and research implications. Figures can be rebuilt from bundled summary data and source-check images with `python docs/build_report_figures.py` and `python docs/build_paper_figures.py`. The 2025 GOES-19 satellite panels illustrate the input format; they are outside the 2021--2024 training and test archive.

Selected primary sources cited by the paper are the [NOAA HRRR description](https://rapidrefresh.noaa.gov/hrrr/), [NOAA ABI channel information](https://www.nesdis.noaa.gov/our-satellites/currently-flying/goes-east-west/abi-scan-mode-information-and-channel-summary), and [IEM ASOS archive](https://mesonet.agron.iastate.edu/request/download.phtml).
