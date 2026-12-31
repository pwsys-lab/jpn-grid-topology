#!/usr/bin/env python3
"""Draw the public topology in an abstract layout.

Reads only data/buses.csv and data/branches.csv.  Positions inside each area
come from a force-directed layout of the area's graph (no geography); the
areas are placed on a fixed schematic grid.

usage: python scripts/draw_topology.py [OUT_DIR]   (default: figures/)
"""
import csv, sys, collections
from pathlib import Path
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'figures'
out.mkdir(parents=True, exist_ok=True)
rd = lambda p: list(csv.DictReader(open(root / 'data' / p, encoding='utf-8')))
B, L = rd('buses.csv'), rd('branches.csv')
area = {b['bus_id']: b['area'] for b in B}
kv = {b['bus_id']: (int(b['voltage_kv']) if b['voltage_kv'] else None) for b in B}

# schematic area grid (x, y) and box size
GRID = {'hokkaido': (4.2, 4.7), 'tohoku': (4.2, 2.95), 'tokyo': (4.2, 0.9), 'hokuriku': (2.6, 2.1),
        'chubu': (2.9, 0.6), 'kansai': (1.6, 0.6), 'chugoku': (0.2, 1.4), 'shikoku': (0.9, -0.7),
        'kyushu': (-1.2, 0.2), 'okinawa': (-1.4, -1.4)}
NAME = {'hokkaido': 'Hokkaido', 'tohoku': 'Tohoku', 'tokyo': 'Tokyo', 'hokuriku': 'Hokuriku', 'chubu': 'Chubu',
        'kansai': 'Kansai', 'chugoku': 'Chugoku', 'shikoku': 'Shikoku', 'kyushu': 'Kyushu', 'okinawa': 'Okinawa'}
pos, small = {}, []
for ar, (gx, gy) in GRID.items():
    g = nx.Graph()
    g.add_nodes_from(b for b in area if area[b] == ar)
    g.add_edges_from((l['from_bus'], l['to_bus']) for l in L if area[l['from_bus']] == ar == area[l['to_bus']])
    comps = sorted(nx.connected_components(g), key=len, reverse=True)
    main = g.subgraph(comps[0])
    p = nx.kamada_kawai_layout(main)
    xy = np.array(list(p.values())); c = xy.mean(axis=0)
    r = np.percentile(np.hypot(*(xy - c).T), 98) or 1
    s = 0.35 + 0.45 * np.sqrt(g.number_of_nodes() / 350)
    for k_, (x, y) in p.items(): pos[k_] = (gx + (x - c[0]) / r * s, gy + (y - c[1]) / r * s)
    small += [(ar, sub) for sub in comps[1:]]
# components cut off inside their area (they reach the main system through
# another area): place them on the area's rim, towards their outside neighbours
nb = collections.defaultdict(set)
for l in L: nb[l['from_bus']].add(l['to_bus']); nb[l['to_bus']].add(l['from_bus'])
for ar, sub in small:
    gx, gy = GRID[ar]; s = 0.35 + 0.45 * np.sqrt(sum(1 for b in area if area[b] == ar) / 350)
    out_nb = [pos[w] for u in sub for w in nb[u] if w not in sub and w in pos]
    t = np.arctan2(*(np.mean(out_nb, axis=0) - (gx, gy))[::-1]) if out_nb else 0.0
    sg = nx.Graph(); sg.add_nodes_from(sub)
    sg.add_edges_from((l['from_bus'], l['to_bus']) for l in L if l['from_bus'] in sub and l['to_bus'] in sub)
    p = nx.spring_layout(sg, seed=1) if len(sub) > 1 else {next(iter(sub)): np.zeros(2)}
    cx, cy = gx + 1.12 * s * np.cos(t), gy + 1.12 * s * np.sin(t)
    for k_, (x, y) in p.items(): pos[k_] = (cx + 0.06 * x, cy + 0.06 * y)

VCOL = {500: '#7a1f1f', 275: '#d1495b', 220: '#2e6f9e', 187: '#4f9d69', 154: '#8a8a8a', 132: '#c08a2b', None: '#b0b0b0'}
VLW = {500: 1.4, 275: 0.9, 220: 0.8, 187: 0.8, 154: 0.4, 132: 0.6, None: 0.4}
ORDER = [154, 132, 187, 220, 275, 500]
g = collections.defaultdict(list); opn = []
for l in L:
    seg = [pos[l['from_bus']], pos[l['to_bus']]]
    if l['normally_closed'] != '1': opn.append(seg); continue
    g[l['kind'] if l['kind'] in ('transformer', 'dc_link') else kv[l['from_bus']]].append(seg)
fig, ax = plt.subplots(figsize=(11, 10), layout='constrained')
for v in ORDER + [None]:
    if g.get(v): ax.add_collection(LineCollection(g[v], colors=VCOL[v], linewidths=VLW[v], zorder=2 + (ORDER.index(v) if v in ORDER else 0)))
if g.get('bus_coupler'): ax.add_collection(LineCollection(g['bus_coupler'], colors='#555555', linewidths=0.8, zorder=8))
if g.get('transformer'): ax.add_collection(LineCollection(g['transformer'], colors='#222222', linewidths=1.0, zorder=9))
if g.get('dc_link'): ax.add_collection(LineCollection(g['dc_link'], colors='#6a3d9a', linewidths=1.6, linestyles=(0, (3, 1.5)), zorder=9))
if opn: ax.add_collection(LineCollection(opn, colors='#9a9a9a', linewidths=0.7, linestyles=(0, (1, 1.5)), zorder=1))
for v in ORDER + [None]:
    p = [pos[b] for b in pos if kv[b] == v]
    if p: ax.scatter(*zip(*p), s=6 * (1.5 if v == 500 else 1), c=VCOL[v], edgecolors='white', linewidths=0.2, zorder=10)
for ar, (gx, gy) in GRID.items():
    n = sum(1 for b in area if area[b] == ar); s = 0.35 + 0.45 * np.sqrt(n / 350)
    ax.text(gx, gy + 1.15 * s + 0.1, f'{NAME[ar]} ({n})', ha='center', va='bottom', fontsize=10, color='#555555')
ax.set_aspect('equal'); ax.axis('off'); ax.autoscale_view()
H = [Line2D([], [], color=VCOL[v], lw=1.6, marker='o', ms=4, label=f'{v} kV') for v in [500, 275, 220, 187, 154, 132]]
H += [Line2D([], [], color='#222222', lw=1.6, label='transformer'), Line2D([], [], color='#555555', lw=1.0, label='bus coupler'),
      Line2D([], [], color='#6a3d9a', lw=1.6, ls=(0, (3, 1.5)), label='HVDC / frequency converter'),
      Line2D([], [], color='#9a9a9a', lw=1.0, ls=(0, (1, 1.5)), label='normally open')]
fig.legend(handles=H, loc='outside lower center', ncols=5, frameon=False)
ax.set_title(f'Japanese bulk power grid, anonymized topology ({len(B):,} buses, {len(L):,} branches; abstract layout, not geographic)', loc='left', fontsize=11, pad=24)
fig.savefig(out / 'topology_abstract.png', dpi=250, bbox_inches='tight')
print('wrote', out / 'topology_abstract.png')
