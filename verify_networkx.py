"""Memeriksa BFS dan A* buatan sendiri dengan NetworkX (hanya untuk verifikasi).

- Langkah BFS harus sama dengan jalur terpendek NetworkX (tanpa bobot).
- Biaya A* harus sama dengan biaya optimal Dijkstra NetworkX (A* optimal karena heuristik admissible).
- Biaya BFS harus >= optimal (BFS tidak mengoptimalkan biaya).
Jalankan:  python verify_networkx.py     (butuh: pip install networkx)
"""
import networkx as nx

from agent import Environment, load_config
from search import astar, bfs

env = Environment(load_config())
g = env.grid
G = nx.DiGraph()
for r in range(g.h):
    for c in range(g.w):
        if g.passable(r, c):
            for m, cost in g.neighbors((r, c)):
                G.add_edge((r, c), m, weight=cost)

pts = [env.start] + [x["pos"] for x in env.goals]
checked = bad = bfs_mahal = 0
for a in pts:
    for b in pts:
        if a == b:
            continue
        rb, ra = bfs(g, a, b), astar(g, a, b)
        steps_ref = nx.shortest_path_length(G, a, b)
        opt = nx.dijkstra_path_length(G, a, b, weight="weight")
        checked += 1
        if rb["steps"] != steps_ref or ra["cost"] != opt or rb["cost"] < opt:
            bad += 1
            print("BEDA:", a, b, rb["steps"], steps_ref, ra["cost"], rb["cost"], opt)
        if rb["cost"] > opt:
            bfs_mahal += 1
print(f"Diperiksa {checked} pasangan titik; kesalahan: {bad}")
print(f"BFS berbiaya lebih besar dari optimal pada {bfs_mahal} pasangan (wajar: BFS meminimalkan langkah)")
print("BFS dan A* LOLOS verifikasi" if bad == 0 else "ADA PERBEDAAN - periksa kode")
