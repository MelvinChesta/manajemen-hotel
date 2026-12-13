"""
pengujian.py  -  TAHAP 8: PENGUJIAN

Menjalankan skenario uji, membandingkan HASIL YANG DIHARAPKAN dengan HASIL AKTUAL,
lalu menyimpan tabelnya untuk Bab IV laporan:
    hasil_pengujian.md    (tabel, bisa ditempel ke Word)
    hasil_pengujian.csv   (bisa dibuka di Excel)

Kategori uji:
    A  Kamar dan Tamu        D  Antrean, check-in, check-out, pembayaran
    B  Reservasi             E  Graph area hotel
    C  Batal dan Undo        F  Struktur data (LIFO, FIFO, traversal BST, collision, ...)
    G  Validasi input menu   H  Data simulasi

Skenario A sampai E dijalankan BERURUTAN pada satu objek HotelSystem yang sama
(seperti alur kerja nyata), jadi urutannya jangan diubah.

Jalankan:  python pengujian.py
Untuk lampiran: jalankan di terminal lalu ambil screenshot layarnya.
"""

import csv
import io
import sys
import textwrap
from contextlib import redirect_stdout
from unittest import mock

import main as menu
from hotel_system import HotelSystem
from data_simulasi import isi_data_simulasi
from struktur_data.dynamic_array import ArrayDinamis
from struktur_data.linked_list import LinkedList
from struktur_data.stack import Stack
from struktur_data.queue import Queue
from struktur_data.bst import BST
from struktur_data.hash_table import HashTable, Tamu

LEBAR = 98
NAMA_KATEGORI = {
    "A": "Kamar dan Tamu",
    "B": "Reservasi",
    "C": "Batal dan Undo",
    "D": "Antrean, Check-in, Check-out, Pembayaran",
    "E": "Graph Area Hotel",
    "F": "Struktur Data",
    "G": "Validasi Input Menu",
    "H": "Data Simulasi",
}


# ----------------------------------------------------------------------
# PEMBANTU PENILAIAN
# ----------------------------------------------------------------------
def uji(hasil, harus_ok, kata=None):
    """Nilai objek Hasil dari hotel_system. Lulus jika ok sesuai harapan dan
    (kalau 'kata' diberikan) pesannya memuat kata itu."""
    aktual = ("BERHASIL: " if hasil.ok else "DITOLAK: ") + hasil.pesan
    lulus = (bool(hasil) == harus_ok) and (kata is None or kata.lower() in hasil.pesan.lower())
    return aktual, lulus


def bandingkan(aktual, harapan):
    return str(aktual), aktual == harapan


def jalankan_input(fungsi, masukan):
    """Jalankan fungsi bantu input dari main.py dengan input palsu.
    Hasil: (nilai_kembalian, teks_yang_dicetak)."""
    keluaran = io.StringIO()
    with mock.patch("builtins.input", side_effect=list(masukan)), redirect_stdout(keluaran):
        nilai = fungsi()
    return nilai, keluaran.getvalue()


# ----------------------------------------------------------------------
# DAFTAR SKENARIO
# ----------------------------------------------------------------------
def susun_skenario():
    h = HotelSystem()
    S = []

    def tambah(kode, nama, masukan, harapan, fungsi):
        S.append((kode, nama, masukan, harapan, fungsi))

    # ================= A. KAMAR DAN TAMU =================
    tambah("A01", "Tambah kamar valid", "ID=k101, tipe=Standard, harga=400000",
           "Berhasil, ID disimpan huruf besar (K101)",
           lambda: uji(h.tambah_kamar("k101", "Standard", 400000), True, "K101"))
    tambah("A02", "Tambah kamar kedua", "ID=K102, tipe=Deluxe, harga=600000",
           "Berhasil",
           lambda: uji(h.tambah_kamar("K102", "Deluxe", 600000), True, "K102"))
    tambah("A03", "Tambah kamar dengan ID yang sudah ada", "ID=K101, tipe=Suite, harga=900000",
           "Ditolak, kamar sudah ada",
           lambda: uji(h.tambah_kamar("K101", "Suite", 900000), False, "sudah ada"))
    tambah("A04", "Tambah kamar dengan harga berupa huruf", "ID=K103, tipe=Suite, harga=abc",
           "Ditolak, harga harus angka",
           lambda: uji(h.tambah_kamar("K103", "Suite", "abc"), False, "angka"))
    tambah("A04A", "Tambah kamar dengan ID tanpa awalan K", "ID=5, tipe=Suite",
           "Ditolak, ID harus diawali K dan diikuti angka",
           lambda: uji(h.tambah_kamar("5", "Suite", 900000), False, "diawali huruf K"))
    tambah("A04B", "Tambah kamar dengan ID yang berisi huruf setelah K", "ID=K10A, tipe=Suite",
           "Ditolak, ID harus diawali K dan diikuti angka",
           lambda: uji(h.tambah_kamar("K10A", "Suite", 900000), False, "diawali huruf K"))
    tambah("A05", "Tambah tamu valid", "ID=T01, nama=Ani, HP=081234567890, email=ani@contoh.com",
           "Berhasil",
           lambda: uji(h.tambah_tamu("T01", "Ani", "081234567890", "ani@contoh.com"), True))
    tambah("A06", "Tambah tamu kedua", "ID=T02, nama=Budi, HP=081298765432, email=budi@contoh.com",
           "Berhasil",
           lambda: uji(h.tambah_tamu("T02", "Budi", "081298765432", "budi@contoh.com"), True))
    tambah("A07", "Tambah tamu dengan ID yang sudah ada", "ID=T01, nama=Dobel",
           "Ditolak, ID sudah terdaftar",
           lambda: uji(h.tambah_tamu("T01", "Dobel", "081234567890", "d@contoh.com"), False, "sudah terdaftar"))
    tambah("A08", "Tambah tamu dengan no. HP berisi huruf", "HP=abc123",
           "Ditolak, HP harus angka",
           lambda: uji(h.tambah_tamu("T03", "Cici", "abc123", "c@contoh.com"), False, "HP"))
    tambah("A09", "Tambah tamu dengan email tanpa @", "email=bukan-email",
           "Ditolak, format email tidak valid",
           lambda: uji(h.tambah_tamu("T03", "Cici", "081234567890", "bukan-email"), False, "email"))
    tambah("A10", "Cari tamu dengan huruf kecil", "ID=t01",
           "Ditemukan: Ani (pencarian tidak peka huruf besar/kecil)",
           lambda: (lambda t: (f"Ditemukan: {t.nama}" if t else "Tidak ditemukan",
                               t is not None and t.nama == "Ani"))(h.cari_tamu("t01")))
    tambah("A11", "Cari tamu yang tidak ada", "ID=T99",
           "Tidak ditemukan",
           lambda: (lambda t: ("Tidak ditemukan" if t is None else "Ditemukan", t is None))(h.cari_tamu("T99")))

    # ================= B. RESERVASI =================
    tambah("B01", "Buat reservasi valid", "tamu=T01, kamar=K101, 2026-12-10 s/d 2026-12-12",
           "Berhasil, ID R00001, 2 malam",
           lambda: uji(h.buat_reservasi("T01", "K101", "2026-12-10", "2026-12-12"), True, "R00001"))
    tambah("B02", "Reservasi dengan ID tamu yang tidak ada", "tamu=T99, kamar=K101",
           "Ditolak, tamu belum terdaftar",
           lambda: uji(h.buat_reservasi("T99", "K101", "2026-12-20", "2026-12-22"), False, "belum terdaftar"))
    tambah("B03", "Reservasi dengan ID kamar yang tidak ada", "tamu=T01, kamar=K999",
           "Ditolak, kamar tidak ditemukan",
           lambda: uji(h.buat_reservasi("T01", "K999", "2026-12-20", "2026-12-22"), False, "tidak ditemukan"))
    tambah("B04", "Reservasi dengan tanggal terbalik", "check-in=2026-12-12, check-out=2026-12-10",
           "Ditolak, check-out harus setelah check-in",
           lambda: uji(h.buat_reservasi("T01", "K102", "2026-12-12", "2026-12-10"), False, "setelah check-in"))
    tambah("B05", "Reservasi dengan format tanggal salah", "check-in=10-12-2026",
           "Ditolak, format harus YYYY-MM-DD",
           lambda: uji(h.buat_reservasi("T01", "K102", "10-12-2026", "2026-12-12"), False, "YYYY-MM-DD"))
    tambah("B06", "Reservasi pada kamar yang sudah dipesan (tanggal bentrok)",
           "tamu=T02, kamar=K101, 2026-12-11 s/d 2026-12-13",
           "Ditolak, kamar tidak tersedia",
           lambda: uji(h.buat_reservasi("T02", "K101", "2026-12-11", "2026-12-13"), False, "tidak tersedia"))
    tambah("B07", "Reservasi tepat di hari check-out tamu sebelumnya",
           "tamu=T02, kamar=K101, 2026-12-12 s/d 2026-12-14",
           "Berhasil, ID R00002 (tidak dianggap bentrok)",
           lambda: uji(h.buat_reservasi("T02", "K101", "2026-12-12", "2026-12-14"), True, "R00002"))
    tambah("B08", "Reservasi pada kamar yang sedang perawatan", "kamar K102 status perawatan",
           "Ditolak, kamar dalam perawatan",
           lambda: (h.ubah_status_kamar("K102", "perawatan"),
                    uji(h.buat_reservasi("T01", "K102", "2026-12-20", "2026-12-22"), False, "perawatan"),
                    h.ubah_status_kamar("K102", "tersedia"))[1])
    tambah("B09", "Ubah tanggal reservasi (valid)", "R00002 -> 2026-12-12 s/d 2026-12-15",
           "Berhasil",
           lambda: uji(h.ubah_tanggal_reservasi("R00002", "2026-12-12", "2026-12-15"), True))
    tambah("B10", "Ubah tanggal sehingga bentrok", "R00002 -> 2026-12-11 s/d 2026-12-13",
           "Ditolak, kamar tidak tersedia",
           lambda: uji(h.ubah_tanggal_reservasi("R00002", "2026-12-11", "2026-12-13"), False, "tidak tersedia"))

    # ================= C. BATAL DAN UNDO =================
    tambah("C01", "Batalkan reservasi berstatus Dipesan", "R00002",
           "Berhasil, status Dibatalkan",
           lambda: uji(h.batalkan_reservasi("R00002"), True, "dibatalkan"))
    tambah("C02", "Batalkan reservasi yang sudah dibatalkan", "R00002",
           "Ditolak",
           lambda: uji(h.batalkan_reservasi("R00002"), False, "tidak dapat dibatalkan"))
    tambah("C03", "Undo pembatalan (Stack)", "undo",
           "Berhasil, status kembali Dipesan",
           lambda: uji(h.undo_pembatalan(), True, "kembali Dipesan"))
    tambah("C04", "Undo saat tidak ada yang dibatalkan", "undo",
           "Ditolak, tumpukan undo kosong",
           lambda: uji(h.undo_pembatalan(), False, "tidak ada pembatalan"))
    tambah("C05", "Batalkan R00002 lagi (persiapan uji undo bentrok)", "R00002",
           "Berhasil",
           lambda: uji(h.batalkan_reservasi("R00002"), True))
    tambah("C06", "Kamar yang dibatalkan dipesan tamu lain", "tamu=T02, kamar=K101, 2026-12-13 s/d 2026-12-15",
           "Berhasil, ID R00003",
           lambda: uji(h.buat_reservasi("T02", "K101", "2026-12-13", "2026-12-15"), True, "R00003"))
    tambah("C07", "Undo ketika kamarnya sudah dipakai tamu lain", "undo R00002",
           "Ditolak, kamar sudah dipesan tamu lain",
           lambda: uji(h.undo_pembatalan(), False, "dipesan tamu lain"))

    # ================= D. ANTREAN, CHECK-IN, CHECK-OUT, PEMBAYARAN =================
    tambah("D01", "Daftarkan reservasi ke antrean check-in", "R00001",
           "Berhasil, posisi 1",
           lambda: uji(h.daftar_antrean_checkin("R00001"), True, "posisi 1"))
    tambah("D02", "Daftarkan reservasi yang sama dua kali", "R00001",
           "Ditolak, sudah ada di antrean",
           lambda: uji(h.daftar_antrean_checkin("R00001"), False, "sudah ada di antrean"))
    tambah("D03", "Daftarkan reservasi kedua ke antrean", "R00003",
           "Berhasil, posisi 2",
           lambda: uji(h.daftar_antrean_checkin("R00003"), True, "posisi 2"))
    tambah("D04", "Proses check-in (prinsip FIFO)", "proses tamu terdepan",
           "Yang dilayani R00001 (masuk antrean lebih dulu), kamar K101",
           lambda: (lambda hs: ((("BERHASIL: " if hs.ok else "DITOLAK: ") + hs.pesan),
                                hs.ok and hs.data.id_reservasi == "R00001"))(h.proses_checkin()))
    tambah("D05", "Check-out reservasi yang belum check-in", "R00003",
           "Ditolak",
           lambda: uji(h.checkout("R00003"), False, "Check-in"))
    tambah("D06", "Batalkan reservasi yang sudah check-in", "R00001",
           "Ditolak",
           lambda: uji(h.batalkan_reservasi("R00001"), False, "tidak dapat dibatalkan"))
    tambah("D07", "Hapus kamar yang masih punya reservasi aktif", "K101",
           "Ditolak",
           lambda: uji(h.hapus_kamar("K101"), False, "reservasi aktif"))
    tambah("D08", "Check-in saat kamar masih terisi tamu sebelumnya", "proses tamu terdepan (R00003)",
           "Ditolak, kamar belum siap; tamu tetap di depan antrean",
           lambda: uji(h.proses_checkin(), False, "belum siap"))
    tambah("D09", "Check-out dan pembuatan tagihan", "R00001 (2 malam x 400000)",
           "Berhasil, total tagihan 800000",
           lambda: uji(h.checkout("R00001"), True, "800000"))
    tambah("D10", "Check-in setelah kamar kosong", "proses tamu terdepan (R00003)",
           "Berhasil",
           lambda: uji(h.proses_checkin(), True, "Check-in berhasil"))
    tambah("D11", "Bayar dengan metode yang tidak sah", "TRX00001, metode=emas",
           "Ditolak",
           lambda: uji(h.bayar("TRX00001", "emas"), False, "Metode"))
    tambah("D12", "Bayar dengan metode sah", "TRX00001, metode=transfer",
           "Berhasil, status lunas",
           lambda: uji(h.bayar("TRX00001", "transfer"), True, "lunas"))
    tambah("D13", "Bayar transaksi yang sudah lunas", "TRX00001, metode=tunai",
           "Ditolak, sudah lunas",
           lambda: uji(h.bayar("TRX00001", "tunai"), False, "sudah lunas"))
    tambah("D14", "Bayar transaksi yang tidak ada", "TRX99999",
           "Ditolak, tidak ditemukan",
           lambda: uji(h.bayar("TRX99999", "tunai"), False, "tidak ditemukan"))
    tambah("D15", "Proses check-in saat antrean kosong", "proses tamu terdepan",
           "Ditolak, antrean kosong",
           lambda: uji(h.proses_checkin(), False, "kosong"))

    # ================= E. GRAPH =================
    tambah("E01", "Telusuri BFS dari Lobby (huruf kecil)", "mulai=lobby",
           "Lobby -> Resepsionis -> Taman (level demi level)",
           lambda: (lambda hs: (hs.pesan, hs.ok and hs.data[:3] == ["Lobby", "Resepsionis", "Taman"]))(h.rute_bfs("lobby")))
    tambah("E02", "Telusuri DFS dari Lobby", "mulai=Lobby",
           "Lobby -> Resepsionis -> Restoran (masuk sedalam mungkin)",
           lambda: (lambda hs: (hs.pesan, hs.ok and hs.data[:3] == ["Lobby", "Resepsionis", "Restoran"]))(h.rute_dfs("Lobby")))
    tambah("E03", "Telusuri dari area yang tidak ada", "mulai=Atlantis",
           "Ditolak, area tidak ditemukan",
           lambda: uji(h.rute_bfs("Atlantis"), False, "tidak ditemukan"))
    tambah("E04", "Tambah jalur ke area baru", "Spa <-> Gym",
           "Berhasil, area Gym muncul di peta",
           lambda: (lambda hs: (hs.pesan + f" | Gym ada: {'Gym' in h.daftar_area()}",
                                hs.ok and "Gym" in h.daftar_area()))(h.tambah_jalur("spa", "Gym")))

    # ================= F. STRUKTUR DATA =================
    def uji_stack():
        s = Stack()
        for x in ("A", "B", "C"):
            s.push(x)
        keluar = [s.pop(), s.pop(), s.pop()]
        return f"pop -> {keluar}", keluar == ["C", "B", "A"]

    def uji_queue():
        q = Queue()
        for x in ("A", "B", "C"):
            q.enqueue(x)
        keluar = [q.dequeue(), q.dequeue(), q.dequeue()]
        return f"dequeue -> {keluar}", keluar == ["A", "B", "C"]

    def uji_linked_list():
        ll = LinkedList()
        ll.insert_awal(2)
        ll.insert_akhir(3)
        ll.insert_awal(1)
        awal = list(ll.traversal())
        ll.delete(lambda x: x == 2)
        akhir = list(ll.traversal())
        return f"awal {awal}, setelah hapus 2 {akhir}", awal == [1, 2, 3] and akhir == [1, 3]

    def uji_array():
        arr = ArrayDinamis()
        kapasitas_awal = arr.capacity()
        for i in range(20):
            arr.append(i)
        arr.remove_at(0)
        isi = list(arr)
        return (f"kapasitas {kapasitas_awal} -> {arr.capacity()}, ukuran {arr.size()}",
                arr.capacity() >= 20 and isi == list(range(1, 20)))

    pohon = BST()
    for k in (50, 30, 70, 20, 40, 60, 80):
        pohon.insert(k, k)

    def uji_bst_traversal():
        pre, ino, post = list(pohon.preorder()), list(pohon.inorder()), list(pohon.postorder())
        ok = (pre == [50, 30, 20, 40, 70, 60, 80] and ino == [20, 30, 40, 50, 60, 70, 80]
              and post == [20, 40, 30, 60, 80, 70, 50] and pohon.height() == 3)
        return f"pre {pre}, in {ino}, post {post}, tinggi {pohon.height()}", ok

    def hapus_bst(kunci, harapan):
        def jalankan():
            pohon.delete(kunci)
            ino = list(pohon.inorder())
            return f"inorder setelah hapus {kunci}: {ino}", ino == harapan
        return jalankan

    def uji_hash_collision():
        tabel = HashTable(kapasitas=5, auto_resize=False)
        for i in range(1, 9):
            tabel.insert(Tamu(f"T{i:02d}", "n", "081234567", "a@b.co"))
        semua = all(tabel.search(f"T{i:02d}") is not None for i in range(1, 9))
        return (f"8 data di kapasitas 5: collision {tabel.jumlah_collision()}, "
                f"load factor {tabel.load_factor():.2f}",
                tabel.jumlah_collision() > 0 and semua)

    def uji_hash_resize():
        tabel = HashTable(kapasitas=5, auto_resize=False)
        for i in range(1, 9):
            tabel.insert(Tamu(f"T{i:02d}", "n", "081234567", "a@b.co"))
        sebelum = tabel.load_factor()
        tabel.resize(11)
        semua = all(tabel.search(f"T{i:02d}") is not None for i in range(1, 9))
        return (f"load factor {sebelum:.2f} -> {tabel.load_factor():.2f}, kapasitas {tabel.kapasitas}",
                semua and tabel.load_factor() <= 0.75)

    tambah("F01", "Stack: urutan keluar LIFO", "push A, B, C lalu pop 3 kali",
           "Keluar C, B, A", uji_stack)
    tambah("F02", "Queue: urutan keluar FIFO", "enqueue A, B, C lalu dequeue 3 kali",
           "Keluar A, B, C", uji_queue)
    tambah("F03", "Linked List: insert, traversal, delete", "insert_awal 2, insert_akhir 3, insert_awal 1, hapus 2",
           "[1, 2, 3] lalu [1, 3]", uji_linked_list)
    tambah("F04", "Array Dinamis: kapasitas tumbuh otomatis", "append 20 data lalu hapus indeks 0",
           "Kapasitas bertambah (>= 20), isi 1..19 tetap urut", uji_array)
    tambah("F05", "BST: tiga traversal dan tinggi", "insert 50, 30, 70, 20, 40, 60, 80",
           "pre [50,30,20,40,70,60,80], in [20..80], post [20,40,30,60,80,70,50], tinggi 3",
           uji_bst_traversal)
    tambah("F06", "BST: hapus node 0 anak (daun)", "hapus 20",
           "[30, 40, 50, 60, 70, 80]", hapus_bst(20, [30, 40, 50, 60, 70, 80]))
    tambah("F07", "BST: hapus node 1 anak", "hapus 30 (hanya punya anak kanan 40)",
           "[40, 50, 60, 70, 80]", hapus_bst(30, [40, 50, 60, 70, 80]))
    tambah("F08", "BST: hapus node 2 anak", "hapus 50 (akar)",
           "[40, 60, 70, 80], tetap terurut", hapus_bst(50, [40, 60, 70, 80]))
    tambah("F09", "Hash Table: collision pada kapasitas kecil", "8 tamu ke tabel berkapasitas 5",
           "Terjadi collision, semua data tetap bisa dicari", uji_hash_collision)
    tambah("F10", "Hash Table: resizing", "resize dari kapasitas 5 ke 11",
           "Semua data tetap ada, load factor turun <= 0.75", uji_hash_resize)

    # ================= G. VALIDASI INPUT MENU =================
    def uji_input_teks():
        nilai, cetak = jalankan_input(lambda: menu.input_teks("X: "), ["", "   ", "Budi"])
        return (f"hasil '{nilai}', pesan kesalahan ditampilkan {cetak.count('!')}x",
                nilai == "Budi" and cetak.count("!") == 2)

    def uji_input_angka():
        nilai, cetak = jalankan_input(lambda: menu.input_angka("N: ", minimal=1), ["abc", "0", "7"])
        return (f"hasil {nilai}, pesan kesalahan ditampilkan {cetak.count('!')}x",
                nilai == 7 and cetak.count("!") == 2)

    def uji_input_tanggal():
        nilai, cetak = jalankan_input(lambda: menu.input_tanggal("D"),
                                      ["2026-13-45", "10-12-2026", "2026-12-25"])
        return (f"hasil '{nilai}', pesan kesalahan ditampilkan {cetak.count('!')}x",
                nilai == "2026-12-25" and cetak.count("!") == 2)

    def uji_input_pilihan():
        nilai, cetak = jalankan_input(lambda: menu.input_pilihan("Metode", ("tunai", "transfer")),
                                      ["emas", "TUNAI"])
        return f"hasil '{nilai}'", nilai == "tunai" and cetak.count("!") == 1

    tambah("G01", "Input teks kosong ditolak", 'input: "", "   ", "Budi"',
           "Meminta ulang 2 kali, lalu menerima 'Budi'", uji_input_teks)
    tambah("G02", "Input angka berisi huruf atau di bawah batas", 'input: "abc", "0", "7" (minimal 1)',
           "Meminta ulang 2 kali, lalu menerima 7", uji_input_angka)
    tambah("G03", "Input tanggal berformat salah", 'input: "2026-13-45", "10-12-2026", "2026-12-25"',
           "Meminta ulang 2 kali, lalu menerima 2026-12-25", uji_input_tanggal)
    tambah("G04", "Input pilihan di luar daftar", 'input: "emas", "TUNAI"',
           "Meminta ulang 1 kali, lalu menerima 'tunai'", uji_input_pilihan)

    # ================= H. DATA SIMULASI =================
    def uji_simulasi():
        a, b = HotelSystem(), HotelSystem()
        ra = isi_data_simulasi(a)
        isi_data_simulasi(b)
        sama = ([str(x) for x in a.daftar_reservasi()] == [str(x) for x in b.daftar_reservasi()]
                and [str(x) for x in a.riwayat_semua()] == [str(x) for x in b.riwayat_semua()])
        return (f"tamu {ra['tamu']}, kamar {ra['kamar']}, reservasi {ra['reservasi']}, "
                f"dua kali jalan sama: {sama}",
                ra["tamu"] >= 100 and ra["reservasi"] >= 100 and sama)

    def uji_simulasi_konsisten():
        a = HotelSystem()
        isi_data_simulasi(a)
        check_in = {r.id_kamar for r in a.daftar_reservasi(status="Check-in")}
        terisi = {k.id_kamar for k in a.daftar_kamar() if k.status == "terisi"}
        return (f"kamar terisi {sorted(terisi)} sesuai reservasi Check-in {sorted(check_in)}",
                check_in == terisi)

    tambah("H01", "Generator data (seed tetap) minimal 100 record", "isi_data_simulasi() dua kali",
           ">= 100 tamu dan >= 100 reservasi; hasil kedua kali identik", uji_simulasi)
    tambah("H02", "Status kamar konsisten dengan reservasi", "setelah data simulasi",
           "Kamar 'terisi' = kamar yang punya reservasi Check-in", uji_simulasi_konsisten)

    def uji_simulasi_diulang():
        hotel = HotelSystem()
        isi_data_simulasi(hotel)
        ringkasan = isi_data_simulasi(hotel)
        aktual = hotel.ringkasan()
        lengkap = all(ringkasan.get(kunci) == nilai for kunci, nilai in aktual.items())
        return (f"ringkasan lengkap: {lengkap}, kamar terisi: "
                f"{ringkasan.get('kamar_terisi')}", lengkap)

    tambah("H03", "Jalankan generator saat data sudah ada", "isi_data_simulasi() dua kali",
           "Ringkasan kedua tetap lengkap dan sesuai kondisi sistem", uji_simulasi_diulang)

    return S


# ----------------------------------------------------------------------
# MENJALANKAN DAN MELAPORKAN
# ----------------------------------------------------------------------
def jalankan_semua():
    hasil = []
    for kode, nama, masukan, harapan, fungsi in susun_skenario():
        try:
            aktual, lulus = fungsi()
        except Exception as galat:           # uji yang error dianggap gagal, bukan menghentikan semua
            aktual, lulus = f"ERROR {type(galat).__name__}: {galat}", False
        hasil.append({"kode": kode, "kategori": NAMA_KATEGORI[kode[0]], "nama": nama,
                      "masukan": masukan, "harapan": harapan, "aktual": aktual,
                      "status": "LULUS" if lulus else "GAGAL"})
    return hasil


def cetak_layar(hasil):
    garis = "=" * LEBAR
    print(garis)
    print("PENGUJIAN SISTEM MANAJEMEN RESERVASI HOTEL".center(LEBAR))
    print(garis)
    kategori_terakhir = None
    for r in hasil:
        if r["kategori"] != kategori_terakhir:
            kategori_terakhir = r["kategori"]
            print(f"\n[{r['kode'][0]}] {kategori_terakhir.upper()}")
            print("-" * LEBAR)
        print(f"{r['kode']}  [{r['status']}]  {r['nama']}")
        for label, kunci in (("Input  ", "masukan"), ("Harapan", "harapan"), ("Aktual ", "aktual")):
            baris = textwrap.wrap(r[kunci], LEBAR - 16) or [""]
            print(f"      {label}: {baris[0]}")
            for sambungan in baris[1:]:
                print(" " * 16 + sambungan)

    print("\n" + garis)
    print("RINGKASAN".center(LEBAR))
    print(garis)
    print(f"{'Kategori':<42}{'Total':>8}{'Lulus':>8}{'Gagal':>8}")
    print("-" * 66)
    for huruf, nama in NAMA_KATEGORI.items():
        bagian = [r for r in hasil if r["kode"][0] == huruf]
        lulus = sum(r["status"] == "LULUS" for r in bagian)
        print(f"{huruf}. {nama:<39}{len(bagian):>8}{lulus:>8}{len(bagian) - lulus:>8}")
    total_lulus = sum(r["status"] == "LULUS" for r in hasil)
    print("-" * 66)
    print(f"{'TOTAL':<42}{len(hasil):>8}{total_lulus:>8}{len(hasil) - total_lulus:>8}")
    if total_lulus == len(hasil):
        print("\nSEMUA SKENARIO LULUS.")
    else:
        print("\nADA SKENARIO YANG GAGAL:", ", ".join(r["kode"] for r in hasil if r["status"] == "GAGAL"))


def _sel(teks):
    return str(teks).replace("|", "/").replace("\n", " ")


def simpan_markdown(hasil, nama_file="hasil_pengujian.md"):
    baris = ["# Hasil Pengujian (Bab IV)", "",
             "Hasil aktual dihasilkan otomatis oleh `pengujian.py`.", ""]
    kategori_terakhir = None
    for r in hasil:
        if r["kategori"] != kategori_terakhir:
            kategori_terakhir = r["kategori"]
            baris += ["", f"## {r['kode'][0]}. {kategori_terakhir}", "",
                      "| No | Skenario | Input | Hasil yang diharapkan | Hasil aktual | Status |",
                      "|---|---|---|---|---|---|"]
        baris.append(f"| {r['kode']} | {_sel(r['nama'])} | {_sel(r['masukan'])} | "
                     f"{_sel(r['harapan'])} | {_sel(r['aktual'])} | {r['status']} |")
    lulus = sum(r["status"] == "LULUS" for r in hasil)
    baris += ["", f"**Total: {len(hasil)} skenario, {lulus} lulus, {len(hasil) - lulus} gagal.**", ""]
    with open(nama_file, "w", encoding="utf-8") as f:
        f.write("\n".join(baris))


def simpan_csv(hasil, nama_file="hasil_pengujian.csv"):
    with open(nama_file, "w", encoding="utf-8-sig", newline="") as f:   # utf-8-sig agar rapi di Excel
        penulis = csv.writer(f)
        penulis.writerow(["No", "Kategori", "Skenario", "Input",
                          "Hasil yang diharapkan", "Hasil aktual", "Status"])
        for r in hasil:
            penulis.writerow([r["kode"], r["kategori"], r["nama"], r["masukan"],
                              r["harapan"], r["aktual"], r["status"]])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    semua = jalankan_semua()
    cetak_layar(semua)
    simpan_markdown(semua)
    simpan_csv(semua)
    print("\nTabel disimpan ke hasil_pengujian.md dan hasil_pengujian.csv")
    sys.exit(0 if all(r["status"] == "LULUS" for r in semua) else 1)
