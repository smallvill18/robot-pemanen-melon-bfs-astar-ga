"""Integrasi sistem: BFS/A* (matriks biaya) -> prioritas ambang tegas -> GA (urutan panen) -> rute."""
import json

from ga import route_cost, run_ga
from search import ALGORITHMS, Grid


def load_config(path="config.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def format_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


class Environment:
    def __init__(self, cfg):
        self.cfg = cfg
        self.grid = Grid(cfg["grid"], cfg["costs"])
        self.start = tuple(cfg["start"])
        self.goals = [{"name": g["name"], "pos": tuple(g["pos"]), "ripeness": g["ripeness"]}
                      for g in cfg["goals"]]
        self._validate()

    def _validate(self):
        g = self.grid
        if any(len(row) != g.w for row in g.rows):
            raise ValueError("Semua baris peta harus sama panjang")
        if g.h < 15 or g.w < 15:
            raise ValueError("Peta minimal 15 x 15")
        if len(set(g.costs.values())) < 3:
            raise ValueError("Minimal tiga tingkat biaya")
        if len(self.goals) < 8:
            raise ValueError("Minimal 8 tujuan")
        for name, pos in [("START", self.start)] + [(x["name"], x["pos"]) for x in self.goals]:
            if not g.passable(*pos):
                raise ValueError(f"{name} berada pada rintangan / di luar peta: {pos}")

    def point(self, name):
        if name.upper() == "S":
            return self.start
        for g in self.goals:
            if g["name"].upper() == name.upper():
                return g["pos"]
        raise KeyError(name)


def compute_priorities(env):
    """Prioritas dengan ambang tegas (crisp) dari tingkat kematangan."""
    th = env.cfg["prioritas"]
    rows = []
    for i, g in enumerate(env.goals, start=1):
        r = g["ripeness"]
        kelas = "tinggi" if r >= th["tinggi_min"] else "sedang" if r >= th["sedang_min"] else "rendah"
        rows.append({"id": i, "name": g["name"], "pos": g["pos"], "ripeness": r,
                     "kelas": kelas, "priority": th["nilai"][kelas]})
    return rows


def cost_matrix(env, algo="A*"):
    """Matriks biaya & jalur antar semua titik (0 = gudang, 1..n = melon) memakai algoritma terpilih."""
    fn = ALGORITHMS[algo]
    nodes = [env.start] + [g["pos"] for g in env.goals]
    n = len(nodes)
    M = [[0] * n for _ in range(n)]
    P = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                r = fn(env.grid, nodes[i], nodes[j])
                if r["path"] is None:
                    raise ValueError(f"Tujuan {j} tidak terjangkau dari titik {i}")
                M[i][j], P[i][j] = r["cost"], r["path"]
    return M, P


def plan_mission(env, ga_params, seed, algo="A*"):
    pri = compute_priorities(env)
    prio = {p["id"]: p["priority"] for p in pri}
    M, P = cost_matrix(env, algo)
    alpha = ga_params["alpha"]
    res = run_ga(M, prio, ga_params, seed)
    order = res["order"]
    seq = [0] + order + [0]
    legs = [P[a][b] for a, b in zip(seq, seq[1:])]

    by_prio = sorted(prio, key=lambda k: -prio[k])           # pembanding tanpa GA
    nn, cur, left = [], 0, set(prio)
    while left:
        cur = min(left, key=lambda k: M[cur][k])
        nn.append(cur)
        left.remove(cur)
    baselines = {"Prioritas tertinggi dulu": route_cost(by_prio, M, prio, alpha),
                 "Tujuan terdekat dulu": route_cost(nn, M, prio, alpha)}
    return {"priorities": pri, "order": order, "legs": legs, "ga": res, "baselines": baselines, "M": M, "algo": algo}


def names(env, order):
    return [env.goals[i - 1]["name"] for i in order]
