from .linked_list import Simpul

# ======================================================================
# STACK - tumpukan, prinsip LIFO (Last In First Out)
# Data terakhir yang masuk adalah data pertama yang keluar.
# ======================================================================
class Stack:
    def __init__(self):
        self.puncak = None         # simpul paling atas tumpukan
        self.jumlah_data = 0

    def push(self, data_baru):
        """Taruh data di puncak tumpukan. Waktu: O(1)."""
        simpul_baru = Simpul(data_baru)
        simpul_baru.berikutnya = self.puncak   # menunjuk ke puncak lama
        self.puncak = simpul_baru              # jadi puncak baru
        self.jumlah_data += 1

    def pop(self):
        """Ambil dan hapus data di puncak. Waktu: O(1).
        Hasil: data puncak, atau None jika stack kosong."""
        if self.kosong():
            return None
        data_diambil = self.puncak.data
        self.puncak = self.puncak.berikutnya   # puncak turun satu simpul
        self.jumlah_data -= 1
        return data_diambil

    def peek(self):
        """Lihat data di puncak tanpa menghapusnya. Waktu: O(1)."""
        if self.kosong():
            return None
        return self.puncak.data

    def display(self, judul="Stack"):
        print(f"--- {judul} (puncak di paling atas, {self.jumlah_data} data) ---")
        if self.kosong():
            print("  (kosong)")
            return
        simpul_sekarang = self.puncak
        while simpul_sekarang is not None:
            print(f"  | {simpul_sekarang.data}")
            simpul_sekarang = simpul_sekarang.berikutnya

    def kosong(self):
        return self.puncak is None

    def ukuran(self):
        return self.jumlah_data
