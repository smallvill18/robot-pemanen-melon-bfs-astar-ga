# Robot Pemanen Kebun Melon — BFS + A* + Genetic Algorithm

Tugas Besar Praktikum Kecerdasan Buatan, Program Studi Teknik Komputer, Telkom University Surabaya.

| | |
|---|---|
| Nama | Rhyan Elmanda |
| NIM | 101102400002 |
| Kelas | CE-07-02 |
| Modul | Breadth First Search (BFS), A*, dan Genetic Algorithm (GA) |

## Ringkasan

Robot berangkat dari gudang, memanen **10 melon** di kebun **15 × 15 petak**, lalu kembali ke gudang.
Kebun punya jalan mulus (biaya 1), lumpur (biaya 3), genangan (biaya 5), dan pagar/parit yang tidak bisa dilewati.
Melon yang lebih matang diberi prioritas lebih tinggi lewat **ambang tegas** (tanpa fuzzy).

```
config.json ──> BFS atau A* (jalur & biaya antar titik) ──> prioritas ambang tegas ──> GA (urutan panen) ──> rute + visualisasi
```

- **BFS** dan **A\*** (`search.py`, ditulis sendiri) mencari jalur antar semua titik dan melaporkan langkah, biaya, simpul diperiksa, dan waktu. Pengguna memilih salah satunya, dan pilihan itu menentukan matriks biaya yang dioptimasi GA.
- **Heuristik A\***: jarak Manhattan × biaya langkah terkecil. *Admissible* karena tiap langkah mengurangi jarak Manhattan paling banyak 1 dan biayanya minimal biaya terkecil.
- **Prioritas** (`agent.py`): kematangan ≥ 70 → tinggi (100), 40–69 → sedang (50), < 40 → rendah (10).
- **GA** (`ga.py`) mencari urutan panen dengan biaya
  `J = total biaya tempuh + α × Σ (prioritas_i / 100 × waktu tiba_i)`; kromosom permutasi,
  seleksi turnamen, Order Crossover (OX), mutasi swap/inversi, dan elitism.

## Tampilan

![Rute panen](hasil/misi.png)

Dua kondisi kematangan berbeda menghasilkan urutan panen berbeda:

![Dua kondisi](hasil/dua_kondisi.png)

Kurva konvergensi GA (rata-rata 5 seed):

![Konvergensi GA](hasil/konvergensi_ga.png)

## Cara menjalankan

Butuh Python 3.9+.

```bash
git clone https://github.com/<username-kamu>/robot-pemanen-melon-bfs-astar-ga.git
cd robot-pemanen-melon-bfs-astar-ga
pip install -r requirements.txt

python main.py                      # menu interaktif
python main.py --auto --algo BFS    # satu misi otomatis dengan BFS (bawaan: A*)
python experiments.py               # semua eksperimen -> folder hasil/
python verify_networkx.py           # verifikasi BFS dan A* dengan NetworkX (opsional)
```

Menu `main.py`: (1) jalankan misi, (2) pilih algoritma BFS / A*, (3) ubah kematangan melon,
(4) bandingkan BFS vs A* antar dua titik, (5) muat ulang `config.json`.

## Struktur proyek

| Berkas | Isi |
|---|---|
| `config.json` | Peta, biaya medan, gudang, melon + kematangan, algoritma bawaan, ambang prioritas, parameter GA |
| `search.py` | Grid, BFS, A*, heuristik, dan benchmark waktu |
| `ga.py` | Fungsi biaya, seleksi, OX, mutasi, elitism, brute force |
| `agent.py` | Lingkungan, prioritas, matriks biaya, perencanaan misi |
| `visual.py` | Visualisasi Matplotlib |
| `main.py` | Program utama |
| `experiments.py` | Eksperimen BFS vs A*, GA, dan perbandingan dengan brute force |
| `verify_networkx.py` | Pemeriksaan BFS dan A* terhadap NetworkX |
| `hasil/` | Gambar dan ringkasan hasil eksperimen |

## Mengubah peta atau parameter

Edit `config.json` tanpa menyentuh kode: `grid` (`.` mulus, `m` lumpur, `w` genangan, `#` rintangan), `start`, `goals`
(posisi + kematangan), `algoritma`, `prioritas` (ambang), dan `ga` (populasi, generasi, peluang crossover/mutasi, elitism, α, seed).

## Hasil ringkas

Semua angka dihasilkan oleh `python experiments.py` (lihat `hasil/ringkasan_eksperimen.md`). Waktu eksekusi bergantung pada komputer.

- **BFS vs A\***: pada enam pasangan uji, A* selalu berbiaya terkecil (total 108 vs 200 untuk BFS) dan hanya memeriksa sekitar 30% simpul BFS. Langkah BFS dan biaya A* cocok dengan NetworkX pada 110 pasangan titik.
- **Pengaruh pada sistem**: dengan seed GA yang sama, A* menghasilkan J = 263,1 (tempuh 68) dan BFS J = 352,3 (tempuh 116).
- **GA vs brute force** (8 tujuan, 8! = 40.320): GA menemukan optimum (J = 221,5) pada 5 dari 5 seed.

## Keterbatasan

- BFS tidak memperhitungkan biaya petak sehingga tidak menjamin biaya minimum pada peta berbobot; A* mengatasinya.
- GA bersifat acak dan tidak menjamin optimum; hasilnya bergantung pada parameter. Pada 8 tujuan brute force masih lebih cepat daripada GA.
- Prioritas memakai ambang tegas, sehingga melon dengan kematangan 69 dan 70 diperlakukan sangat berbeda.

## Pustaka

Python, [Matplotlib](https://matplotlib.org/), dan [NetworkX](https://networkx.org/) (hanya untuk verifikasi).

## Pernyataan bantuan AI

Struktur program, draf kode, dan draf dokumentasi disusun dengan bantuan Claude (Anthropic). Kode dijalankan dan diperiksa oleh penulis.

## Video demo

[isi tautan video di sini]
