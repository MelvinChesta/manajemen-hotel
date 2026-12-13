# ======================================================================
# SIMPUL (NODE) - satu kotak penyimpan data
# ======================================================================
class Simpul:
    """Satu simpul menyimpan sebuah data dan penunjuk ke simpul berikutnya."""

    def __init__(self, data):
        self.data = data           # isi simpul (bisa Reservasi, Tamu, dll.)
        self.berikutnya = None     # penunjuk ke simpul sesudahnya (None = tidak ada)


# ======================================================================
# LINKED LIST - rantai simpul dari kepala sampai ekor
# ======================================================================
class LinkedList:
    def __init__(self):
        self.kepala = None         # simpul pertama
        self.ekor = None           # simpul terakhir
        self.jumlah_data = 0       # banyaknya data dalam list

    # ---------- INSERT (tambah data) ----------
    def insert_awal(self, data_baru):
        """Tambah data di posisi paling depan. Waktu: O(1)."""
        simpul_baru = Simpul(data_baru)
        simpul_baru.berikutnya = self.kepala   # simpul baru menunjuk ke kepala lama
        self.kepala = simpul_baru              # simpul baru jadi kepala
        if self.ekor is None:                  # kalau list tadinya kosong
            self.ekor = simpul_baru
        self.jumlah_data += 1

    def insert_akhir(self, data_baru):
        """Tambah data di posisi paling belakang. Waktu: O(1) karena ada 'ekor'."""
        simpul_baru = Simpul(data_baru)
        if self.ekor is None:                  # list masih kosong
            self.kepala = simpul_baru
            self.ekor = simpul_baru
        else:
            self.ekor.berikutnya = simpul_baru # ekor lama menunjuk simpul baru
            self.ekor = simpul_baru            # simpul baru jadi ekor
        self.jumlah_data += 1

    # ---------- SEARCH (cari data) ----------
    def search(self, syarat_pencarian):
        """Cari data pertama yang cocok. Waktu: O(n).

        syarat_pencarian = fungsi yang menerima data dan menjawab True/False.
        Contoh: daftar.search(lambda r: r.id_reservasi == "R001")
        Hasil : data yang ditemukan, atau None jika tidak ada.
        """
        simpul_sekarang = self.kepala
        while simpul_sekarang is not None:
            if syarat_pencarian(simpul_sekarang.data):
                return simpul_sekarang.data
            simpul_sekarang = simpul_sekarang.berikutnya
        return None

    # ---------- DELETE (hapus data) ----------
    def delete(self, syarat_hapus):
        """Hapus data pertama yang cocok. Waktu: O(n).
        Hasil: True jika berhasil dihapus, False jika data tidak ditemukan."""
        simpul_sebelumnya = None
        simpul_sekarang = self.kepala

        while simpul_sekarang is not None:
            if syarat_hapus(simpul_sekarang.data):
                if simpul_sebelumnya is None:
                    # yang dihapus adalah kepala
                    self.kepala = simpul_sekarang.berikutnya
                else:
                    # lewati simpul yang dihapus
                    simpul_sebelumnya.berikutnya = simpul_sekarang.berikutnya

                if simpul_sekarang is self.ekor:
                    # yang dihapus adalah ekor, ekor mundur satu simpul
                    self.ekor = simpul_sebelumnya

                self.jumlah_data -= 1
                return True

            simpul_sebelumnya = simpul_sekarang
            simpul_sekarang = simpul_sekarang.berikutnya
        return False

    def hapus_awal(self):
        """Hapus dan kembalikan data paling depan. Waktu: O(1)."""
        if self.kepala is None:
            return None
        data_dihapus = self.kepala.data
        self.kepala = self.kepala.berikutnya
        if self.kepala is None:                # list jadi kosong
            self.ekor = None
        self.jumlah_data -= 1
        return data_dihapus

    # ---------- TRAVERSAL (telusuri semua data) ----------
    def traversal(self):
        """Telusuri dari kepala ke ekor; menghasilkan data satu per satu."""
        simpul_sekarang = self.kepala
        while simpul_sekarang is not None:
            yield simpul_sekarang.data
            simpul_sekarang = simpul_sekarang.berikutnya

    def display(self, judul="Linked List"):
        print(f"--- {judul} ({self.jumlah_data} data) ---")
        if self.kosong():
            print("  (kosong)")
            return
        nomor = 1
        for data in self.traversal():
            print(f"  {nomor}. {data}")
            nomor += 1

    # ---------- PEMBANTU ----------
    def kosong(self):
        return self.kepala is None

    def ukuran(self):
        return self.jumlah_data
