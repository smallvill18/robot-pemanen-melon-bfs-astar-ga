"""Algoritma pencarian jalur pada grid berbobot (4 arah): BFS dan A*. Ditulis sendiri (tanpa NetworkX).

Biaya satu langkah = biaya sel yang DIMASUKI. Simpul dihitung "diperiksa" (expanded)
saat diambil dari antrian/heap dan diproses.
- BFS : antrian FIFO, menjamin langkah paling sedikit, TIDAK menjamin biaya paling kecil.
- A*  : heap berdasarkan f = g + h, optimal bila heuristik admissible.
"""
import heapq
import time
from collections import deque
from itertools import count

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # atas, kanan, bawah, kiri


class Grid:
    def __init__(self, rows, costs):
        self.rows = rows
        self.h = len(rows)
        self.w = len(rows[0])
        self.costs = costs                     # karakter -> biaya; karakter lain = rintangan
        self.min_cost = min(costs.values())    # biaya langkah terkecil (untuk heuristik A*)

    def passable(self, r, c):
        return 0 <= r < self.h and 0 <= c < self.w and self.rows[r][c] in self.costs

    def cost(self, r, c):
        return self.costs[self.rows[r][c]]

    def neighbors(self, node):
        r, c = node
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if self.passable(nr, nc):
                yield (nr, nc), self.cost(nr, nc)


def heuristic(grid, a, b):
    """Jarak Manhattan x biaya langkah terkecil.

    Admissible: setiap langkah pada grid 4 arah mengurangi jarak Manhattan paling banyak 1,
    sedangkan biaya tiap langkah minimal min_cost, sehingga h(n) tidak pernah melebihi
    biaya sebenarnya. Juga konsisten, sehingga closed set aman dipakai.
    """
    return (abs(a[0] - b[0]) + abs(a[1] - b[1])) * grid.min_cost


def _result(grid, parent, start, goal, expanded, t0):
    dt = time.perf_counter() - t0
    if goal not in parent:
        return {"path": None, "steps": None, "cost": None, "expanded": expanded, "time": dt}
    path, n = [], goal
    while n is not None:
        path.append(n)
        n = parent[n]
    path.reverse()
    cost = sum(grid.cost(*n) for n in path[1:])
    return {"path": path, "steps": len(path) - 1, "cost": cost, "expanded": expanded, "time": dt}


def bfs(grid, start, goal):
    t0 = time.perf_counter()
    parent = {start: None}
    queue = deque([start])
    expanded = 0
    while queue:
        n = queue.popleft()
        expanded += 1
        if n == goal:
            break
        for m, _ in grid.neighbors(n):
            if m not in parent:
                parent[m] = n
                queue.append(m)
    return _result(grid, parent, start, goal, expanded, t0)


def astar(grid, start, goal):
    t0 = time.perf_counter()
    parent, closed = {}, set()
    best_g = {start: 0}
    tie = count()
    heap = [(heuristic(grid, start, goal), next(tie), 0, start, None)]
    expanded = 0
    while heap:
        _, _, g, n, p = heapq.heappop(heap)
        if n in closed:
            continue
        closed.add(n)
        parent[n] = p
        expanded += 1
        if n == goal:
            break
        for m, c in grid.neighbors(n):
            ng = g + c
            if ng < best_g.get(m, float("inf")):
                best_g[m] = ng
                heapq.heappush(heap, (ng + heuristic(grid, m, goal), next(tie), ng, m, n))
    return _result(grid, parent, start, goal, expanded, t0)


ALGORITHMS = {"BFS": bfs, "A*": astar}


def benchmark(fn, grid, start, goal, repeat=10):
    """Jalankan `repeat` kali; hasil run pertama dengan waktu rata-rata (detik)."""
    first = fn(grid, start, goal)
    times = [first["time"]] + [fn(grid, start, goal)["time"] for _ in range(repeat - 1)]
    first["time"] = sum(times) / len(times)
    return first
