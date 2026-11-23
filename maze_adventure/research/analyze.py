"""Analyze saved evidence and render figures; never reruns benchmark searches."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read_pairs(folder):
    pairs = {}
    with (folder/'metrics.csv').open() as stream:
        for row in csv.DictReader(stream):
            for field in ('size','seed','path_steps','expanded','frontier_peak','pops'):
                row[field] = int(row[field])
            for field in ('density','median_ns','min_ns','max_ns'):
                row[field] = float(row[field])
            pairs.setdefault(row['case'],{})[row['algorithm']] = row
    rows = []
    for case,pair in pairs.items():
        b,a = pair['bfs'],pair['astar']
        rows.append({'case':case,'size':b['size'],'seed':b['seed'],'density':b['density'],'regime':b['regime'],'path_steps':b['path_steps'],'bfs_us':b['median_ns']/1000,'astar_us':a['median_ns']/1000,'time_ratio':a['median_ns']/b['median_ns'],'min_time_ratio':a['min_ns']/b['min_ns'],'expansion_ratio':a['expanded']/b['expanded'],'bfs_expanded':b['expanded'],'astar_expanded':a['expanded'],'bfs_frontier':b['frontier_peak'],'astar_frontier':a['frontier_peak']})
    return rows


def summary(rows, rng):
    ratios = np.array([r['time_ratio'] for r in rows])
    # Resample whole seed blocks, retaining every size/density case in a block.
    blocks = np.array([[r['time_ratio'] for r in sorted(rows,key=lambda r:r['case']) if r['seed']==seed] for seed in range(30)])
    sampled = rng.integers(0,30,size=(2000,30))
    bootstrap = np.median(blocks[sampled].reshape(2000,-1),axis=1)
    return {'n':len(rows),'time_ratio':float(np.median(ratios)),'q1':float(np.quantile(ratios,.25)),'q3':float(np.quantile(ratios,.75)),'ci_low':float(np.quantile(bootstrap,.025)),'ci_high':float(np.quantile(bootstrap,.975)),'astar_wins':int(np.sum(ratios<1)),'expansion_ratio':float(np.median([r['expansion_ratio'] for r in rows])),'bfs_us':float(np.median([r['bfs_us'] for r in rows])),'astar_us':float(np.median([r['astar_us'] for r in rows])),'min_time_ratio':float(np.median([r['min_time_ratio'] for r in rows])),'path_min':min(r['path_steps'] for r in rows),'path_max':max(r['path_steps'] for r in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=Path(__file__).resolve().parent/'data')
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    rows = read_pairs(args.data)
    figures = args.output/'figures'
    figures.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(20261122)
    summaries = {'overall':summary(rows,rng),'groups':[],'strata':[]}
    for regime in ('corner','local'):
        for density in (0.,.2,.4):
            subset = [r for r in rows if r['regime']==regime and r['density']==density]
            summaries['groups'].append({'regime':regime,'density':density,**summary(subset,rng)})
            for size in (11,15,19,25,31):
                summaries['strata'].append({'regime':regime,'density':density,'size':size,**summary([r for r in subset if r['size']==size],rng)})
    (args.output/'summary.json').write_text(json.dumps(summaries,indent=2))
    with (args.output/'paired_results.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':190})
    colors=['#245980','#c56c21','#37856b']
    fig,axes=plt.subplots(1,2,figsize=(10,3.7),sharey=True)
    for ax,regime in zip(axes,('corner','local')):
        for color,density in zip(colors,(0.,.2,.4)):
            group=[s for s in summaries['strata'] if s['regime']==regime and s['density']==density]
            x=[s['size'] for s in group]; y=np.array([s['time_ratio'] for s in group])
            ax.errorbar(x,y,yerr=[y-np.array([s['ci_low'] for s in group]),np.array([s['ci_high'] for s in group])-y],label=f'Loop density {density:.1f}',color=color,marker='o',capsize=3)
        ax.axhline(1,color='#555',ls='--',lw=1)
        ax.set(title=regime.capitalize()+' queries',xlabel='Grid width and height',xticks=[11,15,19,25,31]);ax.grid(axis='y',alpha=.2)
    axes[0].set_ylabel('Median paired time ratio  A* / BFS')
    axes[1].legend(fontsize=8,loc='best')
    fig.tight_layout();fig.savefig(figures/'timing.png');plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,3.7),sharey=True)
    for ax,regime in zip(axes,('corner','local')):
        for color,density in zip(colors,(0.,.2,.4)):
            group=[s for s in summaries['strata'] if s['regime']==regime and s['density']==density]
            ax.plot([s['size'] for s in group],[s['expansion_ratio'] for s in group],color=color,marker='o',label=f'Loop density {density:.1f}')
        ax.axhline(1,color='#555',ls='--',lw=1);ax.set(title=regime.capitalize()+' queries',xlabel='Grid width and height',xticks=[11,15,19,25,31],ylim=(0,1.07));ax.grid(axis='y',alpha=.2)
    axes[0].set_ylabel('Median paired expansion ratio  A* / BFS');axes[1].legend(fontsize=8)
    fig.tight_layout();fig.savefig(figures/'expansions.png');plt.close(fig)
    print(json.dumps({'overall':summaries['overall'],'groups':summaries['groups']},indent=2))


if __name__ == '__main__':
    main()
