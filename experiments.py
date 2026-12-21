"""Menjalankan seluruh eksperimen dan menyimpan hasil ke folder hasil/.

Jalankan:  python experiments.py
"""
import copy
import os
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from agent import Environment, compute_priorities, cost_matrix, format_table, load_config, names, plan_mission
from ga import brute_force, run_ga
from search import ALGORITHMS, benchmark
from visual import draw_map, plot_convergence


OUT = "hasil"
os.makedirs(OUT, exist_ok=True)
cfg = load_config()
env = Environment(cfg)
report = []


def emit(text=""):
    print(text)
    report.append(text)


def exp_search():
    emit("## 1. Pencarian jalur: BFS vs A* (rata-rata waktu 10 eksekusi)\n")
    pairs = [("S", "M7"), ("S", "M5"), ("M1", "M9"), ("M3", "M8"), ("M5", "M6"), ("M2", "M8")]
    rows, worse = [], []
    for a, b in pairs:
        s, g = env.point(a), env.point(b)
        res = {n: benchmark(fn, env.grid, s, g, 10) for n, fn in ALGORITHMS.items()}
        for n, r in res.items():
            rows.append([f"{a}->{b}", n, r["steps"], r["cost"], r["expanded"], f"{r['time'] * 1000:.3f}"])
        if res["BFS"]["cost"] > res["A*"]["cost"]:
            worse.append((a, b, res["BFS"]["cost"], res["A*"]["cost"], res["BFS"]["steps"], res["A*"]["steps"]))
    emit(format_table(["Pasangan", "Algoritma", "Langkah", "Biaya", "Simpul diperiksa", "Waktu (ms)"], rows))
    emit("\nKasus BFS berbiaya lebih besar dari A*:")
    for a, b, cb, ca, sb, sa in worse:
        emit(f"- {a}->{b}: BFS biaya {cb} ({sb} langkah) vs A* biaya {ca} ({sa} langkah)")
    emit("")


def exp_algo_effect():
    emit("## 2. Pengaruh pilihan algoritma pencarian pada hasil akhir (GA, seed tetap)\n")
    rows = []
    for algo in ALGORITHMS:
        p = plan_mission(env, cfg["ga"], cfg["ga"]["seed"], algo)
        rows.append([algo, " ".join(names(env, p["order"])), p["ga"]["travel"], f"{p['ga']['J']:.1f}",
                     f"{p['baselines']['Tujuan terdekat dulu'][0]:.1f}", f"{p['baselines']['Prioritas tertinggi dulu'][0]:.1f}"])
    emit(format_table(["Algoritma", "Urutan GA", "Tempuh", "J (GA)", "J terdekat dulu", "J prioritas dulu"], rows))
    emit("")


def exp_prioritas():
    emit("## 3. Prioritas ambang tegas dan pengaruhnya pada urutan (A* + GA, seed tetap)\n")
    plans = {}
    for label, mod in [("A (kematangan asli)", {}), ("B (M4 jadi 100, M5 jadi 10)", {"M4": 100, "M5": 10})]:
        e = Environment(cfg)
        for g in e.goals:
            if g["name"] in mod:
                g["ripeness"] = mod[g["name"]]
        p = plan_mission(e, cfg["ga"], cfg["ga"]["seed"], "A*")
        plans[label] = (e, p)
        emit(f"- Kondisi {label}: " + " -> ".join(names(e, p["order"])) +
             f"  (tempuh {p['ga']['travel']}, J={p['ga']['J']:.1f}; terdekat dulu J={p['baselines']['Tujuan terdekat dulu'][0]:.1f}; "
             f"prioritas tertinggi dulu J={p['baselines']['Prioritas tertinggi dulu'][0]:.1f})")
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    for ax, (label, (e, p)) in zip(axes, plans.items()):
        draw_map(ax, e, p["priorities"], p["order"], p["legs"], f"Kondisi {label}")
        ax.get_legend().remove()
    fig.tight_layout()
    fig.savefig(f"{OUT}/dua_kondisi.png", dpi=130)
    plt.close(fig)
    emit("")


def exp_ga():
    emit("## 4. Genetic Algorithm (matriks biaya A*, 4 kombinasi parameter x 5 seed)\n")
    prio = {p["id"]: p["priority"] for p in compute_priorities(env)}
    M, _ = cost_matrix(env, "A*")
    base = cfg["ga"]
    combos = {
        "K1 pop10,gen30,pm0.05": dict(base, pop=10, generations=30, pm=0.05),
        "K2 pop30,gen60,pm0.1": dict(base, pop=30, generations=60, pm=0.1),
        "K3 pop150,gen300,pm0.4": dict(base),
        "K4 pop150,gen300,pm0.4,tanpa elitism": dict(base, elitism=0),
    }
    seeds = [1, 2, 3, 4, 5]
    rows, curves = [], {}
    for label, prm in combos.items():
        runs = [run_ga(M, prio, prm, s) for s in seeds]
        js = [r["J"] for r in runs]
        rows.append([label, f"{min(js):.1f}", f"{statistics.mean(js):.1f}", f"{statistics.stdev(js):.2f}"])
        L = min(len(r["history"]) for r in runs)
        curves[label] = [statistics.mean(r["history"][i] for r in runs) for i in range(L)]
    emit(format_table(["Kombinasi", "J terbaik", "J rata-rata", "Simpangan baku"], rows))
    plot_convergence(curves, f"{OUT}/konvergensi_ga.png")

    emit("\n## 5. GA vs Brute Force (8 tujuan pertama, matriks biaya A*)\n")
    cfg8 = copy.deepcopy(cfg)
    cfg8["goals"] = cfg["goals"][:8]
    env8 = Environment(cfg8)
    prio8 = {p["id"]: p["priority"] for p in compute_priorities(env8)}
    M8, _ = cost_matrix(env8, "A*")
    t0 = time.perf_counter()
    bf = brute_force(M8, prio8, base["alpha"])
    t_bf = time.perf_counter() - t0
    gas, tg = [], []
    for s in seeds:
        t0 = time.perf_counter()
        gas.append(run_ga(M8, prio8, base, s))
        tg.append(time.perf_counter() - t0)
    js = [r["J"] for r in gas]
    hit = sum(1 for j in js if abs(j - bf["J"]) < 1e-9)
    emit(format_table(["Metode", "J", "Urutan", "Waktu (s)"], [
        ["Brute force (8! = 40320)", f"{bf['J']:.1f}", " ".join(names(env8, bf["order"])), f"{t_bf:.2f}"],
        ["GA terbaik (5 seed)", f"{min(js):.1f}", " ".join(names(env8, min(gas, key=lambda r: r['J'])['order'])),
         f"{statistics.mean(tg):.3f} (rata-rata)"],
        ["GA rata-rata", f"{statistics.mean(js):.1f}", "-", "-"],
    ]))
    emit(f"\nGA menemukan optimum brute force pada {hit} dari {len(seeds)} seed.\n")


if __name__ == "__main__":
    exp_search()
    exp_algo_effect()
    exp_prioritas()
    exp_ga()
    with open(f"{OUT}/ringkasan_eksperimen.md", "w", encoding="utf-8") as f:
        f.write("# Ringkasan Eksperimen\n\n" + "\n".join(report))
    print(f"\nSemua hasil disimpan di folder {OUT}/")
