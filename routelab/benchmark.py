"""Reproducible comparison over seeded grids; timing varies by machine."""
import argparse
import csv
from pathlib import Path
from statistics import mean, median
from .search import ALGORITHMS, generate, search

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trials',type=int,default=100)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--output',type=Path,default=Path('benchmark.csv'))
    p.add_argument('--unweighted',action='store_true')
    args=p.parse_args()
    if not 1<=args.trials<=10000: p.error('trials must be 1–10000')
    data=[]
    for i in range(args.trials):
        grid,start,goal=generate(seed=args.seed+i,weighted=not args.unweighted)
        for algorithm in ALGORITHMS:
            r=search(grid,start,goal,algorithm)
            data.append({'seed':args.seed+i,'algorithm':algorithm,'reachable':bool(r.path),'cost':r.cost,'steps':len(r.path)-1 if r.path else None,'expanded':len(r.visited),'runtime_ms':round(r.runtime_ms,6)})
    with args.output.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    for a in ALGORITHMS:
        rows=[r for r in data if r['algorithm']==a]; reached=[r for r in rows if r['reachable']]
        cost=f"{mean(r['cost'] for r in reached):.2f}" if reached else 'n/a'
        print(f"{a:9} {len(reached):4}/{len(rows)} reachable | mean cost {cost:>6} | mean expanded {mean(r['expanded'] for r in rows):7.2f} | median {median(r['runtime_ms'] for r in rows):.3f} ms")
    print(f'CSV: {args.output}')

if __name__=='__main__': main()
