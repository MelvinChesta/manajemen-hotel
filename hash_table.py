"""
hash_table.py
Bagian Anggota 2 (Hairul)
Struktur data: Hash Table dengan Separate Chaining.
Dipakai untuk Menu 2 (Kelola Tamu) dan Menu 7 (Demo Collision).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Tamu:
    id_tamu: str
    nama: str
    no_hp: str
    email: str

    def __str__(self):
        return (
            f"ID: {self.id_tamu} | Nama: {self.nama} | "
            f"No. HP: {self.no_hp} | Email: {self.email}"
        )


class HashTable:
    def __init__(self, kapasitas=8, batas_load_factor=0.75, auto_resize=True):
        if kapasitas < 1:
            raise ValueError("Kapasitas minimal 1.")
        self.kapasitas = kapasitas
        self.batas_load_factor = batas_load_factor
        self.auto_resize = auto_resize
        self.buckets = [[] for _ in range(kapasitas)]
        self.jumlah_data = 0

    @staticmethod
    def _normalisasi(id_tamu):
        """Samakan format ID (spasi dibuang, huruf besar) seperti di Reservasi."""
        return str(id_tamu).strip().upper()

    def hash(self, key):
        nilai = 0
        for karakter in str(key):
            nilai = (nilai * 31 + ord(karakter)) % self.kapasitas
        return nilai

    def insert(self, tamu):
        if not isinstance(tamu, Tamu):
            raise TypeError("Data harus berupa objek Tamu.")

        tamu.id_tamu = self._normalisasi(tamu.id_tamu)
        indeks = self.hash(tamu.id_tamu)
        for data in self.buckets[indeks]:
            if data.id_tamu == tamu.id_tamu:
                return False

        self.buckets[indeks].append(tamu)
        self.jumlah_data += 1

        if self.auto_resize and self.load_factor() > self.batas_load_factor:
            self.resize()
        return True

    def search(self, id_tamu):
        id_tamu = self._normalisasi(id_tamu)
        indeks = self.hash(id_tamu)
        for tamu in self.buckets[indeks]:
            if tamu.id_tamu == id_tamu:
                return tamu
        return None

    def delete(self, id_tamu):
        id_tamu = self._normalisasi(id_tamu)
        indeks = self.hash(id_tamu)
        for posisi, tamu in enumerate(self.buckets[indeks]):
            if tamu.id_tamu == id_tamu:
                del self.buckets[indeks][posisi]
                self.jumlah_data -= 1
                return True
        return False

    def load_factor(self):
        return self.jumlah_data / self.kapasitas

    def jumlah_collision(self):
        return sum(max(0, len(bucket) - 1) for bucket in self.buckets)

    def resize(self, kapasitas_baru=None):
        if kapasitas_baru is None:
            kapasitas_baru = self.kapasitas * 2
        if kapasitas_baru <= self.kapasitas:
            raise ValueError("Kapasitas baru harus lebih besar.")

        data_lama = [t for bucket in self.buckets for t in bucket]
        self.kapasitas = kapasitas_baru
        self.buckets = [[] for _ in range(self.kapasitas)]
        self.jumlah_data = 0

        for tamu in data_lama:
            self.buckets[self.hash(tamu.id_tamu)].append(tamu)
            self.jumlah_data += 1

    def tampilkan_bucket(self):
        for i, bucket in enumerate(self.buckets):
            isi = ", ".join(t.id_tamu for t in bucket) or "(kosong)"
            print(f"Bucket {i}: {isi}")

    def tampilkan_statistik(self):
        print(f"Kapasitas        : {self.kapasitas}")
        print(f"Jumlah data      : {self.jumlah_data}")
        print(f"Load factor      : {self.load_factor():.2f}")
        print(f"Jumlah collision : {self.jumlah_collision()}")


def menu_kelola_tamu(tabel_tamu):
    """Function untuk dipanggil dari Menu 2 pada main.py kelompok."""
    while True:
        print("\n========== MENU 2: KELOLA TAMU ==========")
        print("1. Tambah data tamu")
        print("2. Cari data tamu")
        print("3. Hapus data tamu")
        print("4. Tampilkan semua tamu")
        print("0. Kembali")
        pilih = input("Pilih: ").strip()

        if pilih == "1":
            id_tamu = input("ID tamu: ").strip()
            nama = input("Nama: ").strip()
            no_hp = input("No. HP: ").strip()
            email = input("Email: ").strip()
            if not all((id_tamu, nama, no_hp, email)):
                print("Semua data harus diisi.")
            elif tabel_tamu.insert(Tamu(id_tamu, nama, no_hp, email)):
                print("Data tamu berhasil ditambahkan.")
            else:
                print("ID tamu sudah terdaftar.")

        elif pilih == "2":
            id_tamu = input("Masukkan ID tamu: ").strip()
            hasil = tabel_tamu.search(id_tamu)
            print(hasil if hasil else "Data tamu tidak ditemukan.")

        elif pilih == "3":
            id_tamu = input("Masukkan ID tamu: ").strip()
            print("Data berhasil dihapus." if tabel_tamu.delete(id_tamu)
                  else "Data tamu tidak ditemukan.")

        elif pilih == "4":
            semua = [t for bucket in tabel_tamu.buckets for t in bucket]
            if not semua:
                print("Belum ada data tamu.")
            else:
                for nomor, tamu in enumerate(semua, 1):
                    print(f"{nomor}. {tamu}")

        elif pilih == "0":
            return

        else:
            print("Pilihan tidak valid.")


def menu_demo_collision(tabel_tamu):
    """Function untuk dipanggil dari Menu 7 pada main.py kelompok."""
    while True:
        print("\n====== MENU 7: DEMO COLLISION ======")
        print("1. Statistik Hash Table tamu")
        print("2. Tampilkan bucket")
        print("3. Simulasi collision dan resizing")
        print("0. Kembali")
        pilih = input("Pilih: ").strip()

        if pilih == "1":
            tabel_tamu.tampilkan_statistik()
        elif pilih == "2":
            tabel_tamu.tampilkan_bucket()
        elif pilih == "3":
            # Tabel demo terpisah supaya data tamu asli tidak berubah.
            demo = HashTable(kapasitas=5, auto_resize=False)
            for i in range(1, 9):
                demo.insert(Tamu(f"T{i:03}", f"Tamu Demo {i}",
                                 f"080000000{i}", f"demo{i}@contoh.com"))
            print("\nSebelum resizing:")
            demo.tampilkan_statistik()
            demo.tampilkan_bucket()

            kapasitas_awal = demo.kapasitas
            demo.resize()
            print(f"\nSetelah resizing: kapasitas {kapasitas_awal} -> {demo.kapasitas}")
            demo.tampilkan_statistik()
            demo.tampilkan_bucket()
            print("Simulasi selesai. Data tamu utama tidak berubah.")
        elif pilih == "0":
            return
        else:
            print("Pilihan tidak valid.")
