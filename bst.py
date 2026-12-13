from .dynamic_array import ArrayDinamis


class BSTNode:
    def __init__(self, key, value):
        self.key = key          # kunci pencarian (mis. id_kamar)
        self.value = value      # objek yang disimpan (mis. objek Kamar)
        self.kiri = None
        self.kanan = None


class BST:
    def __init__(self):
        self.root = None
        self._size = 0

    # ---------- INSERT ----------
    def insert(self, key, value):
        """Return True jika berhasil, False jika key sudah ada (ID tidak boleh ganda)."""
        if self.search_node(key) is not None:
            return False
        self.root = self._insert(self.root, key, value)
        self._size += 1
        return True

    def _insert(self, node, key, value):
        if node is None:
            return BSTNode(key, value)
        if key < node.key:
            node.kiri = self._insert(node.kiri, key, value)
        else:
            node.kanan = self._insert(node.kanan, key, value)
        return node

    # ---------- SEARCH ----------
    def search_node(self, key):
        node = self.root
        while node is not None:
            if key == node.key:
                return node
            node = node.kiri if key < node.key else node.kanan
        return None

    def search(self, key):
        """Return objek yang tersimpan, atau None jika tidak ditemukan."""
        node = self.search_node(key)
        return node.value if node is not None else None

    # ---------- DELETE ----------
    def delete(self, key):
        """Return True jika berhasil dihapus, False jika key tidak ada."""
        if self.search_node(key) is None:
            return False
        self.root = self._delete(self.root, key)
        self._size -= 1
        return True

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.kiri = self._delete(node.kiri, key)
        elif key > node.key:
            node.kanan = self._delete(node.kanan, key)
        else:
            if node.kiri is None:                 # 0 atau 1 anak (kanan)
                return node.kanan
            if node.kanan is None:                # 1 anak (kiri)
                return node.kiri
            pengganti = node.kanan                # 2 anak: pakai penerus inorder
            while pengganti.kiri is not None:
                pengganti = pengganti.kiri
            node.key, node.value = pengganti.key, pengganti.value
            node.kanan = self._delete(node.kanan, pengganti.key)
        return node

    # ---------- TRAVERSAL (hasilnya DynamicArray berisi value) ----------
    def preorder(self):
        hasil = ArrayDinamis()
        self._preorder(self.root, hasil)
        return hasil

    def _preorder(self, node, hasil):
        if node is not None:
            hasil.append(node.value)              # diri sendiri -> kiri -> kanan
            self._preorder(node.kiri, hasil)
            self._preorder(node.kanan, hasil)

    def inorder(self):
        hasil = ArrayDinamis()
        self._inorder(self.root, hasil)
        return hasil

    def _inorder(self, node, hasil):
        if node is not None:
            self._inorder(node.kiri, hasil)       # kiri -> diri sendiri -> kanan
            hasil.append(node.value)              # hasil selalu terurut berdasarkan key
            self._inorder(node.kanan, hasil)

    def postorder(self):
        hasil = ArrayDinamis()
        self._postorder(self.root, hasil)
        return hasil

    def _postorder(self, node, hasil):
        if node is not None:
            self._postorder(node.kiri, hasil)     # kiri -> kanan -> diri sendiri
            self._postorder(node.kanan, hasil)
            hasil.append(node.value)

    # ---------- TAMPILAN ----------
    def display_tree(self):
        """Gambar pohon miring: kanan di atas, kiri di bawah, root di kiri."""
        if self.root is None:
            print("(pohon kosong)")
            return
        self._display_tree(self.root, 0)

    def _display_tree(self, node, level):
        if node is not None:
            self._display_tree(node.kanan, level + 1)
            print("      " * level + str(node.key))
            self._display_tree(node.kiri, level + 1)

    # ---------- tambahan ----------
    def size(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def height(self):
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        kiri = self._height(node.kiri)
        kanan = self._height(node.kanan)
        return 1 + (kiri if kiri > kanan else kanan)
