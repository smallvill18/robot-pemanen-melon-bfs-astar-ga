"""Genetic Algorithm untuk mengoptimasi urutan panen.

Kromosom : permutasi indeks tujuan 1..n (0 = gudang/titik awal)
Biaya J  : J = total_biaya_tempuh + alpha * sum( prioritas_i/100 * waktu_tiba_i )
           (semakin kecil semakin baik; fitness = -J). Melon berprioritas tinggi
           yang dipanen terlambat dikenai penalti, hasil fuzzy ikut menentukan J.
Operator : seleksi turnamen, Order Crossover (OX, selalu permutasi valid),
           mutasi swap/inversi, dan elitism.
"""
import itertools
import random


def route_cost(order, M, prio, alpha, return_home=True):
    """Kembalikan (J, total_tempuh, penalti)."""
    t, cur, penalty = 0, 0, 0.0
    for g in order:
        t += M[cur][g]
        penalty += prio[g] / 100.0 * t
        cur = g
    total = t + (M[cur][0] if return_home else 0)
    return total + alpha * penalty, total, penalty


def ox(p1, p2, rng):
    n = len(p1)
    a, b = sorted(rng.sample(range(n), 2))
    child = [None] * n
    child[a:b + 1] = p1[a:b + 1]
    seg = set(p1[a:b + 1])
    fill = iter(g for g in p2 if g not in seg)
    for i in range(n):
        if child[i] is None:
            child[i] = next(fill)
    return child


def mutate(ind, rng):
    ind = ind[:]
    i, j = sorted(rng.sample(range(len(ind)), 2))
    if rng.random() < 0.5:
        ind[i], ind[j] = ind[j], ind[i]            # swap
    else:
        ind[i:j + 1] = reversed(ind[i:j + 1])      # inversi
    return ind


def run_ga(M, prio, params, seed):
    rng = random.Random(seed)
    n = len(M) - 1
    genes = list(range(1, n + 1))
    alpha = params["alpha"]

    def cost(ind):
        return route_cost(ind, M, prio, alpha)[0]

    pop = [rng.sample(genes, n) for _ in range(params["pop"])]
    best_j, best_ind = float("inf"), None
    history = []
    for _ in range(params["generations"] + 1):
        scores = [cost(i) for i in pop]
        ranked = sorted(range(len(pop)), key=lambda i: scores[i])
        if scores[ranked[0]] < best_j:
            best_j, best_ind = scores[ranked[0]], pop[ranked[0]][:]
        history.append(scores[ranked[0]])
        if len(history) > params["generations"]:
            break
        new = [pop[i][:] for i in ranked[:params["elitism"]]]          # elitism

        def pick():
            idx = min(rng.sample(range(len(pop)), params["tournament"]), key=lambda i: scores[i])
            return pop[idx]

        while len(new) < params["pop"]:
            p1, p2 = pick(), pick()
            child = ox(p1, p2, rng) if rng.random() < params["pc"] else p1[:]
            if rng.random() < params["pm"]:
                child = mutate(child, rng)
            new.append(child)
        pop = new
    j, total, penalty = route_cost(best_ind, M, prio, alpha)
    return {"order": best_ind, "J": j, "travel": total, "penalty": penalty, "history": history}


def brute_force(M, prio, alpha):
    n = len(M) - 1
    best = (float("inf"), None)
    for perm in itertools.permutations(range(1, n + 1)):
        j = route_cost(perm, M, prio, alpha)[0]
        if j < best[0]:
            best = (j, perm)
    j, total, penalty = route_cost(best[1], M, prio, alpha)
    return {"order": list(best[1]), "J": j, "travel": total, "penalty": penalty}
