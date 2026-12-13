
"""
main.py  -  TAHAP 7: MENU CLI

Hanya lapisan tampilan: membaca input, memvalidasinya, memanggil fungsi dari
hotel_system.py, lalu mencetak hasilnya. Tidak ada aturan bisnis di sini.

Jalankan dari folder hotel_reservasi:   python main.py
"""

from hotel_system import HotelSystem, METODE_BAYAR
from models import STATUS_RESERVASI
from data_simulasi import isi_data_simulasi
from struktur_data.hash_table import menu_demo_collision
from utils import parse_tanggal


# ======================================================================
# FUNGSI BANTU INPUT (memvalidasi: tidak boleh kosong, harus angka, dst.)
# ======================================================================
def input_teks(prompt, boleh_kosong=False):
    while True:
        isi = input(prompt).strip()
        if isi or boleh_kosong:
            return isi
        print("  ! Input tidak boleh kosong.")


def input_angka(prompt, minimal=None, maksimal=None):
    while True:
        isi = input(prompt).strip()
        try:
            angka = int(isi)
        except ValueError:
            print("  ! Harus berupa angka bulat.")
            continue
        if minimal is not None and angka < minimal:
            print(f"  ! Angka minimal {minimal}.")
        elif maksimal is not None and angka > maksimal:
            print(f"  ! Angka maksimal {maksimal}.")
        else:
            return angka


def input_tanggal(prompt):
    while True:
        isi = input(prompt + " (YYYY-MM-DD): ").strip()
        if parse_tanggal(isi) is not None:
            return isi
        print("  ! Format tanggal harus YYYY-MM-DD, contoh 2026-12-25.")


def input_pilihan(prompt, pilihan):
    """Minta salah satu dari 'pilihan' (tidak peka huruf besar/kecil)."""
    daftar = {p.lower(): p for p in pilihan}
    while True:
        isi = input(f"{prompt} [{'/'.join(pilihan)}]: ").strip().lower()
        if isi in daftar:
            return daftar[isi]
        print("  ! Pilihan tidak valid.")


def konfirmasi(prompt):
    return input_pilihan(prompt, ("y", "n")) == "y"


# ======================================================================
# FUNGSI BANTU TAMPILAN
# ======================================================================
def tampilkan_hasil(hasil):
    print(("  [OK] " if hasil.ok else "  [GAGAL] ") + hasil.pesan)


def tampilkan_daftar(daftar, judul, per_halaman=15):
    print(f"\n--- {judul} ({len(daftar)} data) ---")
    if not daftar:
        print("  (kosong)")
        return
    for nomor, item in enumerate(daftar, 1):
        print(f"{nomor:>3}. {item}")
        if nomor % per_halaman == 0 and nomor < len(daftar):
            lanjut = input("  -- Enter = lanjut, q = berhenti: ").strip().lower()
            if lanjut == "q":
                print(f"  ... {len(daftar) - nomor} data lainnya tidak ditampilkan.")
                return


def jalankan_submenu(hotel, judul, opsi):
    """opsi = list (label, fungsi). Fungsi dipanggil dengan argumen hotel."""
    while True:
        print(f"\n========== {judul} ==========")
        for nomor, (label, _) in enumerate(opsi, 1):
            print(f"{nomor}. {label}")
        print("0. Kembali")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            return
        if pilih.isdigit() and 1 <= int(pilih) <= len(opsi):
            opsi[int(pilih) - 1][1](hotel)
        else:
            print("  ! Pilihan tidak valid.")


# ======================================================================
# MENU 1: KELOLA KAMAR
# ======================================================================
def kamar_tambah(hotel):
    id_kamar = input_teks("ID kamar (mis. K101): ")
    tipe = input_teks("Tipe kamar (mis. Standard/Deluxe/Suite): ")
    harga = input_angka("Harga per malam: ", minimal=1)
    tampilkan_hasil(hotel.tambah_kamar(id_kamar, tipe, harga))


def kamar_cari(hotel):
    kamar = hotel.cari_kamar(input_teks("ID kamar: "))
    print(kamar if kamar else "  Kamar tidak ditemukan.")


def kamar_hapus(hotel):
    tampilkan_hasil(hotel.hapus_kamar(input_teks("ID kamar yang dihapus: ")))


def kamar_ubah_status(hotel):
    id_kamar = input_teks("ID kamar: ")
    status = input_pilihan("Status baru", ("tersedia", "perawatan"))
    tampilkan_hasil(hotel.ubah_status_kamar(id_kamar, status))


def kamar_tampilkan(hotel):
    tampilkan_daftar(
        hotel.daftar_kamar(),
        "Semua Kamar (status tersedia, terisi, atau perawatan)",
    )


def kamar_cek_tersedia(hotel):
    checkin = input_tanggal("Tanggal check-in")
    checkout = input_tanggal("Tanggal check-out")
    hasil = hotel.kamar_tersedia(checkin, checkout)
    tampilkan_hasil(hasil)
    if hasil.ok:
        tampilkan_daftar(hasil.data, "Kamar Tersedia")


def menu_kamar(hotel):
    jalankan_submenu(hotel, "MENU 1: KELOLA KAMAR", [
        ("Tambah kamar", kamar_tambah),
        ("Cari kamar", kamar_cari),
        ("Hapus kamar", kamar_hapus),
        ("Ubah status kamar (tersedia/perawatan)", kamar_ubah_status),
        ("Tampilkan semua kamar dan statusnya", kamar_tampilkan),
        ("Cek kamar tersedia pada tanggal tertentu", kamar_cek_tersedia),
    ])


# ======================================================================
# MENU 2: KELOLA TAMU
# ======================================================================
def tamu_tambah(hotel):
    id_tamu = input_teks("ID tamu (mis. T001): ")
    nama = input_teks("Nama: ")
    no_hp = input_teks("No. HP: ")
    email = input_teks("Email: ")
    tampilkan_hasil(hotel.tambah_tamu(id_tamu, nama, no_hp, email))


def tamu_cari(hotel):
    tamu = hotel.cari_tamu(input_teks("ID tamu: "))
    print(tamu if tamu else "  Tamu tidak ditemukan.")


def tamu_hapus(hotel):
    tampilkan_hasil(hotel.hapus_tamu(input_teks("ID tamu yang dihapus: ")))


def tamu_tampilkan(hotel):
    tampilkan_daftar(hotel.daftar_tamu(), "Daftar Tamu (urut ID)")


def tamu_riwayat(hotel):
    id_tamu = input_teks("ID tamu: ")
    if hotel.cari_tamu(id_tamu) is None:
        print("  Tamu tidak ditemukan.")
        return
    tampilkan_daftar(hotel.riwayat_tamu(id_tamu), f"Riwayat Tamu {id_tamu.upper()} (Linked List)")


def menu_tamu(hotel):
    jalankan_submenu(hotel, "MENU 2: KELOLA TAMU", [
        ("Tambah tamu", tamu_tambah),
        ("Cari tamu", tamu_cari),
        ("Hapus tamu", tamu_hapus),
        ("Tampilkan semua tamu", tamu_tampilkan),
        ("Lihat riwayat aktivitas tamu", tamu_riwayat),
    ])


# ======================================================================
# MENU 3: RESERVASI
# ======================================================================
def reservasi_buat(hotel):
    id_tamu = input_teks("ID tamu: ")
    if hotel.cari_tamu(id_tamu) is None:
        print("  [GAGAL] Tamu belum terdaftar. Daftarkan dulu di Menu 2.")
        return
    checkin = input_tanggal("Tanggal check-in")
    checkout = input_tanggal("Tanggal check-out")
    tersedia = hotel.kamar_tersedia(checkin, checkout)
    if not tersedia.ok:
        tampilkan_hasil(tersedia)
        return
    if not tersedia.data:
        print("  [GAGAL] Tidak ada kamar tersedia pada tanggal tersebut.")
        return
    tampilkan_daftar(tersedia.data, "Kamar Tersedia")
    id_kamar = input_teks("Pilih ID kamar: ")
    tampilkan_hasil(hotel.buat_reservasi(id_tamu, id_kamar, checkin, checkout))


def reservasi_tampilkan(hotel):
    print("Filter: 1) Semua  2) Berdasarkan status  3) Berdasarkan tamu")
    pilih = input_angka("Pilih: ", 1, 3)
    if pilih == 1:
        daftar, judul = hotel.daftar_reservasi(), "Semua Reservasi"
    elif pilih == 2:
        status = input_pilihan("Status", STATUS_RESERVASI)
        daftar, judul = hotel.daftar_reservasi(status=status), f"Reservasi {status}"
    else:
        id_tamu = input_teks("ID tamu: ")
        daftar, judul = hotel.daftar_reservasi(id_tamu=id_tamu), f"Reservasi Tamu {id_tamu.upper()}"
    tampilkan_daftar(daftar, judul)


def reservasi_cari(hotel):
    reservasi = hotel.cari_reservasi(input_teks("ID reservasi: "))
    if reservasi is None:
        print("  Reservasi tidak ditemukan.")
        return
    print(reservasi)
    print(f"  Lama menginap: {reservasi.hitung_malam()} malam"
          f" | Di antrean: {'ya' if reservasi.dalam_antrean else 'tidak'}")


def reservasi_ubah_tanggal(hotel):
    id_reservasi = input_teks("ID reservasi: ")
    checkin = input_tanggal("Tanggal check-in baru")
    checkout = input_tanggal("Tanggal check-out baru")
    tampilkan_hasil(hotel.ubah_tanggal_reservasi(id_reservasi, checkin, checkout))


def reservasi_batalkan(hotel):
    id_reservasi = input_teks("ID reservasi yang dibatalkan: ")
    if konfirmasi(f"Yakin batalkan {id_reservasi.upper()}?"):
        tampilkan_hasil(hotel.batalkan_reservasi(id_reservasi))
    else:
        print("  Dibatalkan oleh pengguna.")


def reservasi_undo(hotel):
    print(f"  Pembatalan yang bisa di-undo: {hotel.jumlah_undo()}")
    tampilkan_hasil(hotel.undo_pembatalan())


def menu_reservasi(hotel):
    jalankan_submenu(hotel, "MENU 3: RESERVASI", [
        ("Buat reservasi", reservasi_buat),
        ("Tampilkan reservasi", reservasi_tampilkan),
        ("Cari reservasi", reservasi_cari),
        ("Ubah tanggal reservasi", reservasi_ubah_tanggal),
        ("Batalkan reservasi", reservasi_batalkan),
        ("Undo pembatalan terakhir (Stack)", reservasi_undo),
    ])


# ======================================================================
# MENU 4: ANTREAN CHECK-IN & CHECK-OUT
# ======================================================================
def antrean_daftar(hotel):
    tampilkan_hasil(hotel.daftar_antrean_checkin(input_teks("ID reservasi: ")))


def antrean_lihat(hotel):
    tampilkan_daftar(hotel.lihat_antrean(), "Antrean Check-in (depan -> belakang)")


def antrean_proses(hotel):
    depan = hotel.antrean.lihat_terdepan()
    if depan is not None:
        print(f"  Tamu terdepan: {depan}")
    tampilkan_hasil(hotel.proses_checkin())


def checkout(hotel):
    tampilkan_hasil(hotel.checkout(input_teks("ID reservasi: ")))


def menu_checkin_checkout(hotel):
    jalankan_submenu(hotel, "MENU 4: ANTREAN CHECK-IN & CHECK-OUT", [
        ("Daftarkan reservasi ke antrean check-in", antrean_daftar),
        ("Lihat antrean check-in", antrean_lihat),
        ("Proses check-in tamu terdepan", antrean_proses),
        ("Check-out", checkout),
    ])


# ======================================================================
# MENU 5: PETA AREA HOTEL
# ======================================================================
def peta_tampilkan(hotel):
    print("\n--- PETA AREA HOTEL ---")
    for area, tetangga in hotel.peta_sebagai_daftar():
        print(f"{area} -> {', '.join(tetangga) if tetangga else '(belum ada jalur)'}")


def _pilih_area_mulai(hotel):
    print("  Area tersedia:", ", ".join(hotel.daftar_area()))
    return input_teks("Mulai dari area: ")


def peta_bfs(hotel):
    tampilkan_hasil(hotel.rute_bfs(_pilih_area_mulai(hotel)))


def peta_dfs(hotel):
    tampilkan_hasil(hotel.rute_dfs(_pilih_area_mulai(hotel)))


def peta_tambah_jalur(hotel):
    area1 = input_teks("Area pertama: ")
    area2 = input_teks("Area kedua: ")
    tampilkan_hasil(hotel.tambah_jalur(area1, area2))


def menu_peta(hotel):
    jalankan_submenu(hotel, "MENU 5: PETA AREA HOTEL", [
        ("Tampilkan peta area", peta_tampilkan),
        ("Telusuri dengan BFS", peta_bfs),
        ("Telusuri dengan DFS", peta_dfs),
        ("Tambah jalur antar area", peta_tambah_jalur),
    ])


# ======================================================================
# MENU 6: TRANSAKSI & PEMBAYARAN
# ======================================================================
def transaksi_tampilkan(hotel):
    print("Filter: 1) Semua  2) Belum dibayar  3) Lunas")
    pilih = input_angka("Pilih: ", 1, 3)
    status = {1: None, 2: "belum dibayar", 3: "lunas"}[pilih]
    tampilkan_daftar(hotel.daftar_transaksi(status), "Daftar Transaksi")


def transaksi_cari(hotel):
    transaksi = hotel.cari_transaksi(input_teks("ID transaksi (mis. TRX00001): "))
    print(transaksi if transaksi else "  Transaksi tidak ditemukan.")


def transaksi_bayar(hotel):
    id_transaksi = input_teks("ID transaksi: ")
    metode = input_pilihan("Metode pembayaran", METODE_BAYAR)
    tampilkan_hasil(hotel.bayar(id_transaksi, metode))


def menu_transaksi(hotel):
    jalankan_submenu(hotel, "MENU 6: TRANSAKSI & PEMBAYARAN", [
        ("Tampilkan transaksi", transaksi_tampilkan),
        ("Cari transaksi", transaksi_cari),
        ("Bayar transaksi", transaksi_bayar),
    ])


# ======================================================================
# MENU 7: DEMO COLLISION (dari hash_table.py)
# ======================================================================
def menu_collision(hotel):
    menu_demo_collision(hotel.tamu)


# ======================================================================
# MENU 8: RINGKASAN
# ======================================================================
def _cetak_ringkasan(data):
    print(f"  Kamar        : {data['kamar']} (terisi: {data['kamar_terisi']})")
    print(f"  Tamu         : {data['tamu']}")
    status = ", ".join(f"{k}: {v}" for k, v in sorted(data["reservasi_per_status"].items()))
    print(f"  Reservasi    : {data['reservasi']} ({status})")
    print(f"  Antrean      : {data['antrean_checkin']} menunggu check-in")
    print(f"  Transaksi    : {data['transaksi']} (belum dibayar: {data['transaksi_belum_dibayar']})")
    print(f"  Pendapatan   : Rp {data['pendapatan_lunas']:,}".replace(",", "."))
    print(f"  Riwayat      : {data['catatan_riwayat']} catatan | Undo tersedia: {data['undo_tersedia']}")


def menu_ringkasan(hotel):
    print("\n========== MENU 8: RINGKASAN SISTEM ==========")
    _cetak_ringkasan(hotel.ringkasan())


# ======================================================================
# MENU UTAMA
# ======================================================================
MENU_UTAMA = [
    ("1", "Kelola Kamar", menu_kamar),
    ("2", "Kelola Tamu", menu_tamu),
    ("3", "Reservasi", menu_reservasi),
    ("4", "Antrean Check-in & Check-out", menu_checkin_checkout),
    ("5", "Peta Area Hotel", menu_peta),
    ("6", "Transaksi & Pembayaran", menu_transaksi),
    ("7", "Demo Collision Hash Table", menu_collision),
    ("8", "Ringkasan Sistem", menu_ringkasan),
]


def main():
    hotel = HotelSystem()
    data_awal = isi_data_simulasi(hotel)
    print("=" * 50)
    print("   SISTEM MANAJEMEN RESERVASI HOTEL")
    print("=" * 50)
    # print(
    #     "Data simulasi siap digunakan: "
    #     f"{data_awal['kamar']} kamar ({data_awal['kamar_terisi']} terisi), "
    #     f"{data_awal['tamu']} tamu, dan {data_awal['reservasi']} reservasi."
    # )
    # print("Data sudah tersedia tanpa perlu menambahkannya melalui menu.")

    while True:
        print("\n---------------- MENU UTAMA ----------------")
        for kode, label, _ in MENU_UTAMA:
            print(f"{kode}. {label}")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        if pilih == "0":
            print("Terima kasih. Sampai jumpa!")
            return
        for kode, _, fungsi in MENU_UTAMA:
            if pilih == kode:
                fungsi(hotel)
                break
        else:
            print("  ! Pilihan tidak valid.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
