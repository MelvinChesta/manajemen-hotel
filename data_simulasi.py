"""
data_simulasi.py  -  TAHAP 6: DATA SIMULASI

Membuat data contoh dalam jumlah besar (default: 100 tamu, 40 kamar, 120 reservasi,
ditambah transaksi dan riwayat) dengan memanggil fungsi-fungsi dari hotel_system.py.
Jadi data simulasi melewati validasi yang sama dengan input manual.

Seed tetap -> hasil SELALU sama setiap dijalankan (ID, nama, tanggal, status, dan jam).
"""

import random
from datetime import date, datetime, timedelta

SEED_DEFAULT = 2026
TANGGAL_ACUAN = date(2026, 12, 6)

NAMA_DEPAN = ["Andi", "Budi", "Citra", "Dewi", "Eko", "Fitri", "Gilang", "Hana", "Indra",
              "Joko", "Kiki", "Lestari", "Maya", "Nanda", "Omar", "Putri", "Qori", "Rani",
              "Sari", "Tono", "Umar", "Vina", "Wawan", "Yanti", "Zaki"]
NAMA_BELAKANG = ["Pratama", "Saputra", "Wijaya", "Lestari", "Hidayat", "Kusuma", "Nugroho",
                 "Santoso", "Rahayu", "Firmansyah", "Permata", "Susanto", "Maulana",
                 "Anggraini", "Setiawan", "Purnama"]

# (tipe, harga per malam)
TIPE_KAMAR = {
    "Standard": 350000,
    "Deluxe": 550000,
    "Family": 700000,
    "Suite": 900000,
}


def _tipe_untuk_nomor(nomor):
    """Nomor kamar 1-4 Standard, 5-7 Deluxe, 8-9 Family, 10 Suite."""
    if nomor <= 4:
        return "Standard"
    if nomor <= 7:
        return "Deluxe"
    if nomor <= 9:
        return "Family"
    return "Suite"


def _buat_jam_palsu():
    """Jam buatan yang maju 1 menit tiap dipanggil, supaya catatan riwayat ikut tetap."""
    jam = {"sekarang": datetime(2026, 12, 1, 8, 0, 0)}

    def waktu():
        jam["sekarang"] += timedelta(minutes=1)
        return jam["sekarang"].strftime("%Y-%m-%d %H:%M:%S")
    return waktu


def isi_data_simulasi(hotel, seed=SEED_DEFAULT, jumlah_tamu=100,
                      jumlah_kamar=40, jumlah_reservasi=120):
    """Isi objek HotelSystem dengan data simulasi. Hasil: dict ringkasan jumlah data.

    Dipanggil pada sistem yang masih kosong. Kalau sudah ada data dengan ID yang sama,
    data tersebut dilewati (ditolak validasi) dan dihitung di 'gagal'.
    """
    rng = random.Random(seed)
    waktu_asli = hotel.waktu_fn
    hotel.waktu_fn = _buat_jam_palsu()
    gagal = 0

    try:
        # ---------- 1. kamar ----------
        for i in range(jumlah_kamar):
            lantai, nomor = i // 10 + 1, i % 10 + 1
            tipe = _tipe_untuk_nomor(nomor)
            if not hotel.tambah_kamar(f"K{lantai}{nomor:02d}", tipe, TIPE_KAMAR[tipe]):
                gagal += 1

        # ---------- 2. tamu ----------
        daftar_id_tamu = []
        for i in range(1, jumlah_tamu + 1):
            nama = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}"
            id_tamu = f"T{i:03d}"
            no_hp = "08" + "".join(str(rng.randint(0, 9)) for _ in range(10))
            email = f"{nama.lower().replace(' ', '.')}{i}@contoh.com"
            if hotel.tambah_tamu(id_tamu, nama, no_hp, email):
                daftar_id_tamu.append(id_tamu)
            else:
                gagal += 1

        daftar_id_kamar = [k.id_kamar for k in hotel.daftar_kamar()]
        if not daftar_id_tamu or not daftar_id_kamar:
            ringkasan = hotel.ringkasan()
            ringkasan["gagal"] = gagal
            ringkasan["seed"] = seed
            return ringkasan

        # ---------- 3. reservasi (acak, dilewati kalau bentrok tanggal) ----------
        reservasi_baru = []
        percobaan, batas = 0, jumlah_reservasi * 30
        while len(reservasi_baru) < jumlah_reservasi and percobaan < batas:
            percobaan += 1
            masuk = TANGGAL_ACUAN + timedelta(days=rng.randint(-45, 45))
            keluar = masuk + timedelta(days=rng.randint(1, 6))
            hasil = hotel.buat_reservasi(rng.choice(daftar_id_tamu),
                                         rng.choice(daftar_id_kamar),
                                         masuk.isoformat(), keluar.isoformat())
            if hasil:
                reservasi_baru.append(hasil.data)
            else:
                gagal += 1

        # ---------- 4. jalani siklus hidup tiap reservasi, urut tanggal check-in ----------
        sedang_menginap = []     # reservasi yang tanggalnya mencakup "hari ini"
        masa_depan = []          # reservasi yang belum dimulai
        urut = sorted(reservasi_baru, key=lambda r: (r.checkin, r.id_reservasi))

        for r in urut:
            masuk = date.fromisoformat(r.checkin)
            keluar = date.fromisoformat(r.checkout)
            undian = rng.random()

            if keluar <= TANGGAL_ACUAN:                     # sudah lewat
                if undian < 0.15:
                    hotel.batalkan_reservasi(r.id_reservasi)
                else:
                    hotel.daftar_antrean_checkin(r.id_reservasi)
                    hotel.proses_checkin()
                    hotel.checkout(r.id_reservasi)
                    if rng.random() < 0.80:                 # sisanya sengaja belum dibayar
                        transaksi = hotel.transaksi_reservasi(r.id_reservasi)
                        hotel.bayar(transaksi.id_transaksi,
                                    rng.choice(("tunai", "transfer", "kartu")))
            elif masuk <= TANGGAL_ACUAN:                    # sedang menginap
                sedang_menginap.append(r)
            else:                                           # akan datang
                if undian < 0.15:
                    hotel.batalkan_reservasi(r.id_reservasi)
                else:
                    masa_depan.append(r)

        # tamu yang sedang menginap: sudah check-in, belum check-out
        for r in sedang_menginap:
            hotel.daftar_antrean_checkin(r.id_reservasi)
            hotel.proses_checkin()

        # beberapa tamu masa depan menunggu di antrean check-in (kamar berbeda-beda)
        kamar_terpakai = set()
        for r in masa_depan:
            kamar = hotel.cari_kamar(r.id_kamar)
            if len(kamar_terpakai) >= 5:
                break
            if kamar.status == "tersedia" and r.id_kamar not in kamar_terpakai:
                if hotel.daftar_antrean_checkin(r.id_reservasi):
                    kamar_terpakai.add(r.id_kamar)

        ringkasan = hotel.ringkasan()
        ringkasan["gagal"] = gagal
        ringkasan["seed"] = seed
        return ringkasan
    finally:
        hotel.waktu_fn = waktu_asli


if __name__ == "__main__":
    from hotel_system import HotelSystem
    sistem = HotelSystem()
    hasil_ringkasan = isi_data_simulasi(sistem)
    for kunci, nilai in hasil_ringkasan.items():
        print(f"{kunci:25}: {nilai}")
