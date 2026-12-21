"""Program utama: Robot Pemanen Kebun Melon (BFS + A* + Genetic Algorithm).

Jalankan:  python main.py                    (menu interaktif)
           python main.py --auto --algo BFS  (satu misi otomatis lalu selesai)
"""
import argparse
import os

import matplotlib.pyplot as plt

from agent import Environment, compute_priorities, format_table, load_config, names, plan_mission
from search import ALGORITHMS, benchmark
from visual import draw_map

OUT = "hasil"


def tampil_misi(env, plan, show, save):
    print("\n=== Prioritas melon (ambang tegas) ===")
    print(format_table(["Melon", "Matang(%)", "Kelas", "Prioritas"],
                       [[p["name"], p["ripeness"], p["kelas"], p["priority"]] for p in plan["priorities"]]))
    ga = plan["ga"]
    print(f"\nAlgoritma pencarian : {plan['algo']}")
    print("Urutan panen (GA)   :", " -> ".join(["Gudang"] + names(env, plan["order"]) + ["Gudang"]))
    print(f"Biaya tempuh        : {ga['travel']}   Penalti: {ga['penalty']:.1f}   J = {ga['J']:.1f}")
    print("\nPembanding tanpa GA (J lebih kecil = lebih baik):")
    for k, (j, tot, _) in plan["baselines"].items():
        print(f"  {k:<26} J = {j:.1f}  (tempuh {tot})")
    fig, ax = plt.subplots(figsize=(10, 7))
    draw_map(ax, env, plan["priorities"], plan["order"], plan["legs"],
             f"Rute panen - {plan['algo']} + GA (J={ga['J']:.1f})")
    fig.tight_layout()
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(save, dpi=140)
    print(f"Gambar disimpan di {save}")
    if show:
        plt.show()
    plt.close(fig)


def bandingkan(env):
    a = input("Titik asal (S=gudang atau nama melon, mis. M3): ").strip() or "S"
    b = input("Titik tujuan (mis. M7): ").strip() or "M7"
    try:
        s, g = env.point(a), env.point(b)
    except KeyError as e:
        print("Titik tidak dikenal:", e)
        return
    rows = []
    for name, fn in ALGORITHMS.items():
        r = benchmark(fn, env.grid, s, g, repeat=10)
        rows.append([name, r["steps"], r["cost"], r["expanded"], f"{r['time'] * 1000:.3f}"])
    print(format_table(["Algoritma", "Langkah", "Biaya", "Simpul diperiksa", "Waktu rata-rata 10x (ms)"], rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--algo", choices=list(ALGORITHMS), help="algoritma pencarian (bawaan: dari config.json)")
    ap.add_argument("--auto", action="store_true", help="jalankan satu misi lalu keluar")
    ap.add_argument("--no-show", action="store_true", help="jangan membuka jendela gambar")
    args = ap.parse_args()

    cfg = load_config(args.config)
    env, params, seed = Environment(cfg), cfg["ga"], cfg["ga"]["seed"]
    algo = args.algo or cfg.get("algoritma", "A*")
    if args.auto:
        tampil_misi(env, plan_mission(env, params, seed, algo), not args.no_show, f"{OUT}/misi.png")
        return

    while True:
        print(f"\n===== ROBOT PEMANEN KEBUN MELON (algoritma: {algo}) =====")
        print("1) Jalankan misi    2) Pilih algoritma (BFS / A*)    3) Ubah kematangan melon")
        print("4) Bandingkan BFS vs A* dua titik    5) Muat ulang config.json    0) Keluar")
        pilih = input("Pilihan: ").strip()
        if pilih == "1":
            seed = int(input(f"Seed GA [Enter = {seed}]: ") or seed)
            tampil_misi(env, plan_mission(env, params, seed, algo), True, f"{OUT}/misi.png")
        elif pilih == "2":
            x = input(f"Pilih {list(ALGORITHMS)}: ").strip()
            match = [k for k in ALGORITHMS if k.lower() == x.lower()]
            algo = match[0] if match else algo
        elif pilih == "3":
            for p in compute_priorities(env):
                print(f"  {p['name']:<4} kematangan={p['ripeness']:<3} kelas={p['kelas']:<7} prioritas={p['priority']}")
            nm = input("Nama melon (mis. M3): ").strip().upper()
            try:
                val = float(input("Kematangan baru (0-100): "))
                next(g for g in env.goals if g["name"].upper() == nm)["ripeness"] = min(max(val, 0), 100)
            except (ValueError, StopIteration):
                print("Masukan tidak valid.")
        elif pilih == "4":
            bandingkan(env)
        elif pilih == "5":
            cfg = load_config(args.config)
            env, params = Environment(cfg), cfg["ga"]
            print("Konfigurasi dimuat ulang.")
        elif pilih == "0":
            break


if __name__ == "__main__":
    main()
