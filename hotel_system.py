"""
hotel_system.py  -  TAHAP 5: LOGIKA APLIKASI

Di sini semua struktur data digabung menjadi fitur hotel:

    Kamar        -> Array Dinamis (daftar) + BST (pencarian cepat berdasarkan ID)
    Tamu         -> Hash Table
    Reservasi    -> Array Dinamis (daftar) + BST (pencarian cepat berdasarkan ID)
    Undo         -> Stack   (pembatalan reservasi bisa dibatalkan lagi)
    Riwayat      -> Linked List (catatan aktivitas tamu, urut waktu)
    Check-in     -> Queue   (lewat ManajemenAntrean di models.py)
    Transaksi    -> Array Dinamis
    Area hotel   -> Graph   (BFS dan DFS)

ATURAN FILE INI: tidak ada print() dan tidak ada input().
  * Fungsi yang MENGUBAH data mengembalikan objek Hasil (ok, pesan, data).
  * Fungsi yang hanya MELIHAT data mengembalikan objek / list / None.
Dengan begitu logika bisa diuji tanpa menu (lihat test_hotel_system.py).
"""

import re
from datetime import datetime

from models import (Reservasi, Kamar, Transaksi, ManajemenAntrean)
from utils import parse_tanggal
from struktur_data.dynamic_array import ArrayDinamis
from struktur_data.bst import BST
from struktur_data.hash_table import HashTable, Tamu
from struktur_data.linked_list import LinkedList
from struktur_data.stack import Stack
from struktur_data.graph import buat_peta_hotel


# ----------------------------------------------------------------------
# KONSTANTA
# ----------------------------------------------------------------------
STATUS_KAMAR = ("tersedia", "terisi", "perawatan")
METODE_BAYAR = ("tunai", "transfer", "kartu")
STATUS_AKTIF = ("Dipesan", "Check-in")      # reservasi yang masih memakai kamar


# ----------------------------------------------------------------------
# HASIL: pembungkus "berhasil/gagal + pesan + data"
# ----------------------------------------------------------------------
class Hasil:
    """Hasil sebuah operasi. Bisa dipakai langsung di if: `if hasil: ...`"""

    __slots__ = ("ok", "pesan", "data")

    def __init__(self, ok, pesan, data=None):
        self.ok = ok
        self.pesan = pesan
        self.data = data

    def __bool__(self):
        return self.ok

    def __repr__(self):
        return f"Hasil(ok={self.ok}, pesan={self.pesan!r})"


def _ok(pesan, data=None):
    return Hasil(True, pesan, data)


def _gagal(pesan):
    return Hasil(False, pesan, None)


# ----------------------------------------------------------------------
# RIWAYAT: satu catatan aktivitas (disimpan di Linked List)
# ----------------------------------------------------------------------
class RiwayatAktivitas:
    def __init__(self, waktu, id_tamu, id_reservasi, aksi):
        self.waktu = waktu
        self.id_tamu = id_tamu
        self.id_reservasi = id_reservasi
        self.aksi = aksi

    def __str__(self):
        return (f"[{self.waktu}] Tamu {self.id_tamu} | "
                f"Reservasi {self.id_reservasi} | {self.aksi}")

    __repr__ = __str__


# ----------------------------------------------------------------------
# PEMBANTU KECIL
# ----------------------------------------------------------------------
def _norm(teks):
    """Samakan format ID: buang spasi, jadikan huruf besar."""
    return str(teks).strip().upper()


def _waktu_sekarang():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _hp_valid(no_hp):
    return re.fullmatch(r"\+?\d{8,15}", str(no_hp).strip()) is not None


def _email_valid(email):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", str(email).strip()) is not None


# ======================================================================
# KELAS UTAMA
# ======================================================================
class HotelSystem:
    def __init__(self):
        # Kamar: array untuk daftar, BST untuk pencarian cepat
        self.kamar_array = ArrayDinamis()
        self.kamar_bst = BST()
        # Tamu: hash table
        self.tamu = HashTable()
        # Reservasi: array untuk daftar, BST untuk pencarian berdasarkan ID
        self.reservasi_array = ArrayDinamis()
        self.reservasi_bst = BST()
        # Transaksi
        self.transaksi_array = ArrayDinamis()
        # Riwayat aktivitas (Linked List) dan undo pembatalan (Stack)
        self.riwayat = LinkedList()
        self.undo_batal = Stack()
        # Antrean check-in (Queue)
        self.antrean = ManajemenAntrean()
        # Peta area hotel (Graph)
        self.peta = buat_peta_hotel()

        self._no_reservasi = 0
        self._no_transaksi = 0
        # Fungsi jam. Bisa diganti (mis. oleh generator data) agar hasil bisa diulang.
        self.waktu_fn = _waktu_sekarang

    # ------------------------------------------------------------------
    # pembantu internal
    # ------------------------------------------------------------------
    def _catat(self, id_tamu, id_reservasi, aksi):
        self.riwayat.insert_akhir(
            RiwayatAktivitas(self.waktu_fn(), id_tamu, id_reservasi, aksi))

    @staticmethod
    def _baca_tanggal(checkin, checkout):
        """Hasil: (masuk, keluar, pesan_error). pesan_error None jika valid."""
        masuk, keluar = parse_tanggal(str(checkin)), parse_tanggal(str(checkout))
        if masuk is None or keluar is None:
            return None, None, "Format tanggal harus YYYY-MM-DD."
        if keluar <= masuk:
            return None, None, "Tanggal check-out harus setelah check-in."
        return masuk, keluar, None

    def _kamar_bebas(self, id_kamar, masuk, keluar, abaikan_id=None):
        """True jika tidak ada reservasi aktif di kamar itu yang tanggalnya bertabrakan.
        Dua rentang bertabrakan jika: masuk_baru < keluar_lama DAN keluar_baru > masuk_lama.
        (Check-out pagi dan check-in sore di hari yang sama dianggap tidak bertabrakan.)"""
        for r in self.reservasi_array:
            if r.id_kamar != id_kamar or r.status not in STATUS_AKTIF:
                continue
            if abaikan_id is not None and r.id_reservasi == abaikan_id:
                continue
            if masuk < parse_tanggal(r.checkout) and keluar > parse_tanggal(r.checkin):
                return False
        return True

    def _punya_reservasi_aktif(self, **kriteria):
        for r in self.reservasi_array:
            if r.status in STATUS_AKTIF and all(
                    getattr(r, k) == v for k, v in kriteria.items()):
                return True
        return False

    def _id_reservasi_baru(self):
        while True:
            self._no_reservasi += 1
            id_baru = f"R{self._no_reservasi:05d}"
            if self.reservasi_bst.search(id_baru) is None:
                return id_baru

    # ==================================================================
    # 1. KAMAR  (Array Dinamis + BST)
    # ==================================================================
    def tambah_kamar(self, id_kamar, tipe, harga):
        id_kamar, tipe = _norm(id_kamar), str(tipe).strip()
        if not id_kamar or not tipe:
            return _gagal("ID kamar dan tipe kamar wajib diisi.")
        if re.fullmatch(r"K[0-9]+", id_kamar) is None:
            return _gagal("ID kamar harus diawali huruf K dan diikuti angka, contoh K101.")
        try:
            harga = int(str(harga).strip())
        except ValueError:
            return _gagal("Harga harus berupa angka bulat.")
        if harga <= 0:
            return _gagal("Harga harus lebih dari 0.")

        kamar = Kamar(id_kamar, tipe, harga)
        if not self.kamar_bst.insert(id_kamar, kamar):
            return _gagal(f"Kamar {id_kamar} sudah ada.")
        self.kamar_array.append(kamar)
        return _ok(f"Kamar {id_kamar} ({tipe}) berhasil ditambahkan.", kamar)

    def cari_kamar(self, id_kamar):
        """Cari lewat BST. Hasil: objek Kamar atau None."""
        return self.kamar_bst.search(_norm(id_kamar))

    def daftar_kamar(self):
        """Semua kamar, terurut berdasarkan ID (inorder BST). Hasil: list."""
        return list(self.kamar_bst.inorder())

    def hapus_kamar(self, id_kamar):
        id_kamar = _norm(id_kamar)
        kamar = self.cari_kamar(id_kamar)
        if kamar is None:
            return _gagal(f"Kamar {id_kamar} tidak ditemukan.")
        if self._punya_reservasi_aktif(id_kamar=id_kamar):
            return _gagal(f"Kamar {id_kamar} masih punya reservasi aktif, tidak bisa dihapus.")
        self.kamar_bst.delete(id_kamar)
        self.kamar_array.remove_at(self.kamar_array.find_index(lambda k: k is kamar))
        return _ok(f"Kamar {id_kamar} dihapus.")

    def ubah_status_kamar(self, id_kamar, status_baru):
        """Ubah manual antara 'tersedia' dan 'perawatan'.
        Status 'terisi' diatur otomatis oleh check-in/check-out."""
        id_kamar, status_baru = _norm(id_kamar), str(status_baru).strip().lower()
        kamar = self.cari_kamar(id_kamar)
        if kamar is None:
            return _gagal(f"Kamar {id_kamar} tidak ditemukan.")
        if status_baru not in ("tersedia", "perawatan"):
            return _gagal("Status manual hanya boleh 'tersedia' atau 'perawatan'.")
        if kamar.status == "terisi":
            return _gagal(f"Kamar {id_kamar} sedang terisi tamu, tunggu sampai check-out.")
        if status_baru == "perawatan" and self._punya_reservasi_aktif(id_kamar=id_kamar):
            return _gagal(f"Kamar {id_kamar} masih punya reservasi aktif, tidak bisa masuk perawatan.")
        kamar.status = status_baru
        return _ok(f"Status kamar {id_kamar} sekarang '{status_baru}'.", kamar)

    def kamar_tersedia(self, checkin, checkout, tipe=None):
        """Daftar kamar yang bebas pada rentang tanggal tertentu.
        Hasil: Hasil(data=list Kamar)."""
        masuk, keluar, error = self._baca_tanggal(checkin, checkout)
        if error:
            return _gagal(error)
        tipe = str(tipe).strip().lower() if tipe else None
        hasil = []
        for kamar in self.daftar_kamar():
            if kamar.status == "perawatan":
                continue
            if tipe and kamar.tipe.lower() != tipe:
                continue
            if self._kamar_bebas(kamar.id_kamar, masuk, keluar):
                hasil.append(kamar)
        return _ok(f"{len(hasil)} kamar tersedia.", hasil)

    # ==================================================================
    # 2. TAMU  (Hash Table)
    # ==================================================================
    def tambah_tamu(self, id_tamu, nama, no_hp, email):
        id_tamu, nama = _norm(id_tamu), str(nama).strip()
        no_hp, email = str(no_hp).strip(), str(email).strip()
        if not id_tamu or not nama:
            return _gagal("ID tamu dan nama wajib diisi.")
        if not _hp_valid(no_hp):
            return _gagal("No. HP harus 8-15 digit angka (boleh diawali +).")
        if not _email_valid(email):
            return _gagal("Format email tidak valid.")
        tamu = Tamu(id_tamu, nama, no_hp, email)
        if not self.tamu.insert(tamu):
            return _gagal(f"ID tamu {id_tamu} sudah terdaftar.")
        return _ok(f"Tamu {id_tamu} ({nama}) berhasil ditambahkan.", tamu)

    def cari_tamu(self, id_tamu):
        """Hasil: objek Tamu atau None."""
        return self.tamu.search(id_tamu)

    def hapus_tamu(self, id_tamu):
        id_tamu = _norm(id_tamu)
        if self.cari_tamu(id_tamu) is None:
            return _gagal(f"Tamu {id_tamu} tidak ditemukan.")
        if self._punya_reservasi_aktif(id_tamu=id_tamu):
            return _gagal(f"Tamu {id_tamu} masih punya reservasi aktif, tidak bisa dihapus.")
        self.tamu.delete(id_tamu)
        return _ok(f"Tamu {id_tamu} dihapus.")

    def daftar_tamu(self):
        """Semua tamu, terurut berdasarkan ID. Hasil: list."""
        semua = [t for bucket in self.tamu.buckets for t in bucket]
        return sorted(semua, key=lambda t: t.id_tamu)

    # ==================================================================
    # 3. RESERVASI  (validasi lengkap)
    # ==================================================================
    def buat_reservasi(self, id_tamu, id_kamar, checkin, checkout):
        id_tamu, id_kamar = _norm(id_tamu), _norm(id_kamar)

        if self.cari_tamu(id_tamu) is None:
            return _gagal(f"Tamu {id_tamu} belum terdaftar. Daftarkan dulu di menu Kelola Tamu.")
        kamar = self.cari_kamar(id_kamar)
        if kamar is None:
            return _gagal(f"Kamar {id_kamar} tidak ditemukan.")
        masuk, keluar, error = self._baca_tanggal(checkin, checkout)
        if error:
            return _gagal(error)
        if kamar.status == "perawatan":
            return _gagal(f"Kamar {id_kamar} sedang dalam perawatan.")
        if not self._kamar_bebas(id_kamar, masuk, keluar):
            return _gagal(f"Kamar {id_kamar} tidak tersedia pada {masuk} s/d {keluar}.")

        try:
            reservasi = Reservasi(self._id_reservasi_baru(), id_tamu, id_kamar,
                                  masuk.isoformat(), keluar.isoformat())
        except ValueError as pesan:
            return _gagal(str(pesan))

        self.reservasi_array.append(reservasi)
        self.reservasi_bst.insert(reservasi.id_reservasi, reservasi)
        self._catat(id_tamu, reservasi.id_reservasi,
                    f"Membuat reservasi kamar {id_kamar} ({reservasi.checkin} -> {reservasi.checkout})")
        return _ok(f"Reservasi {reservasi.id_reservasi} berhasil dibuat "
                   f"({reservasi.hitung_malam()} malam).", reservasi)

    def cari_reservasi(self, id_reservasi):
        """Cari lewat BST. Hasil: objek Reservasi atau None."""
        return self.reservasi_bst.search(_norm(id_reservasi))

    def daftar_reservasi(self, status=None, id_tamu=None, id_kamar=None):
        """Daftar reservasi (urut ID), bisa difilter. Hasil: list."""
        status = str(status).strip().title() if status else None
        id_tamu = _norm(id_tamu) if id_tamu else None
        id_kamar = _norm(id_kamar) if id_kamar else None
        hasil = []
        for r in self.reservasi_bst.inorder():
            if status and r.status.title() != status:
                continue
            if id_tamu and r.id_tamu != id_tamu:
                continue
            if id_kamar and r.id_kamar != id_kamar:
                continue
            hasil.append(r)
        return hasil

    def ubah_tanggal_reservasi(self, id_reservasi, checkin_baru, checkout_baru):
        reservasi = self.cari_reservasi(id_reservasi)
        if reservasi is None:
            return _gagal(f"Reservasi {_norm(id_reservasi)} tidak ditemukan.")
        if not reservasi.bisa_diubah():
            return _gagal(f"Reservasi berstatus '{reservasi.status}', tanggal tidak dapat diubah.")
        masuk, keluar, error = self._baca_tanggal(checkin_baru, checkout_baru)
        if error:
            return _gagal(error)
        if not self._kamar_bebas(reservasi.id_kamar, masuk, keluar, reservasi.id_reservasi):
            return _gagal(f"Kamar {reservasi.id_kamar} tidak tersedia pada {masuk} s/d {keluar}.")
        reservasi.ubah_tanggal(masuk.isoformat(), keluar.isoformat())
        self._catat(reservasi.id_tamu, reservasi.id_reservasi,
                    f"Mengubah tanggal menjadi {reservasi.checkin} -> {reservasi.checkout}")
        return _ok(f"Tanggal reservasi {reservasi.id_reservasi} diubah.", reservasi)

    # ---------- batalkan + undo (Stack) ----------
    def batalkan_reservasi(self, id_reservasi):
        reservasi = self.cari_reservasi(id_reservasi)
        if reservasi is None:
            return _gagal(f"Reservasi {_norm(id_reservasi)} tidak ditemukan.")
        if not reservasi.bisa_dibatalkan():
            return _gagal(f"Reservasi berstatus '{reservasi.status}', tidak dapat dibatalkan "
                          "(hanya yang berstatus Dipesan).")
        if reservasi.dalam_antrean:
            self.antrean.keluarkan_dari_antrean(reservasi.id_reservasi)
            reservasi.dalam_antrean = False
        reservasi.ubah_status("Dibatalkan")
        self.undo_batal.push(reservasi)
        self._catat(reservasi.id_tamu, reservasi.id_reservasi, "Membatalkan reservasi")
        return _ok(f"Reservasi {reservasi.id_reservasi} dibatalkan.", reservasi)

    def undo_pembatalan(self):
        """Kembalikan pembatalan terakhir (LIFO). Jika kamarnya sudah dipesan orang lain
        pada tanggal itu, undo gagal dan pembatalan tersebut dilepas dari tumpukan."""
        reservasi = self.undo_batal.pop()
        if reservasi is None:
            return _gagal("Tidak ada pembatalan yang bisa di-undo.")
        if reservasi.status != "Dibatalkan":
            return _gagal(f"Reservasi {reservasi.id_reservasi} sudah tidak berstatus Dibatalkan.")
        kamar = self.cari_kamar(reservasi.id_kamar)
        if kamar is None or kamar.status == "perawatan":
            return _gagal(f"Undo gagal: kamar {reservasi.id_kamar} sudah tidak tersedia.")
        if self.cari_tamu(reservasi.id_tamu) is None:
            return _gagal(f"Undo gagal: tamu {reservasi.id_tamu} sudah tidak terdaftar.")
        masuk, keluar = parse_tanggal(reservasi.checkin), parse_tanggal(reservasi.checkout)
        if not self._kamar_bebas(reservasi.id_kamar, masuk, keluar, reservasi.id_reservasi):
            return _gagal(f"Undo gagal: kamar {reservasi.id_kamar} sudah dipesan tamu lain "
                          "pada tanggal tersebut.")
        reservasi.ubah_status("Dipesan")
        self._catat(reservasi.id_tamu, reservasi.id_reservasi, "Undo pembatalan (kembali Dipesan)")
        return _ok(f"Pembatalan {reservasi.id_reservasi} di-undo, status kembali Dipesan.", reservasi)

    def jumlah_undo(self):
        return self.undo_batal.ukuran()

    # ==================================================================
    # 4. RIWAYAT TAMU  (Linked List)
    # ==================================================================
    def riwayat_tamu(self, id_tamu):
        """Semua aktivitas satu tamu, urut waktu. Hasil: list RiwayatAktivitas."""
        id_tamu = _norm(id_tamu)
        return [r for r in self.riwayat.traversal() if r.id_tamu == id_tamu]

    def riwayat_semua(self):
        return list(self.riwayat.traversal())

    # ==================================================================
    # 5. ANTREAN CHECK-IN (Queue), CHECK-OUT, TRANSAKSI, PEMBAYARAN
    # ==================================================================
    def daftar_antrean_checkin(self, id_reservasi):
        reservasi = self.cari_reservasi(id_reservasi)
        if reservasi is None:
            return _gagal(f"Reservasi {_norm(id_reservasi)} tidak ditemukan.")
        if not reservasi.bisa_checkin():
            return _gagal(f"Reservasi berstatus '{reservasi.status}', tidak bisa masuk antrean check-in.")
        if reservasi.dalam_antrean:
            return _gagal(f"Reservasi {reservasi.id_reservasi} sudah ada di antrean.")
        tamu_antre = self.antrean.daftar(reservasi.id_reservasi, reservasi.id_tamu,
                                         self.waktu_fn()[-8:])
        reservasi.dalam_antrean = True
        self._catat(reservasi.id_tamu, reservasi.id_reservasi,
                    f"Masuk antrean check-in (nomor {tamu_antre.no_antrean})")
        return _ok(f"Reservasi {reservasi.id_reservasi} masuk antrean nomor "
                   f"{tamu_antre.no_antrean}, posisi {self.antrean.posisi(reservasi.id_reservasi)}.",
                   tamu_antre)

    def lihat_antrean(self):
        """Isi antrean dari depan ke belakang. Hasil: list AntrianCheckin."""
        isi = []
        simpul = self.antrean.antrean.depan
        while simpul is not None:
            isi.append(simpul.data)
            simpul = simpul.berikutnya
        return isi

    def proses_checkin(self):
        """Layani tamu terdepan di antrean (FIFO) -> status reservasi 'Check-in'."""
        depan = self.antrean.lihat_terdepan()
        if depan is None:
            return _gagal("Antrean check-in kosong.")

        reservasi = self.cari_reservasi(depan.id_reservasi)
        if reservasi is None or not reservasi.bisa_checkin():
            self.antrean.panggil_berikutnya()      # buang data yang tidak valid
            return _gagal(f"Reservasi {depan.id_reservasi} tidak valid untuk check-in, dikeluarkan dari antrean.")

        kamar = self.cari_kamar(reservasi.id_kamar)
        if kamar is None or kamar.status != "tersedia":
            status = kamar.status if kamar else "tidak ada"
            return _gagal(f"Kamar {reservasi.id_kamar} belum siap (status: {status}). "
                          f"Tamu {reservasi.id_tamu} tetap di depan antrean.")

        self.antrean.panggil_berikutnya()
        reservasi.ubah_status("Check-in")
        reservasi.dalam_antrean = False
        kamar.status = "terisi"
        self._catat(reservasi.id_tamu, reservasi.id_reservasi,
                    f"Check-in di kamar {kamar.id_kamar}")
        return _ok(f"Check-in berhasil: tamu {reservasi.id_tamu} masuk kamar {kamar.id_kamar}.",
                   reservasi)

    def checkout(self, id_reservasi):
        """Check-out: status 'Selesai', kamar kembali tersedia, transaksi dibuat otomatis."""
        reservasi = self.cari_reservasi(id_reservasi)
        if reservasi is None:
            return _gagal(f"Reservasi {_norm(id_reservasi)} tidak ditemukan.")
        if not reservasi.bisa_checkout():
            return _gagal(f"Reservasi berstatus '{reservasi.status}', hanya yang berstatus "
                          "Check-in yang bisa check-out.")
        kamar = self.cari_kamar(reservasi.id_kamar)
        if kamar is None:
            return _gagal(f"Kamar {reservasi.id_kamar} tidak ditemukan.")

        reservasi.ubah_status("Selesai")
        kamar.status = "tersedia"

        self._no_transaksi += 1
        transaksi = Transaksi(f"TRX{self._no_transaksi:05d}", reservasi.id_reservasi,
                              reservasi.hitung_malam() * kamar.harga)
        self.transaksi_array.append(transaksi)
        self._catat(reservasi.id_tamu, reservasi.id_reservasi,
                    f"Check-out, tagihan {transaksi.id_transaksi} sebesar {transaksi.total}")
        return _ok(f"Check-out berhasil. Tagihan {transaksi.id_transaksi}: "
                   f"{reservasi.hitung_malam()} malam x {kamar.harga} = {transaksi.total}.",
                   transaksi)

    def cari_transaksi(self, id_transaksi):
        idx = self.transaksi_array.find_index(
            lambda t: t.id_transaksi == _norm(id_transaksi))
        return self.transaksi_array.get(idx) if idx != -1 else None

    def transaksi_reservasi(self, id_reservasi):
        idx = self.transaksi_array.find_index(
            lambda t: t.id_reservasi == _norm(id_reservasi))
        return self.transaksi_array.get(idx) if idx != -1 else None

    def daftar_transaksi(self, status=None):
        status = str(status).strip().lower() if status else None
        return [t for t in self.transaksi_array if not status or t.status == status]

    def bayar(self, id_transaksi, metode):
        transaksi = self.cari_transaksi(id_transaksi)
        if transaksi is None:
            return _gagal(f"Transaksi {_norm(id_transaksi)} tidak ditemukan.")
        metode = str(metode).strip().lower()
        if metode not in METODE_BAYAR:
            return _gagal("Metode pembayaran harus salah satu dari: " + ", ".join(METODE_BAYAR))
        if transaksi.status == "lunas":
            return _gagal(f"Transaksi {transaksi.id_transaksi} sudah lunas.")
        transaksi.metode_pembayaran = metode
        transaksi.status = "lunas"
        reservasi = self.cari_reservasi(transaksi.id_reservasi)
        if reservasi is not None:
            self._catat(reservasi.id_tamu, reservasi.id_reservasi,
                        f"Membayar {transaksi.id_transaksi} ({transaksi.total}) via {metode}")
        return _ok(f"Pembayaran {transaksi.id_transaksi} sebesar {transaksi.total} "
                   f"via {metode} berhasil. Status: lunas.", transaksi)

    # ==================================================================
    # 6. PETA AREA HOTEL  (Graph)
    # ==================================================================
    def _cocokkan_area(self, nama):
        """Cari nama area tanpa peduli huruf besar/kecil. Hasil: nama asli atau None."""
        nama = str(nama).strip().lower()
        for area in self.peta.adjacency:
            if area.lower() == nama:
                return area
        return None

    def daftar_area(self):
        return list(self.peta.adjacency.keys())

    def peta_sebagai_daftar(self):
        """Hasil: list (area, [tetangga, ...])."""
        return [(area, list(tetangga)) for area, tetangga in self.peta.adjacency.items()]

    def rute_bfs(self, mulai):
        area = self._cocokkan_area(mulai)
        if area is None:
            return _gagal(f"Area '{str(mulai).strip()}' tidak ditemukan.")
        urutan = self.peta.bfs(area)
        return _ok("Urutan BFS: " + " -> ".join(urutan), urutan)

    def rute_dfs(self, mulai):
        area = self._cocokkan_area(mulai)
        if area is None:
            return _gagal(f"Area '{str(mulai).strip()}' tidak ditemukan.")
        urutan = self.peta.dfs(area)
        return _ok("Urutan DFS: " + " -> ".join(urutan), urutan)

    def tambah_jalur(self, area1, area2):
        area1, area2 = str(area1).strip(), str(area2).strip()
        if not area1 or not area2:
            return _gagal("Nama area wajib diisi.")
        if area1.lower() == area2.lower():
            return _gagal("Jalur harus menghubungkan dua area yang berbeda.")
        # pakai nama yang sudah ada bila cocok, supaya tidak muncul area kembar
        area1 = self._cocokkan_area(area1) or area1
        area2 = self._cocokkan_area(area2) or area2
        self.peta.tambah_jalur(area1, area2)
        return _ok(f"Jalur {area1} <-> {area2} ditambahkan.")

    # ==================================================================
    # RINGKASAN
    # ==================================================================
    def ringkasan(self):
        """Angka ringkas kondisi sistem. Hasil: dict."""
        per_status = {}
        for r in self.reservasi_array:
            per_status[r.status] = per_status.get(r.status, 0) + 1
        lunas = [t for t in self.transaksi_array if t.status == "lunas"]
        return {
            "kamar": self.kamar_array.size(),
            "kamar_terisi": sum(1 for k in self.kamar_array if k.status == "terisi"),
            "tamu": self.tamu.jumlah_data,
            "reservasi": self.reservasi_array.size(),
            "reservasi_per_status": per_status,
            "antrean_checkin": self.antrean.jumlah_menunggu(),
            "transaksi": self.transaksi_array.size(),
            "transaksi_belum_dibayar": self.transaksi_array.size() - len(lunas),
            "pendapatan_lunas": sum(t.total for t in lunas),
            "catatan_riwayat": self.riwayat.ukuran(),
            "undo_tersedia": self.undo_batal.ukuran(),
        }
