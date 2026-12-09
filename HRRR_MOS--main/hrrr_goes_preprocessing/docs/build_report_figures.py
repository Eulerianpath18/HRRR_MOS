"""Regenerate descriptive report figures from bundled summaries and examples.

Run from any directory: python docs/build_report_figures.py
This script never accesses the full training archive or changes trained weights.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'report_figures'
OUT.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, GOLD, RED = '#143844', '#007c72', '#db8b27', '#ba4b42'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'savefig.dpi': 170})


def save(name):
    plt.savefig(OUT / name, bbox_inches='tight', facecolor='white')
    plt.close()


def box(ax, xy, size, label, color=TEAL, size_pt=10):
    x, y = xy
    w, h = size
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.018,rounding_size=0.025',
                                linewidth=1.3, edgecolor=color, facecolor='#f4faf9'))
    ax.text(x+w/2, y+h/2, label, ha='center', va='center', color=NAVY,
            fontsize=size_pt, linespacing=1.35)


def arrow(ax, start, end, color=NAVY):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=13,
                                 linewidth=1.4, color=color, connectionstyle='arc3'))


def diagram_axes():
    fig, ax = plt.subplots(figsize=(11, 5.3))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
    return fig, ax


def architecture():
    _, ax = diagram_axes()
    box(ax, (.02,.68), (.23,.23), 'Core values + masks\nstation, time, lead, obs.\nHRRR temperature (MOS)',size_pt=8.5)
    box(ax, (.02,.37), (.23,.19), 'Mandatory C13 overview\n32 × 32 K + valid mask',size_pt=8.5)
    box(ax, (.02,.06), (.23,.19), 'Optional groups\nlags, HRRR fields, crops\n128 × 128 C13/C08',size_pt=8.5)
    box(ax, (.34,.39), (.20,.22), 'Acquisition gates\nimage CNNs\n16-D embeddings',GOLD,size_pt=8.5)
    box(ax, (.64,.39), (.14,.22), 'Concatenate\nvisible inputs',size_pt=8.5)
    box(ax, (.82,.39), (.16,.22), 'MLP 128 → 64 → 1\nSiLU, dropout .1',RED,size_pt=8.5)
    arrow(ax,(.25,.79),(.64,.52)); arrow(ax,(.25,.47),(.34,.51)); arrow(ax,(.25,.16),(.34,.45))
    arrow(ax,(.54,.5),(.64,.5)); arrow(ax,(.78,.5),(.82,.5))
    ax.text(.90,.29,'MOS output: HRRR + predicted error\nDirect output: predicted temperature',
            ha='center', va='center', fontsize=9.5, color=NAVY)
    ax.text(.50,.08,'Optional image encoders are skipped when their actions are not acquired.',
            ha='center', color='#566b72', fontsize=9)
    save('architecture.png')


def acquisition():
    _, ax = diagram_axes()
    box(ax,(.04,.55),(.20,.22),'Visible state\ncore + overview +\nacquired actions')
    box(ax,(.31,.55),(.20,.22),'Frozen predictor\nrepresentation +\nremaining budget',GOLD)
    box(ax,(.58,.55),(.20,.22),'Action-wise ridge\npredicted squared-error\nreduction / cost',GOLD)
    box(ax,(.82,.55),(.16,.22),'Best feasible\npositive action\nor stop',RED)
    arrow(ax,(.24,.66),(.31,.66)); arrow(ax,(.51,.66),(.58,.66)); arrow(ax,(.78,.66),(.82,.66))
    box(ax,(.34,.14),(.32,.19),'Reveal selected group; debit cost;\nupdate masks and state')
    arrow(ax,(.90,.55),(.66,.23)); arrow(ax,(.34,.23),(.14,.55))
    ax.text(.51,.04,'The utility regressors are fitted on a later chronological training partition; inference sees no targets or unacquired values.',
            ha='center', va='center', fontsize=8.8, color='#566b72')
    save('acquisition_schematic.png')


def split_timeline():
    fig,ax=plt.subplots(figsize=(10.7,2.7))
    segments=[(0,1.6,'2021–22 predictor fitting\nearly 80% of initialization times',TEAL),
              (1.6,.4,'Policy\n20%',GOLD),
              (2,1,'2023 validation',NAVY),(3,1,'2024 testing',RED)]
    for x,w,lab,color in segments:
        ax.add_patch(Rectangle((x,.38),w,.38,facecolor=color,edgecolor='white'))
        ax.text(x+w/2,.57,lab,ha='center',va='center',color='white',fontsize=8.8)
    ax.text(2,.16,'IML and LBF excluded from predictor and policy fitting; evaluated separately in 2024.',
            ha='center',fontsize=9,color=NAVY)
    ax.set_xlim(-.05,4.05);ax.set_ylim(0,1);ax.axis('off')
    save('split_timeline.png')


def footprint():
    fig,ax=plt.subplots(figsize=(10.0,5.7))
    widths=[400,800,1200,1600]
    colors=['#3c9992','#cb9e3c','#547c9e','#b46258']
    for w,color,h in zip(reversed(widths),reversed(colors),reversed([6,12,24,48])):
        ax.add_patch(Rectangle((-w/2,-w/2),w,w,fill=False,linewidth=2.2,edgecolor=color,
                               label=f'{h} h C13 context: {w} km'))
    ax.plot(0,0,'o',color=NAVY,markersize=8)
    ax.text(25,25,'station',color=NAVY)
    ax.set_aspect('equal');ax.set_xlim(-900,900);ax.set_ylim(-900,900)
    ax.set_xlabel('east–west displacement (km)');ax.set_ylabel('north–south displacement (km)')
    ax.legend(loc='upper left',bbox_to_anchor=(1.02,1.0),fontsize=9,frameon=False)
    fig.subplots_adjust(right=.68,bottom=.15)
    fig.text(.50,.035,'Local C13 crops use half of each context width; all crops are resampled to 128 × 128.',
             ha='center',fontsize=9,color='#566b72')
    save('lead_footprints.png')


def stations():
    f=pd.read_csv(ROOT/'configs/stations_research.csv')
    fig,ax=plt.subplots(figsize=(7.9,5.2))
    held=f.station_id.isin(['IML','LBF'])
    ax.scatter(f.loc[~held,'longitude'],f.loc[~held,'latitude'],s=65,c=TEAL,label='Fitting stations')
    ax.scatter(f.loc[held,'longitude'],f.loc[held,'latitude'],s=85,c=RED,marker='s',label='Held-out stations')
    for row in f.itertuples():ax.annotate(row.station_id,(row.longitude,row.latitude),xytext=(5,5),textcoords='offset points',fontsize=9)
    ax.set_xlabel('longitude (degrees)');ax.set_ylabel('latitude (degrees)')
    ax.set_title('Station locations (coordinate scatter, not a geographic basemap)')
    ax.legend(frameon=False);ax.grid(alpha=.2)
    save('station_locations.png')


def satellite():
    sources=[('source_check_2021','GOES-16; 2021-01-01 init; 64 × 64 preflight'),
             ('denver_smoke','GOES-19; 2025-08-01 init; 800 × 800 smoke')]
    fig,axes=plt.subplots(2,2,figsize=(10.4,8.7))
    for i,(folder,description) in enumerate(sources):
        base=ROOT/'example_data'/folder
        m=json.loads((base/'manifest.json').read_text())
        sid=next(k for k in m['samples'] if k.startswith('DEN_'))
        for j,band in enumerate(['13','8']):
            meta=m['samples'][sid]['satellite'][band]
            with np.load(base/meta['path']) as d:
                pixels=d['image_k'][0].astype(float)
                valid=d['valid_mask'][0].astype(bool)
            pixels[~valid]=np.nan
            ax=axes[i,j]
            limits=(200,315) if band=='13' else (200,255)
            im=ax.imshow(pixels,cmap='magma_r',vmin=limits[0],vmax=limits[1],origin='upper',interpolation='nearest')
            ax.set_title(f'{description}\nC{band}; scan end {meta["scan_end_utc"][:16]} UTC',fontsize=9)
            ax.set_xlabel('reprojected pixel');ax.set_ylabel('reprojected pixel')
            cbar=fig.colorbar(im,ax=ax,fraction=.046,pad=.04);cbar.set_label('brightness temperature (K)')
    fig.suptitle('Illustrative real input scenes centred near Denver; separate dates/platforms and resolutions',fontsize=11)
    fig.tight_layout()
    save('satellite_examples.png')


def station_gains():
    f=pd.read_csv(ROOT/'results/metrics_station_id.csv')
    f=f[f.model.isin(['raw_hrrr','mos/numeric_mlp','mos/overview_hybrid'])]
    p=f.groupby(['split','station_id','model']).rmse_c.mean().unstack()
    fig,axes=plt.subplots(1,2,figsize=(11.4,5),sharex=True)
    for ax,split,title in zip(axes,['test','test_spatial'],['Temporal test: ten fitting-region stations','Spatial test: two excluded stations']):
        part=p.loc[split].sort_index()
        y=np.arange(len(part))
        ax.barh(y-.18,part['raw_hrrr']-part['mos/numeric_mlp'],height=.35,color=TEAL,label='Numerical MOS')
        ax.barh(y+.18,part['raw_hrrr']-part['mos/overview_hybrid'],height=.35,color=GOLD,label='C13 overview MOS')
        ax.set_yticks(y,part.index);ax.invert_yaxis();ax.axvline(0,color=NAVY,lw=.9)
        ax.set_title(title,fontsize=10);ax.set_xlabel('raw HRRR RMSE − model RMSE (°C)')
        ax.grid(axis='x',alpha=.2)
    axes[0].legend(loc='lower right',fontsize=8)
    fig.tight_layout();save('station_improvements.png')


def season_comparison():
    f=pd.read_csv(ROOT/'results/metrics_season.csv')
    names=['raw_hrrr','bias_mos','mos/numeric_mlp','mos/overview_hybrid']
    f=f[f.model.isin(names)]
    p=f.groupby(['split','season','model']).rmse_c.mean().unstack()
    colors=[NAVY,'#76919a',TEAL,GOLD]
    fig,axes=plt.subplots(1,2,figsize=(11,4.1),sharey=True)
    for ax,split,title in zip(axes,['test','test_spatial'],['Temporal test','Held-out stations']):
        part=p.loc[split].reindex(['DJF','MAM','JJA','SON'])
        x=np.arange(4)
        for i,(name,color) in enumerate(zip(names,colors)):
            ax.bar(x+(i-1.5)*.19,part[name],width=.18,color=color,label=name.replace('mos/',''))
        ax.set_xticks(x,['DJF','MAM','JJA','SON']);ax.set_ylim(1.7,2.55)
        ax.set_title(title);ax.set_ylabel('RMSE (°C)');ax.grid(axis='y',alpha=.2)
    axes[0].legend(ncol=2,fontsize=8,frameon=False)
    fig.tight_layout();save('season_comparison.png')


def uncertainty():
    f=pd.read_csv(ROOT/'results/metrics_overall.csv')
    specs=[('test','mos/numeric_mlp','Numerical MOS; temporal test',TEAL),
           ('test_spatial','mos/overview_hybrid','C13 overview MOS; held-out stations',GOLD)]
    fig,ax=plt.subplots(figsize=(9.3,4.2))
    for group,(split,model,label,color) in enumerate(specs):
        d=f[(f.split==split)&(f.model==model)].sort_values('seed')
        for j,row in enumerate(d.itertuples()):
            y=group*4+j
            improvement=row.raw_hrrr_rmse_c-row.rmse_c
            ax.errorbar(improvement,y,xerr=[[improvement-row.rmse_improvement_ci_low_c],
                                         [row.rmse_improvement_ci_high_c-improvement]],
                        fmt='o',color=color,capsize=3)
    ax.set_yticks([1,5],['Numerical MOS; seeds 11/29/47','Overview MOS; seeds 11/29/47'])
    ax.set_ylim(-.7,6.7);ax.invert_yaxis();ax.axvline(0,color=RED,ls='--')
    ax.set_xlabel('RMSE gain versus raw HRRR (°C); paired 7-day block interval')
    ax.set_title('Per-seed 95% intervals versus raw HRRR, not between models')
    ax.grid(axis='x',alpha=.2)
    save('bootstrap_intervals.png')


if __name__=='__main__':
    for task in [architecture,acquisition,split_timeline,footprint,stations,satellite,
                 station_gains,season_comparison,uncertainty]:task()
    print('Wrote',len(list(OUT.glob('*.png'))),'figures to',OUT)
