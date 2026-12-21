"""Visualisasi dengan Matplotlib."""
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

TERRAIN = {".": ("#efe3c2", "Jalan mulus"), "m": ("#9c6b3f", "Berlumpur"),
           "w": ("#6aa9d8", "Genangan/berbahaya"), "#": ("#3d3d3d", "Rintangan")}


def draw_map(ax, env, priorities=None, order=None, legs=None, title=""):
    g = env.grid
    chars = list(TERRAIN)
    idx = {c: i for i, c in enumerate(chars)}
    data = [[idx.get(ch, len(chars) - 1) for ch in row] for row in g.rows]
    ax.imshow(data, cmap=ListedColormap([TERRAIN[c][0] for c in chars]), vmin=0, vmax=len(chars) - 1)
    ax.set_xticks(range(g.w))
    ax.set_yticks(range(g.h))
    ax.set_xticks([x - .5 for x in range(g.w + 1)], minor=True)
    ax.set_yticks([y - .5 for y in range(g.h + 1)], minor=True)
    ax.grid(which="minor", color="black", linewidth=.25)
    ax.tick_params(which="minor", length=0, labelsize=7)
    ax.tick_params(labelsize=7)

    cmap = plt.get_cmap("tab10")
    for k, leg in enumerate(legs or []):
        ax.plot([c for _, c in leg], [r for r, _ in leg], color=cmap(k % 10), lw=2.2, alpha=.85, zorder=3)

    pr = {p["id"]: p for p in (priorities or [])}
    rank = {gid: k + 1 for k, gid in enumerate(order or [])}
    for i, goal in enumerate(env.goals, start=1):
        r, c = goal["pos"]
        face = plt.get_cmap("RdYlGn")(pr[i]["priority"] / 100) if i in pr else "white"
        ax.scatter(c, r, s=330, marker="o", facecolor=face, edgecolor="black", zorder=4)
        label = goal["name"] + (f"\n{pr[i]['priority']:.0f}" if i in pr else "")
        ax.text(c, r, label, ha="center", va="center", fontsize=6, zorder=5, fontweight="bold")
        if i in rank:
            ax.text(c + .45, r - .45, str(rank[i]), fontsize=8, color="white", zorder=6,
                    bbox=dict(boxstyle="circle,pad=.15", fc="navy", ec="none"))
    sr, sc = env.start
    ax.scatter(sc, sr, s=420, marker="*", facecolor="gold", edgecolor="black", zorder=5)
    ax.text(sc + .5, sr + .1, "Gudang", fontsize=7, zorder=6)

    handles = [Patch(fc=TERRAIN[c][0], ec="k", label=TERRAIN[c][1] + (f" ({g.costs[c]})" if c in g.costs else ""))
               for c in chars]
    handles.append(Line2D([], [], marker="*", color="gold", mec="k", ls="", ms=12, label="Gudang (awal/akhir)"))
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=7)
    ax.set_title(title, fontsize=10)


def plot_convergence(curves, path, title="Kurva konvergensi GA (rata-rata 5 seed)"):
    fig, ax = plt.subplots(figsize=(7, 4))
    for label, ys in curves.items():
        ax.plot(range(len(ys)), ys, lw=1.8, label=label)
    ax.set_xlabel("Generasi")
    ax.set_ylabel("Biaya terbaik J (lebih kecil lebih baik)")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
