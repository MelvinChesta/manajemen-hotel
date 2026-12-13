# =====================================================================
# 1. ARRAY DINAMIS
# =====================================================================
class ArrayDinamis:
    def __init__(self):
        self._capacity = 2                        # jumlah kotak tersedia
        self._size = 0                            # jumlah kotak terisi
        self._data = [None] * self._capacity      # kotak penyimpanan

    # ---------- pembantu internal ----------
    def _resize(self):
        capacity_baru = self._capacity * 2        # kapasitas dilipatgandakan
        data_baru = [None] * capacity_baru
        for i in range(self._size):
            data_baru[i] = self._data[i]
        self._data = data_baru
        self._capacity = capacity_baru

    def _cek_index(self, index):
        if index < 0 or index >= self._size:      # aturan: 0 sampai size-1
            raise IndexError(f"Indeks {index} tidak valid (0 sampai {self._size - 1})")

    # ---------- operasi utama (sesuai Tabel 2.5 laporan) ----------
    def append(self, item):
        if self._size == self._capacity:
            self._resize()
        self._data[self._size] = item
        self._size += 1

    def get(self, index):
        self._cek_index(index)
        return self._data[index]

    def set(self, index, item):
        self._cek_index(index)
        self._data[index] = item

    def remove_at(self, index):
        self._cek_index(index)
        item = self._data[index]
        for i in range(index, self._size - 1):    # geser ke kiri menutup lubang
            self._data[i] = self._data[i + 1]
        self._data[self._size - 1] = None
        self._size -= 1
        return item                               # dikembalikan, berguna untuk undo

    def display(self):
        if self._size == 0:
            print("(kosong)")
            return
        for i in range(self._size):
            item = self._data[i]
            teks = item.info() if hasattr(item, "info") else item
            print(f"{i} : {teks}")

    # ---------- tambahan agar mudah dipakai di banyak fitur ----------
    def size(self):
        return self._size

    def capacity(self):
        return self._capacity

    def is_empty(self):
        return self._size == 0

    def insert_at(self, index, item):
        """Sisipkan di posisi tertentu (index boleh sama dengan size = tambah di akhir)."""
        if index < 0 or index > self._size:
            raise IndexError("Indeks tidak valid")
        if self._size == self._capacity:
            self._resize()
        for i in range(self._size, index, -1):    # geser ke kanan membuka ruang
            self._data[i] = self._data[i - 1]
        self._data[index] = item
        self._size += 1

    def find_index(self, cocok):
        """Cari indeks pertama yang memenuhi fungsi 'cocok(item)'. -1 jika tidak ada."""
        for i in range(self._size):
            if cocok(self._data[i]):
                return i
        return -1

    def __len__(self):
        return self._size

    def __getitem__(self, index):
        return self.get(index)

    def __iter__(self):
        for i in range(self._size):
            yield self._data[i]
