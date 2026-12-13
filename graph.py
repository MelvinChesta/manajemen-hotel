"""
graph.py
Bagian Anggota 2 (Hairul)
Struktur data: Graph dengan adjacency list.
Dipakai untuk Menu 5 (Peta Area Hotel).
Menyediakan BFS dan DFS. Function menu_peta_area() dipanggil dari main.py.
"""

from collections import deque


class Graph:
    def __init__(self):
        self.adjacency = {}

    def tambah_area(self, nama_area):
        if nama_area not in self.adjacency:
            self.adjacency[nama_area] = []

    def tambah_jalur(self, area1, area2):
        """Menambahkan jalur dua arah antararea."""
        self.tambah_area(area1)
        self.tambah_area(area2)
        if area2 not in self.adjacency[area1]:
            self.adjacency[area1].append(area2)
        if area1 not in self.adjacency[area2]:
            self.adjacency[area2].append(area1)

    def tampilkan_graph(self):
        print("\n--- PETA AREA HOTEL ---")
        if not self.adjacency:
            print("Belum ada area.")
            return
        for area, tetangga in self.adjacency.items():
            tujuan = ", ".join(tetangga) if tetangga else "(belum ada jalur)"
            print(f"{area} -> {tujuan}")

    def bfs(self, mulai):
        """Breadth First Search menggunakan Queue."""
        if mulai not in self.adjacency:
            return []
        dikunjungi = {mulai}
        antrean = deque([mulai])
        hasil = []

        while antrean:
            area = antrean.popleft()
            hasil.append(area)
            for tetangga in self.adjacency[area]:
                if tetangga not in dikunjungi:
                    dikunjungi.add(tetangga)
                    antrean.append(tetangga)
        return hasil

    def dfs(self, mulai):
        """Depth First Search menggunakan Stack."""
        if mulai not in self.adjacency:
            return []
        dikunjungi = set()
        stack = [mulai]
        hasil = []

        while stack:
            area = stack.pop()
            if area in dikunjungi:
                continue
            dikunjungi.add(area)
            hasil.append(area)

            # Dibalik agar urutan kunjungan mengikuti urutan daftar tetangga.
            for tetangga in reversed(self.adjacency[area]):
                if tetangga not in dikunjungi:
                    stack.append(tetangga)
        return hasil


def buat_peta_hotel():
    """Membuat contoh peta area hotel; bisa diganti sesuai rancangan kelompok."""
    graph = Graph()
    jalur = [
        ("Lobby", "Resepsionis"),
        ("Lobby", "Taman"),
        ("Resepsionis", "Restoran"),
        ("Resepsionis", "Lift"),
        ("Taman", "Kolam Renang"),
        ("Lift", "Lantai 2"),
        ("Lift", "Lantai 3"),
        ("Restoran", "Ruang Meeting"),
        ("Kolam Renang", "Spa"),
    ]
    for area1, area2 in jalur:
        graph.tambah_jalur(area1, area2)
    return graph


def menu_peta_area(graph=None):
    """Function untuk dipanggil dari Menu 5 pada main.py kelompok."""
    if graph is None:
        graph = buat_peta_hotel()

    while True:
        print("\n========== MENU 5: PETA AREA HOTEL ==========")
        print("1. Tampilkan peta area")
        print("2. Telusuri area dengan BFS")
        print("3. Telusuri area dengan DFS")
        print("0. Kembali")
        pilih = input("Pilih: ").strip()

        if pilih == "1":
            graph.tampilkan_graph()
        elif pilih == "2":
            mulai = input("Mulai dari area: ").strip()
            hasil = graph.bfs(mulai)
            print("Urutan BFS:", " -> ".join(hasil) if hasil else "Area tidak ditemukan.")
        elif pilih == "3":
            mulai = input("Mulai dari area: ").strip()
            hasil = graph.dfs(mulai)
            print("Urutan DFS:", " -> ".join(hasil) if hasil else "Area tidak ditemukan.")
        elif pilih == "0":
            return graph
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    peta = buat_peta_hotel()
    peta.tampilkan_graph()
    print("BFS:", " -> ".join(peta.bfs("Lobby")))
    print("DFS:", " -> ".join(peta.dfs("Lobby")))
