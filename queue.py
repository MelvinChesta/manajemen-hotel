from .linked_list import Simpul

# ======================================================================
# QUEUE - antrean, prinsip FIFO (First In First Out)
# Yang datang duluan dilayani duluan.
# ======================================================================
class Queue:
    def __init__(self):
        self.depan = None          # simpul paling depan (dilayani duluan)
        self.belakang = None       # simpul paling belakang (antre terakhir)
        self.jumlah_data = 0

    def enqueue(self, data_baru):
        """Masukkan data ke belakang antrean. Waktu: O(1)."""
        simpul_baru = Simpul(data_baru)
        if self.belakang is None:              # antrean masih kosong
            self.depan = simpul_baru
            self.belakang = simpul_baru
        else:
            self.belakang.berikutnya = simpul_baru
            self.belakang = simpul_baru
        self.jumlah_data += 1

    def dequeue(self):
        """Ambil dan hapus data paling depan. Waktu: O(1).
        Hasil: data terdepan, atau None jika antrean kosong."""
        if self.kosong():
            return None
        data_diambil = self.depan.data
        self.depan = self.depan.berikutnya     # antrean maju satu simpul
        if self.depan is None:                 # antrean jadi kosong
            self.belakang = None
        self.jumlah_data -= 1
        return data_diambil

    def front(self):
        """Lihat data paling depan tanpa menghapusnya. Waktu: O(1)."""
        if self.kosong():
            return None
        return self.depan.data

    def display(self, judul="Queue"):
        print(f"--- {judul} (depan -> belakang, {self.jumlah_data} data) ---")
        if self.kosong():
            print("  (kosong)")
            return
        nomor = 1
        simpul_sekarang = self.depan
        while simpul_sekarang is not None:
            print(f"  {nomor}. {simpul_sekarang.data}")
            simpul_sekarang = simpul_sekarang.berikutnya
            nomor += 1

    def kosong(self):
        return self.depan is None

    def ukuran(self):
        return self.jumlah_data
