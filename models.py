from datetime import datetime

from utils import parse_tanggal
from struktur_data.linked_list import LinkedList
from struktur_data.queue import Queue
from struktur_data.stack import Stack
# Satu-satunya class Tamu ada di hash_table.py (dipakai HashTable).
# Di-import di sini supaya tetap bisa dipakai lewat "from models import Tamu".
from struktur_data.hash_table import Tamu  # noqa: F401


# Nilai status yang sah (tulis persis seperti ini, huruf besar-kecil harus sama)
STATUS_RESERVASI = ("Dipesan", "Check-in", "Selesai", "Dibatalkan")

# Perpindahan status yang diperbolehkan:  status_sekarang -> {status_tujuan, ...}
# "Dibatalkan -> Dipesan" dipakai oleh fitur UNDO pembatalan.
ALUR_STATUS = {
    "Dipesan": ("Check-in", "Dibatalkan"),
    "Check-in": ("Selesai",),
    "Selesai": (),
    "Dibatalkan": ("Dipesan",),
}


# ======================================================================
# MODEL: Reservasi
# ======================================================================
class Reservasi:
    """ADT Reservasi: satu pemesanan kamar oleh seorang tamu.

    Atribut
        id_reservasi : teks, unik, contoh "R00001"
        id_tamu      : teks, ID Tamu pemesan (hanya ID, bukan objek Tamu)
        id_kamar     : teks, ID Kamar yang dipesan (hanya ID, bukan objek Kamar)
        checkin      : teks tanggal "YYYY-MM-DD"
        checkout     : teks tanggal "YYYY-MM-DD", harus setelah checkin
        status       : salah satu dari STATUS_RESERVASI
        dalam_antrean: True jika reservasi sudah berada di antrean check-in

    Siklus status:  Dipesan -> Check-in -> Selesai
                    Dipesan -> Dibatalkan (dan kembali ke Dipesan lewat undo)
    """

    def __init__(self, id_reservasi, id_tamu, id_kamar, checkin, checkout, status="Dipesan"):
        id_reservasi = str(id_reservasi).strip().upper()
        id_tamu = str(id_tamu).strip().upper()
        id_kamar = str(id_kamar).strip().upper()
        if not id_reservasi or not id_tamu or not id_kamar:
            raise ValueError("ID reservasi, ID tamu, dan ID kamar wajib diisi.")
        if status not in STATUS_RESERVASI:
            raise ValueError("Status harus salah satu dari: " + ", ".join(STATUS_RESERVASI))
        self._cek_tanggal(checkin, checkout)

        self.id_reservasi = id_reservasi
        self.id_tamu = id_tamu
        self.id_kamar = id_kamar
        self.checkin = checkin.strip()
        self.checkout = checkout.strip()
        self.status = status
        self.dalam_antrean = False

    # ---------- validasi ----------
    @staticmethod
    def _cek_tanggal(checkin, checkout):
        masuk, keluar = parse_tanggal(checkin), parse_tanggal(checkout)
        if masuk is None or keluar is None:
            raise ValueError("Format tanggal harus YYYY-MM-DD.")
        if keluar <= masuk:
            raise ValueError("Tanggal check-out harus setelah check-in.")

    # ---------- perhitungan ----------
    def hitung_malam(self):
        """Jumlah malam menginap (checkout - checkin)."""
        return (parse_tanggal(self.checkout) - parse_tanggal(self.checkin)).days

    def malam(self):
        """Nama lama dari hitung_malam(), dipertahankan agar hotel_system.py tetap jalan."""
        return self.hitung_malam()

    # ---------- pemeriksaan status (tidak mengubah data) ----------
    def bisa_dibatalkan(self):
        return self.status == "Dipesan"

    def bisa_diubah(self):
        return self.status == "Dipesan"

    def bisa_checkin(self):
        return self.status == "Dipesan"

    def bisa_checkout(self):
        return self.status == "Check-in"

    # ---------- perubahan data ----------
    def ubah_status(self, status_baru):
        """Ganti status sesuai ALUR_STATUS. Melempar ValueError bila tidak diperbolehkan."""
        if status_baru not in STATUS_RESERVASI:
            raise ValueError("Status tidak dikenal: " + str(status_baru))
        if status_baru not in ALUR_STATUS[self.status]:
            raise ValueError(f"Status tidak boleh berubah dari '{self.status}' ke '{status_baru}'.")
        self.status = status_baru

    def ubah_tanggal(self, checkin_baru, checkout_baru):
        """Ganti tanggal menginap. Hanya untuk reservasi berstatus Dipesan."""
        if not self.bisa_diubah():
            raise ValueError(f"Reservasi berstatus '{self.status}', tanggal tidak dapat diubah.")
        self._cek_tanggal(checkin_baru, checkout_baru)
        self.checkin, self.checkout = checkin_baru.strip(), checkout_baru.strip()

    # ---------- tampilan ----------
    def __str__(self):
        return (f"{self.id_reservasi:<7} {self.id_tamu:<6} {self.id_kamar:<5} "
                f"{self.checkin} -> {self.checkout}  {self.status}")

    def __repr__(self):
        return (f"Reservasi({self.id_reservasi!r}, {self.id_tamu!r}, {self.id_kamar!r}, "
                f"{self.checkin!r}, {self.checkout!r}, {self.status!r})")


class Kamar:
    def __init__(self, id_kamar, tipe, harga, status="tersedia"):
        self.id_kamar = id_kamar
        self.tipe = tipe
        self.harga = harga
        self.status = status

    def __str__(self):
        return (
            f"ID Kamar: {self.id_kamar} | Tipe: {self.tipe} | "
            f"Harga: {self.harga} | Status: {self.status}"
        )


class Transaksi:
    def __init__(
        self, id_transaksi, id_reservasi, total,
        metode_pembayaran="belum ditentukan",
        status="belum dibayar"
    ):
        self.id_transaksi = id_transaksi
        self.id_reservasi = id_reservasi
        self.total = total
        self.metode_pembayaran = metode_pembayaran
        self.status = status

    def __str__(self):
        return (
            f"ID Transaksi: {self.id_transaksi} | "
            f"ID Reservasi: {self.id_reservasi} | "
            f"Total: {self.total} | "
            f"Metode: {self.metode_pembayaran} | Status: {self.status}"
        )


class Area:
    def __init__(self, kode_area, nama_area, deskripsi=""):
        self.kode_area = kode_area
        self.nama_area = nama_area
        self.deskripsi = deskripsi

    def __str__(self):
        return (
            f"Kode Area: {self.kode_area} | "
            f"Nama Area: {self.nama_area} | "
            f"Deskripsi: {self.deskripsi}"
        )


# ======================================================================
# MODEL: satu tamu di dalam antrean check-in
# ======================================================================
class AntrianCheckin:
    def __init__(self, no_antrean, id_reservasi, id_tamu, waktu_daftar,
                 status="menunggu"):
        self.no_antrean = no_antrean        # nomor urut antre, contoh: 1, 2, 3
        self.id_reservasi = id_reservasi    # menghubungkan ke Reservasi
        self.id_tamu = id_tamu              # menghubungkan ke Tamu
        self.waktu_daftar = waktu_daftar    # jam saat tamu daftar antre
        self.status = status                # "menunggu" atau "dipanggil"

    def __str__(self):
        return (
            f"Antrean #{self.no_antrean} | Reservasi: {self.id_reservasi} | "
            f"Tamu: {self.id_tamu} | Daftar: {self.waktu_daftar} | "
            f"Status: {self.status}"
        )

    __repr__ = __str__  # supaya rapi saat berada di dalam Stack (tuple)


# ======================================================================
# PENGELOLA ANTREAN
# ======================================================================
class ManajemenAntrean:
    def __init__(self):
        self.antrean = Queue()          # tamu yang menunggu (FIFO)
        self.riwayat = LinkedList()     # tamu yang sudah dipanggil (urut waktu)
        self.tumpukan_undo = Stack()    # aksi terakhir untuk dibatalkan (LIFO)
        self.nomor_terakhir = 0         # penghitung nomor antrean

    # ---------- pembantu ----------
    def _cari(self, id_reservasi):
        """Cari tamu di antrean dengan menelusuri simpul dari depan."""
        simpul_sekarang = self.antrean.depan
        while simpul_sekarang is not None:
            if simpul_sekarang.data.id_reservasi == id_reservasi:
                return simpul_sekarang.data
            simpul_sekarang = simpul_sekarang.berikutnya
        return None

    def _keluarkan(self, id_reservasi):
        """Keluarkan satu tamu dari tengah antrean tanpa mengubah urutan lainnya.
        Caranya: pindahkan semua ke antrean baru kecuali tamu itu. Waktu: O(n)."""
        antrean_baru = Queue()
        tamu_ditemukan = None
        while not self.antrean.kosong():
            tamu = self.antrean.dequeue()
            if tamu.id_reservasi == id_reservasi:
                tamu_ditemukan = tamu
            else:
                antrean_baru.enqueue(tamu)
        self.antrean = antrean_baru
        return tamu_ditemukan

    def _taruh_di_depan(self, tamu):
        """Kembalikan tamu ke urutan paling depan (dipakai oleh undo). O(n)."""
        antrean_baru = Queue()
        antrean_baru.enqueue(tamu)
        while not self.antrean.kosong():
            antrean_baru.enqueue(self.antrean.dequeue())
        self.antrean = antrean_baru

    # ---------- fitur utama ----------
    def daftar(self, id_reservasi, id_tamu, waktu_daftar=None):
        """Tamu masuk ke belakang antrean (enqueue)."""
        id_reservasi = str(id_reservasi).strip().upper()
        id_tamu = str(id_tamu).strip().upper()
        if not id_reservasi or not id_tamu:
            raise ValueError("ID reservasi dan ID tamu wajib diisi.")
        if self._cari(id_reservasi) is not None:
            raise ValueError(f"Reservasi {id_reservasi} sudah ada di antrean.")

        if waktu_daftar is None:
            waktu_daftar = datetime.now().strftime("%H:%M:%S")

        self.nomor_terakhir += 1
        tamu = AntrianCheckin(self.nomor_terakhir, id_reservasi, id_tamu,
                              waktu_daftar)
        self.antrean.enqueue(tamu)
        self.tumpukan_undo.push(("DAFTAR", tamu))
        return tamu

    def panggil_berikutnya(self):
        """Panggil tamu terdepan (dequeue). None jika antrean kosong."""
        tamu = self.antrean.dequeue()
        if tamu is None:
            return None
        tamu.status = "dipanggil"
        self.riwayat.insert_akhir(tamu)
        self.tumpukan_undo.push(("PANGGIL", tamu))
        return tamu

    def undo_terakhir(self):
        """Batalkan aksi terakhir (pop). Hasil: teks penjelasan, atau None
        jika tidak ada aksi yang bisa dibatalkan."""
        aksi = self.tumpukan_undo.pop()
        if aksi is None:
            return None
        jenis_aksi, tamu = aksi

        if jenis_aksi == "DAFTAR":
            self._keluarkan(tamu.id_reservasi)
            return f"Undo daftar: {tamu.id_reservasi} dikeluarkan dari antrean."

        # jenis_aksi == "PANGGIL"
        self.riwayat.delete(lambda t: t is tamu)
        tamu.status = "menunggu"
        self._taruh_di_depan(tamu)
        return f"Undo panggilan: {tamu.id_reservasi} kembali ke urutan depan."

    def keluarkan_dari_antrean(self, id_reservasi):
        """Keluarkan satu tamu dari antrean (mis. reservasinya dibatalkan).
        Hasil: True jika tamu ada di antrean dan berhasil dikeluarkan."""
        id_reservasi = str(id_reservasi).strip().upper()
        return self._keluarkan(id_reservasi) is not None

    # ---------- informasi ----------
    def lihat_terdepan(self):
        return self.antrean.front()

    def posisi(self, id_reservasi):
        """Urutan tamu di antrean (1 = paling depan). None jika tidak ada."""
        id_reservasi = str(id_reservasi).strip().upper()
        nomor_urut = 1
        simpul_sekarang = self.antrean.depan
        while simpul_sekarang is not None:
            if simpul_sekarang.data.id_reservasi == id_reservasi:
                return nomor_urut
            simpul_sekarang = simpul_sekarang.berikutnya
            nomor_urut += 1
        return None

    def jumlah_menunggu(self):
        return self.antrean.ukuran()

    def kosong(self):
        return self.antrean.kosong()

    def tampilkan(self):
        self.antrean.display("Antrean Check-in")

    def tampilkan_riwayat(self):
        self.riwayat.display("Riwayat Tamu Dipanggil")

    def tampilkan_aksi_terakhir(self):
        self.tumpukan_undo.display("Aksi Terakhir (untuk undo)")


# ======================================================================
# DEMO
# ======================================================================
def jalankan_demo():
    hotel = ManajemenAntrean()

    print("=== 1. QUEUE: tamu daftar antre (enqueue) ===")
    for id_reservasi, id_tamu, jam in [("R001", "T01", "08:00:00"),
                                       ("R002", "T02", "08:05:00"),
                                       ("R003", "T03", "08:10:00")]:
        hotel.daftar(id_reservasi, id_tamu, jam)
    hotel.tampilkan()

    print("\n=== 2. Validasi: daftar dua kali ===")
    try:
        hotel.daftar("R002", "T02")
    except ValueError as pesan_error:
        print("Ditolak:", pesan_error)

    print("\n=== 3. Posisi dan tamu terdepan ===")
    print("Posisi R003:", hotel.posisi("R003"))
    print("Terdepan   :", hotel.lihat_terdepan())

    print("\n=== 4. QUEUE + LINKED LIST: panggil tamu (FIFO) ===")
    print("Dipanggil:", hotel.panggil_berikutnya())
    hotel.tampilkan()
    hotel.tampilkan_riwayat()

    print("\n=== 5. STACK: undo aksi terakhir (LIFO) ===")
    hotel.tampilkan_aksi_terakhir()
    print(hotel.undo_terakhir())     # membatalkan panggilan R001
    print(hotel.undo_terakhir())     # membatalkan pendaftaran R003
    hotel.tampilkan()
    hotel.tampilkan_riwayat()


if __name__ == "__main__":
    jalankan_demo()
