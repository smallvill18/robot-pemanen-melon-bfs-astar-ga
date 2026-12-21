# Ringkasan Eksperimen

## 1. Pencarian jalur: BFS vs A* (rata-rata waktu 10 eksekusi)

| Pasangan | Algoritma | Langkah | Biaya | Simpul diperiksa | Waktu (ms) |
|---|---|---|---|---|---|
| S->M7 | BFS | 23 | 31 | 180 | 0.398 |
| S->M7 | A* | 23 | 23 | 72 | 0.295 |
| S->M5 | BFS | 13 | 29 | 81 | 0.173 |
| S->M5 | A* | 13 | 13 | 22 | 0.085 |
| M1->M9 | BFS | 18 | 34 | 187 | 0.413 |
| M1->M9 | A* | 18 | 20 | 67 | 0.286 |
| M3->M8 | BFS | 17 | 43 | 190 | 0.410 |
| M3->M8 | A* | 17 | 17 | 49 | 0.203 |
| M5->M6 | BFS | 12 | 18 | 160 | 0.364 |
| M5->M6 | A* | 12 | 14 | 34 | 0.138 |
| M2->M8 | BFS | 21 | 45 | 190 | 0.413 |
| M2->M8 | A* | 21 | 21 | 56 | 0.228 |

Kasus BFS berbiaya lebih besar dari A*:
- S->M7: BFS biaya 31 (23 langkah) vs A* biaya 23 (23 langkah)
- S->M5: BFS biaya 29 (13 langkah) vs A* biaya 13 (13 langkah)
- M1->M9: BFS biaya 34 (18 langkah) vs A* biaya 20 (18 langkah)
- M3->M8: BFS biaya 43 (17 langkah) vs A* biaya 17 (17 langkah)
- M5->M6: BFS biaya 18 (12 langkah) vs A* biaya 14 (12 langkah)
- M2->M8: BFS biaya 45 (21 langkah) vs A* biaya 21 (21 langkah)

## 2. Pengaruh pilihan algoritma pencarian pada hasil akhir (GA, seed tetap)

| Algoritma | Urutan GA | Tempuh | J (GA) | J terdekat dulu | J prioritas dulu |
|---|---|---|---|---|---|
| BFS | M1 M3 M10 M7 M5 M4 M2 M6 M9 M8 | 116 | 352.3 | 370.3 | 552.3 |
| A* | M1 M3 M2 M6 M10 M7 M9 M8 M5 M4 | 68 | 263.1 | 269.5 | 354.9 |

## 3. Prioritas ambang tegas dan pengaruhnya pada urutan (A* + GA, seed tetap)

- Kondisi A (kematangan asli): M1 -> M3 -> M2 -> M6 -> M10 -> M7 -> M9 -> M8 -> M5 -> M4  (tempuh 68, J=263.1; terdekat dulu J=269.5; prioritas tertinggi dulu J=354.9)
- Kondisi B (M4 jadi 100, M5 jadi 10): M1 -> M4 -> M3 -> M2 -> M6 -> M10 -> M7 -> M9 -> M8 -> M5  (tempuh 72, J=241.1; terdekat dulu J=260.7; prioritas tertinggi dulu J=311.7)

## 4. Genetic Algorithm (matriks biaya A*, 4 kombinasi parameter x 5 seed)

| Kombinasi | J terbaik | J rata-rata | Simpangan baku |
|---|---|---|---|
| K1 pop10,gen30,pm0.05 | 322.1 | 356.9 | 45.09 |
| K2 pop30,gen60,pm0.1 | 269.5 | 286.9 | 17.50 |
| K3 pop150,gen300,pm0.4 | 263.1 | 264.4 | 2.86 |
| K4 pop150,gen300,pm0.4,tanpa elitism | 263.1 | 263.1 | 0.00 |

## 5. GA vs Brute Force (8 tujuan pertama, matriks biaya A*)

| Metode | J | Urutan | Waktu (s) |
|---|---|---|---|
| Brute force (8! = 40320) | 221.5 | M1 M3 M2 M6 M7 M4 M5 M8 | 0.05 |
| GA terbaik (5 seed) | 221.5 | M1 M3 M2 M6 M7 M4 M5 M8 | 0.506 (rata-rata) |
| GA rata-rata | 221.5 | - | - |

GA menemukan optimum brute force pada 5 dari 5 seed.
