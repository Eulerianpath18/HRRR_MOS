"""Package the authoritative LaTeX paper and its figures for Overleaf."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
source = (DOCS / 'RESEARCH_REPORT.tex').read_text()
names = set(re.findall(r'\\includegraphics\[[^]]*\]\{([^}]+)\}', source))
assert names
figures = {}
for name in names:
    matches = [p for folder in (ROOT / 'results' / 'paper_figures',
                               ROOT / 'results' / 'report_figures', ROOT / 'results')
               if (p := folder / name).is_file()]
    if len(matches) != 1:
        raise ValueError(f'Expected one source for {name}, got {matches}')
    figures[name] = matches[0]
packed = source.replace(
    r'\graphicspath{{../results/paper_figures/}{../results/report_figures/}{../results/}}',
    r'\graphicspath{{figures/}}')
assert r'\graphicspath{{figures/}}' in packed
output = DOCS / 'RESEARCH_REPORT_OVERLEAF.zip'
with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
    archive.writestr('main.tex', packed)
    archive.writestr('README.txt',
                     'Create an Overleaf project from this ZIP. Compile main.tex with pdfLaTeX.\n'
                     'All raster figures are in figures/. The two mathematical schematics use TikZ in main.tex.\n')
    for name, path in sorted(figures.items()):
        archive.write(path, f'figures/{name}')
with ZipFile(output) as archive:
    assert archive.testzip() is None
print(f'Packaged {len(figures)} raster figures in {output}')
