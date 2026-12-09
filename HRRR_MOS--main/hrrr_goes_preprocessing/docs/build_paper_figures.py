"""Render the two real GOES source examples used in the research paper.

These are source-check inputs bundled with the project, not the ARC training archive.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'paper_figures'
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False})


def draw(folder, output):
    base = ROOT / 'example_data' / folder
    manifest = json.loads((base / 'manifest.json').read_text())
    sid = next(s for s in manifest['samples'] if s.startswith('DEN_'))
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.2), constrained_layout=True)
    for ax, band, limits in zip(axes, ('13', '8'), ((200, 315), (200, 255))):
        meta = manifest['samples'][sid]['satellite'][band]
        with np.load(base / meta['path']) as data:
            kelvin = data['image_k'][0].astype(float)
            mask = data['valid_mask'][0].astype(bool)
        kelvin[~mask] = np.nan
        im = ax.imshow(kelvin, cmap='magma_r', vmin=limits[0], vmax=limits[1],
                       interpolation='nearest', origin='upper')
        ax.set_title(f'GOES {"C13 clean window" if band == "13" else "C08 water vapour"}')
        ax.set_xlabel('Reprojected pixel'); ax.set_ylabel('Reprojected pixel')
        cb = fig.colorbar(im, ax=ax, shrink=.8, pad=.025)
        cb.set_label('Brightness temperature (K)')
    fig.savefig(OUT / output, dpi=210, facecolor='white')
    plt.close(fig)


def tradeoff():
    data = pd.read_csv(ROOT / 'results' / 'metrics_across_seeds.csv')
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.3), sharey=True, constrained_layout=True)
    for ax, split, title in zip(axes, ('test', 'test_spatial'),
                                ('Temporal test', 'Withheld stations')):
        subset = data[data.split == split]
        for strategy, color, marker in (('learned', '#126b65', 'o'),
                                        ('random', '#b36a2b', 's')):
            p = subset[subset.model == f'mos/masked_hybrid/{strategy}'].sort_values('mean_cost')
            ax.plot(p.mean_cost, p.mean_rmse_c, marker=marker, color=color,
                    linewidth=1.7, markersize=5, label=f'Masked: {strategy}')
        for model, label, color, marker in (
            ('mos/numeric_mlp', 'Numerical MOS', '#26495e', 'D'),
            ('mos/overview_hybrid', 'C13 overview MOS', '#7b5886', '^')):
            p = subset[subset.model == model].iloc[0]
            ax.scatter([p.mean_cost], [p.mean_rmse_c], s=75, c=color,
                       marker=marker, label=label, zorder=4)
        ax.set_title(title)
        ax.set_xlabel('Mean optional proxy cost')
        ax.grid(alpha=.2)
        ax.set_xlim(-.10, 3.30)
        ax.set_ylim(2.08, 2.25)
    axes[0].set_ylabel('RMSE (°C)')
    axes[1].legend(loc='upper right', frameon=False, fontsize=8)
    fig.savefig(OUT / 'budget_tradeoff.png', dpi=210, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    draw('denver_smoke', 'goes_2025_denver.png')
    draw('source_check_2021', 'goes_2021_denver.png')
    tradeoff()
    print('Rendered GOES-19 smoke and GOES-16 preflight examples')
