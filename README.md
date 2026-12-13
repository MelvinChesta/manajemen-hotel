# manajemen-hotel
# Sistem Manajemen Reservasi Hotel

Aplikasi berbasis terminal (CLI) untuk mengelola kamar, tamu, reservasi, antrean check-in, check-out, pembayaran, dan peta area hotel. Setiap fitur dibangun di atas implementasi struktur data sendiri (Array Dinamis, BST, Hash Table, Linked List, Stack, Queue, dan Graph), sehingga proyek ini juga berfungsi sebagai demonstrasi struktur data.

## Daftar Isi

1. [Fitur](#fitur)
2. [Struktur Data yang Dipakai](#struktur-data-yang-dipakai)
3. [Struktur Folder](#struktur-folder)
4. [Petunjuk Inisialisasi](#petunjuk-inisialisasi)
5. [Petunjuk Penggunaan](#petunjuk-penggunaan)
6. [Aturan dan Alur Status](#aturan-dan-alur-status)
7. [Pengujian dan Benchmark](#pengujian-dan-benchmark)
8. [Pemecahan Masalah](#pemecahan-masalah)

---

## Fitur

| Menu | Fitur |
|---|---|
| 1 | Kelola kamar: tambah, cari, hapus, ubah status (tersedia/perawatan), tampilkan semua, cek ketersediaan per tanggal |
| 2 | Kelola tamu: tambah, cari, hapus, tampilkan semua, lihat riwayat aktivitas |
| 3 | Reservasi: buat, tampilkan (filter), cari, ubah tanggal, batalkan, undo pembatalan |
| 4 | Antrean check-in (FIFO) dan check-out beserta pembuatan tagihan otomatis |
| 5 | Peta area hotel: tampilkan peta, telusuri dengan BFS atau DFS, tambah jalur |
| 6 | Transaksi dan pembayaran (tunai, transfer, kartu) |
| 7 | Demo collision dan resize pada Hash Table |
| 8 | Tambah data simulasi (100 tamu, 40 kamar, 120 reservasi) |
| 9 | Ringkasan kondisi sistem |

## Struktur Data yang Dipakai

| Kebutuhan | Struktur data | File |
|---|---|---|
| Daftar kamar, reservasi, dan transaksi | Array Dinamis | `struktur_data/dynamic_array.py` |
| Pencarian kamar dan reservasi berdasarkan ID | Binary Search Tree (BST) | `struktur_data/bst.py` |
| Data tamu | Hash Table (separate chaining) | `struktur_data/hash_table.py` |
| Undo pembatalan reservasi | Stack (LIFO) | `struktur_data/stack.py` |
| Antrean check-in | Queue (FIFO) | `struktur_data/queue.py` |
| Riwayat aktivitas tamu | Linked List | `struktur_data/linked_list.py` |
| Peta area hotel (BFS dan DFS) | Graph (adjacency list) | `struktur_data/graph.py` |

## Struktur Folder

```
sistem_manajemen_reservasi_hotel_selesai/
├── README.md                     # dokumen ini
├── .vscode/
│   └── settings.json             # pengaturan VS Code (folder proyek: hotel_reservasi)
└── hotel_reservasi/
    ├── main.py                   # titik masuk program: menu CLI (lapisan tampilan)
    ├── hotel_system.py           # logika aplikasi: semua aturan bisnis (tanpa print/input)
    ├── models.py                 # model data: Reservasi, Kamar, Transaksi, Area,
    │                             #   AntrianCheckin, ManajemenAntrean
    ├── utils.py                  # fungsi bantu: parse_tanggal()
    ├── data_simulasi.py          # generator data contoh (seed tetap = 2026)
    ├── pengujian.py              # 66 skenario uji otomatis, hasil ke .md dan .csv
    ├── benchmark.py              # pengukuran waktu operasi struktur data
    └── struktur_data/
        ├── __init__.py
        ├── dynamic_array.py      # Array Dinamis
        ├── bst.py                # Binary Search Tree
        ├── hash_table.py         # Hash Table + class Tamu + menu demo collision
        ├── linked_list.py        # Linked List (dan class Simpul)
        ├── queue.py              # Queue
        ├── stack.py              # Stack
        └── graph.py              # Graph + BFS/DFS + peta hotel bawaan
```

File berikut **dibuat otomatis** saat Anda menjalankan pengujian atau benchmark, dan tidak perlu ada di awal:

```
hotel_reservasi/
├── hasil_pengujian.md            # dari pengujian.py
├── hasil_pengujian.csv           # dari pengujian.py
├── benchmark_hasil.csv           # dari benchmark.py
├── benchmark_grafik.png          # dari benchmark.py (butuh matplotlib)
└── analisis_benchmark.md         # dari benchmark.py
```

### Pembagian lapisan

```
main.py  ──►  hotel_system.py  ──►  models.py + struktur_data/*
(tampilan)    (aturan bisnis)       (data dan struktur data)
```

- `main.py` hanya membaca input, memvalidasi bentuknya, memanggil `hotel_system.py`, lalu mencetak hasil.
- `hotel_system.py` tidak punya `print()` maupun `input()`. Fungsinya mengembalikan objek `Hasil` (`ok`, `pesan`, `data`) sehingga bisa diuji tanpa menu.

---

## Petunjuk Inisialisasi

### 1. Prasyarat

| Kebutuhan | Keterangan |
|---|---|
| Python | Versi 3.8 atau lebih baru (diuji di Python 3.12, dikembangkan di Python 3.13) |
| Pustaka pihak ketiga | **Tidak ada** untuk menjalankan program dan pengujian |
| `matplotlib` | Opsional, hanya untuk membuat grafik pada `benchmark.py` |
| Sistem operasi | Windows, macOS, atau Linux |

Cek versi Python Anda:

```bash
python --version
```

Pada beberapa sistem perintahnya `python3 --version` (macOS/Linux) atau `py --version` (Windows).

### 2. Siapkan folder proyek

Ekstrak arsip `.rar` ke folder pilihan Anda. Pastikan susunannya sesuai bagian [Struktur Folder](#struktur-folder), terutama folder `hotel_reservasi` yang berisi `main.py` dan subfolder `struktur_data`.

### 3. (Opsional) Buat virtual environment

Langkah ini tidak wajib karena program tidak memakai pustaka luar, tetapi dianjurkan agar lingkungan tetap bersih.

```bash
cd sistem_manajemen_reservasi_hotel_selesai

# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. (Opsional) Pasang matplotlib untuk grafik benchmark

```bash
python -m pip install matplotlib
```

### 5. Masuk ke folder program

**Semua perintah harus dijalankan dari dalam folder `hotel_reservasi`.** Program memakai impor relatif terhadap folder ini, sehingga menjalankannya dari folder lain akan menimbulkan `ModuleNotFoundError`.

```bash
cd hotel_reservasi
```

### 6. Jalankan program

```bash
python main.py
```

Jika berhasil, tampil banner dan data contoh sudah terisi:

```
==================================================
   SISTEM MANAJEMEN RESERVASI HOTEL
==================================================
Data contoh siap digunakan: 40 kamar (1 terisi), 100 tamu, dan 120 reservasi.
Perubahan bisa dilakukan lewat menu seperti biasa.
```

> Data contoh dibuat otomatis setiap kali program dimulai. Semua data **hanya tersimpan di memori**, sehingga akan hilang saat program ditutup.

---

## Petunjuk Penggunaan

### Cara memilih menu

Ketik **angka** menu lalu tekan Enter. Ketik `0` untuk kembali ke menu sebelumnya, atau untuk keluar dari program di menu utama. `Ctrl+C` menghentikan program kapan saja.

Menu utama:

```
1. Kelola Kamar
2. Kelola Tamu
3. Reservasi
4. Antrean Check-in & Check-out
5. Peta Area Hotel
6. Transaksi & Pembayaran
7. Demo Collision Hash Table
8. Tambah Data Simulasi
9. Ringkasan Sistem
0. Keluar
```

### Aturan pengisian input

| Isian | Aturan | Contoh |
|---|---|---|
| ID kamar | Diawali huruf `K` lalu angka. Huruf besar/kecil bebas | `K101`, `k501` |
| ID tamu | Bebas, tidak boleh kosong. Huruf besar/kecil bebas | `T101` |
| Harga kamar | Bilangan bulat lebih dari 0 | `500000` |
| No. HP | 8 sampai 15 digit angka, boleh diawali `+` | `081234567890`, `+628123456789` |
| Email | Harus memuat `@` dan titik pada domain | `nama@contoh.com` |
| Tanggal | Format `YYYY-MM-DD`, harus tanggal yang ada di kalender | `2026-12-25` |
| Pilihan teks | Huruf besar/kecil tidak berpengaruh | `TUNAI`, `tunai` |

Jika input salah, program menjelaskan kesalahannya dan menanyakan ulang.

### Contoh alur lengkap: dari reservasi sampai pembayaran

Contoh berikut memakai data baru (`T101`, `K501`) agar tidak bentrok dengan data simulasi (tamu `T001` sampai `T100`, kamar `K101` sampai `K410`).

**Langkah 1. Tambah kamar baru** (Menu 1, Tambah kamar)

```
ID kamar       : K501
Tipe kamar     : Deluxe
Harga per malam: 500000
  [OK] Kamar K501 (Deluxe) berhasil ditambahkan.
```

**Langkah 2. Daftarkan tamu** (Menu 2, Tambah tamu)

```
ID tamu: T101
Nama   : Tamu Baru
No. HP : 081234567890
Email  : baru@contoh.com
  [OK] Tamu T101 (Tamu Baru) berhasil ditambahkan.
```

**Langkah 3. Buat reservasi** (Menu 3, Buat reservasi)

Masukkan ID tamu, tanggal check-in, dan tanggal check-out. Program menampilkan kamar yang tersedia, lalu Anda memilih ID kamar.

```
ID tamu: T101
Tanggal check-in  (YYYY-MM-DD): 2026-12-20
Tanggal check-out (YYYY-MM-DD): 2026-12-22
Pilih ID kamar: K501
  [OK] Reservasi R00121 berhasil dibuat (2 malam).
```

**Langkah 4. Daftarkan ke antrean check-in** (Menu 4, Daftarkan reservasi ke antrean)

```
ID reservasi: R00121
  [OK] Reservasi R00121 masuk antrean nomor 57, posisi 6.
```

Karena data simulasi sudah memiliki 5 tamu yang mengantre, tamu Anda berada di posisi 6. Antrean bersifat FIFO, jadi yang datang lebih dulu dilayani lebih dulu.

**Langkah 5. Proses check-in** (Menu 4, Proses check-in tamu terdepan)

Setiap pemanggilan melayani **satu** tamu terdepan. Ulangi sampai giliran Anda tiba (dalam contoh ini enam kali):

```
  Tamu terdepan: Antrean #57 | Reservasi: R00121 | Tamu: T101 | ...
  [OK] Check-in berhasil: tamu T101 masuk kamar K501.
```

**Langkah 6. Check-out** (Menu 4, Check-out)

```
ID reservasi: R00121
  [OK] Check-out berhasil. Tagihan TRX00051: 2 malam x 500000 = 1000000.
```

**Langkah 7. Bayar tagihan** (Menu 6, Bayar transaksi)

```
ID transaksi: TRX00051
Metode pembayaran [tunai/transfer/kartu]: tunai
  [OK] Pembayaran TRX00051 sebesar 1000000 via tunai berhasil. Status: lunas.
```

Nomor reservasi (`R00121`) dan nomor transaksi (`TRX00051`) bergantung pada data yang sudah ada. Gunakan nomor yang ditampilkan program pada layar Anda.

### Penjelasan tiap menu

**Menu 1, Kelola Kamar**
- *Ubah status kamar* hanya menerima `tersedia` atau `perawatan`. Status `terisi` diatur otomatis oleh check-in dan check-out.
- Kamar yang masih punya reservasi aktif tidak bisa dihapus dan tidak bisa dimasukkan ke perawatan.
- *Cek kamar tersedia* menampilkan kamar yang bebas pada rentang tanggal tertentu, tidak termasuk kamar yang sedang perawatan.

**Menu 2, Kelola Tamu**
- Tamu yang masih punya reservasi aktif tidak bisa dihapus.
- *Lihat riwayat aktivitas* menampilkan catatan berurutan waktu: membuat reservasi, check-in, check-out, pembayaran, dan sebagainya.

**Menu 3, Reservasi**
- *Tampilkan reservasi* bisa difilter: semua, berdasarkan status, atau berdasarkan tamu.
- *Ubah tanggal* hanya untuk reservasi berstatus `Dipesan`, dan kamar harus bebas pada tanggal baru.
- *Batalkan* meminta konfirmasi (`y/n`) dan hanya berlaku untuk status `Dipesan`.
- *Undo pembatalan terakhir* mengembalikan pembatalan paling akhir (LIFO). Undo gagal jika kamar sudah dipesan tamu lain pada tanggal itu. Pembatalan yang gagal di-undo tidak dapat dicoba lagi.
- Check-out di hari yang sama dengan check-in tamu lain di kamar yang sama **diizinkan** (tidak dianggap bentrok).

**Menu 4, Antrean Check-in dan Check-out**
- Hanya reservasi berstatus `Dipesan` yang bisa masuk antrean, dan satu reservasi hanya boleh masuk sekali.
- Check-in hanya berhasil jika kamar berstatus `tersedia`. Jika kamar belum siap, tamu tetap di depan antrean.
- Membatalkan reservasi yang sedang mengantre otomatis mengeluarkannya dari antrean. Undo pembatalan **tidak** mengembalikannya ke antrean, jadi daftarkan ulang bila perlu.
- Check-out hanya untuk reservasi berstatus `Check-in`. Tagihan dibuat otomatis: `jumlah malam x harga kamar`.

**Menu 5, Peta Area Hotel**
- Area bawaan: Lobby, Resepsionis, Taman, Restoran, Lift, Kolam Renang, Ruang Meeting, Lantai 2, Lantai 3, Spa.
- *BFS* menelusuri area lapis demi lapis dari titik awal. *DFS* menelusuri satu cabang sampai buntu sebelum berpindah. Nama area tidak peka huruf besar/kecil.
- *Tambah jalur* membuat hubungan dua arah antara dua area (area baru otomatis dibuat bila belum ada).

**Menu 6, Transaksi dan Pembayaran**
- Filter tampilan: semua, belum dibayar, atau lunas.
- Transaksi yang sudah lunas tidak bisa dibayar dua kali.

**Menu 7, Demo Collision**
- Menampilkan statistik Hash Table tamu (kapasitas, jumlah data, load factor, jumlah collision), isi tiap bucket, dan simulasi collision beserta resize pada tabel demo terpisah. Data tamu asli tidak berubah.

**Menu 8, Tambah Data Simulasi**
- Menjalankan generator data lagi. Data dengan ID yang sama akan dilewati. Seed tetap (2026) sehingga hasilnya selalu sama.

**Menu 9, Ringkasan Sistem**
- Menampilkan jumlah kamar (dan yang terisi), tamu, reservasi per status, antrean, transaksi (dan yang belum dibayar), pendapatan dari transaksi lunas, catatan riwayat, serta jumlah undo yang tersedia.

---

## Aturan dan Alur Status

### Status reservasi

```
Dipesan ──► Check-in ──► Selesai
   │
   ├──► Dibatalkan ──(undo)──► Dipesan
```

| Dari | Boleh ke |
|---|---|
| Dipesan | Check-in, Dibatalkan |
| Check-in | Selesai |
| Selesai | (tidak ada) |
| Dibatalkan | Dipesan (hanya lewat undo) |

### Status kamar

| Status | Diatur oleh |
|---|---|
| `tersedia` | Awal; kembali setelah check-out; atau manual dari `perawatan` |
| `terisi` | Otomatis saat check-in |
| `perawatan` | Manual lewat Menu 1 |

### Aturan bentrok tanggal

Dua rentang menginap bertabrakan jika `masuk_baru < keluar_lama` **dan** `keluar_baru > masuk_lama`. Hanya reservasi berstatus `Dipesan` atau `Check-in` yang diperhitungkan.

---

## Pengujian dan Benchmark

Jalankan dari folder `hotel_reservasi`.

### Pengujian otomatis

```bash
python pengujian.py
```

Menjalankan 66 skenario dalam 8 kategori (kamar dan tamu, reservasi, batal dan undo, antrean dan pembayaran, graph, struktur data, validasi input menu, data simulasi). Setiap skenario menampilkan input, hasil yang diharapkan, hasil aktual, dan status `LULUS` atau `GAGAL`. Tabel hasil disimpan ke `hasil_pengujian.md` dan `hasil_pengujian.csv` untuk laporan.

Skenario kategori A sampai E dijalankan **berurutan** pada satu objek sistem yang sama, jadi urutannya jangan diubah.

### Benchmark struktur data

```bash
python benchmark.py
```

Mengukur waktu operasi tiap struktur data untuk 100, 1.000, dan 10.000 data (median dari 3 kali ulangan). Keluarannya `benchmark_hasil.csv`, `analisis_benchmark.md`, dan `benchmark_grafik.png`. Grafik hanya dibuat bila `matplotlib` terpasang; tanpa itu, benchmark tetap berjalan dan tabelnya tetap dibuat.

### Mendemokan struktur data satu per satu

Beberapa file struktur data bisa dijalankan sendiri untuk melihat demonya:

```bash
python struktur_data/graph.py      # peta hotel, BFS, dan DFS dari Lobby
python models.py                   # demo antrean: Queue, Linked List, dan Stack
```

---

## Pemecahan Masalah

| Masalah | Penyebab | Solusi |
|---|---|---|
| `ModuleNotFoundError: No module named 'utils'` (atau `models`, `hotel_system`) | Program dijalankan dari folder yang salah | `cd hotel_reservasi` lalu jalankan `python main.py` |
| `python` tidak dikenali | Python belum terpasang atau belum masuk PATH | Pasang Python dari python.org dan centang "Add to PATH"; coba `python3` atau `py` |
| `Grafik tidak dibuat karena matplotlib belum tersedia` | `matplotlib` belum dipasang | `python -m pip install matplotlib` (opsional) |
| `[GAGAL] Tamu belum terdaftar` saat membuat reservasi | ID tamu belum ada | Daftarkan dulu di Menu 2 |
| `[GAGAL] Kamar ... tidak tersedia pada ...` | Tanggal bentrok dengan reservasi lain | Pilih kamar atau tanggal lain; lihat daftar kamar tersedia di Menu 1 |
| `[GAGAL] Kamar ... belum siap` saat proses check-in | Status kamar masih `terisi` atau `perawatan` | Check-out tamu sebelumnya atau ubah status kamar, lalu proses lagi |
| Data hilang setelah program ditutup | Data hanya disimpan di memori | Perilaku normal; data simulasi dibuat ulang tiap program dimulai |

---

## Catatan

- Semua tanggal memakai format `YYYY-MM-DD`.
- Data simulasi memakai tanggal acuan tetap `2026-12-06` sebagai "hari ini" simulasi, bukan tanggal sistem komputer Anda.
- Proyek ini ditujukan untuk pembelajaran struktur data. Belum ada penyimpanan permanen (database atau file).
