"""logika.py - seluruh logika inti SpekKu (tanpa Streamlit, murni Python).

Isi: kriteria kategori, dataset awal, class Laptop, validasi input,
filter rekomendasi, perbandingan 2 laptop, dan CRUD data laptop.
"""
import re

# ---------------------------------------------------------------- konstanta
LABEL_CPU = {1: "Entry", 2: "Menengah", 3: "Tinggi", 4: "Sangat tinggi"}
LABEL_GPU = {0: "Integrated", 1: "Dasar", 2: "Dedicated menengah",
             3: "Dedicated tinggi", 4: "Dedicated sangat tinggi"}

# min = syarat minimal agar dianggap cocok, ideal = nilai yang dianggap "penuh",
# bobot = porsi tiap komponen pada skor kecocokan (total 1.0).
KRITERIA_KATEGORI = {
    "Coding": {
        "deskripsi": "Editor, compiler, Docker ringan, dan banyak tab browser.",
        "cpu": {"min": 2, "ideal": 3, "bobot": 0.35},
        "ram": {"min": 8, "ideal": 16, "bobot": 0.35},
        "ssd": {"min": 256, "ideal": 512, "bobot": 0.20},
        "gpu": {"min": 0, "ideal": 1, "bobot": 0.10},
    },
    "Desain": {
        "deskripsi": "Photoshop, Figma, Illustrator, dan editing video ringan.",
        "cpu": {"min": 2, "ideal": 3, "bobot": 0.25},
        "ram": {"min": 16, "ideal": 32, "bobot": 0.30},
        "ssd": {"min": 512, "ideal": 1024, "bobot": 0.15},
        "gpu": {"min": 2, "ideal": 3, "bobot": 0.30},
    },
    "AI": {
        "deskripsi": "Melatih model, notebook data science, dan menjalankan model lokal.",
        "cpu": {"min": 3, "ideal": 4, "bobot": 0.20},
        "ram": {"min": 16, "ideal": 32, "bobot": 0.25},
        "ssd": {"min": 512, "ideal": 1024, "bobot": 0.10},
        "gpu": {"min": 3, "ideal": 4, "bobot": 0.45},
    },
}

# Data contoh: harga perkiraan (Rupiah), silakan disesuaikan lewat menu Kelola Data.
_DATA_MENTAH = [
    ("Asus", "Vivobook 14 X1404", "AMD Ryzen 5 7520U", 8, "AMD Radeon Graphics", 512, 6999000),
    ("Acer", "Aspire 5 A515", "Intel Core i5-1335U", 16, "Intel Iris Xe", 512, 9499000),
    ("Lenovo", "IdeaPad Slim 3", "AMD Ryzen 5 7530U", 16, "AMD Radeon Graphics", 512, 8299000),
    ("HP", "14s", "Intel Core i3-1315U", 8, "Intel UHD Graphics", 256, 5799000),
    ("Lenovo", "IdeaPad Slim 5", "Intel Core 7 150U", 16, "Intel Graphics", 512, 11999000),
    ("Asus", "Zenbook 14 OLED", "Intel Core Ultra 7 155H", 16, "Intel Arc Graphics", 1024, 16999000),
    ("Acer", "Nitro V 15", "Intel Core i5-13420H", 16, "NVIDIA RTX 4050", 512, 14499000),
    ("Asus", "TUF Gaming A15", "AMD Ryzen 7 7735HS", 16, "NVIDIA RTX 4060", 512, 17499000),
    ("Lenovo", "LOQ 15", "Intel Core i5-12450H", 16, "NVIDIA RTX 3050", 512, 12999000),
    ("HP", "Victus 15", "AMD Ryzen 5 8645HS", 16, "NVIDIA RTX 4050", 512, 13999000),
    ("MSI", "Thin 15", "Intel Core i5-12450H", 8, "NVIDIA GTX 1650", 512, 10499000),
    ("Apple", "MacBook Air M4", "Apple M4", 16, "Apple M4 10-core GPU", 512, 19999000),
    ("Apple", "MacBook Pro 14 M4 Pro", "Apple M4 Pro", 24, "Apple M4 Pro 16-core GPU", 512, 32999000),
    ("Asus", "ROG Strix G16", "Intel Core i7-14650HX", 32, "NVIDIA RTX 4070", 1024, 31999000),
    ("Lenovo", "Legion 5", "AMD Ryzen 7 8845HS", 32, "NVIDIA RTX 4060", 1024, 24999000),
    ("Dell", "Inspiron 14", "Intel Core 5 120U", 16, "Intel Graphics", 512, 10999000),
    ("Axioo", "Hype 5", "AMD Ryzen 5 5625U", 8, "AMD Radeon Graphics", 256, 5499000),
    ("Advan", "Workplus 14", "Intel Core i3-1215U", 8, "Intel UHD Graphics", 256, 4999000),
    ("Asus", "Vivobook Pro 15 OLED", "Intel Core i7-13700H", 16, "NVIDIA RTX 4050", 1024, 17999000),
    ("Acer", "Swift Go 14", "Intel Core Ultra 5 125H", 16, "Intel Arc Graphics", 512, 13499000),
]


# ---------------------------------------------------------------- helper
def format_rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def tingkat_cpu(prosesor):
    """Menebak kelas prosesor (1-4) dari nama prosesor."""
    p = prosesor.lower()
    peta = {3: 1, 5: 2, 7: 3, 9: 4}
    if "apple" in p or re.search(r"\bm[1-9]\b", p):
        return 4 if re.search(r"\b(pro|max|ultra)\b", p) else 3
    cocok = (re.search(r"ultra\s*([3579])", p) or re.search(r"ryzen\s*([3579])", p)
             or re.search(r"\bi([3579])\b", p) or re.search(r"core\s*([3579])\b", p))
    tingkat = peta[int(cocok.group(1))] if cocok else 1
    if "hx" in p:
        tingkat = min(4, tingkat + 1)
    return tingkat


def tingkat_gpu(gpu):
    """Menebak kelas GPU (0-4) dari nama GPU; 0 = integrated."""
    g = gpu.lower()
    if "apple" in g:
        return 4 if re.search(r"\b(pro|max|ultra)\b", g) else 3
    rtx = re.search(r"rtx\s*(\d{4})", g)
    if rtx:
        seri = int(rtx.group(1)) % 100
        return 2 if seri <= 50 else (3 if seri == 60 else 4)
    if re.search(r"\brx\s*\d{4}", g):
        return 3
    if "gtx" in g or re.search(r"\bmx\s*\d", g) or re.search(r"\barc\b", g):
        return 1
    return 0


# ---------------------------------------------------------------- class
class Laptop:
    def __init__(self, id, merk, model, prosesor, ram, gpu, ssd, harga, **_):
        self.id, self.merk, self.model = id, merk, model
        self.prosesor, self.ram, self.gpu = prosesor, ram, gpu
        self.ssd, self.harga = ssd, harga

    @property
    def nama(self):
        return f"{self.merk} {self.model}"

    @property
    def cpu_tier(self):
        return tingkat_cpu(self.prosesor)

    @property
    def gpu_tier(self):
        return tingkat_gpu(self.gpu)

    def memenuhi(self, kategori):
        k = KRITERIA_KATEGORI[kategori]
        return (self.cpu_tier >= k["cpu"]["min"] and self.ram >= k["ram"]["min"]
                and self.ssd >= k["ssd"]["min"] and self.gpu_tier >= k["gpu"]["min"])

    def rincian(self, kategori):
        """Rasio 0-1 tiap komponen terhadap nilai ideal kategori."""
        k = KRITERIA_KATEGORI[kategori]
        nilai = {"cpu": self.cpu_tier, "ram": self.ram, "ssd": self.ssd, "gpu": self.gpu_tier}
        return {kunci: min(nilai[kunci] / k[kunci]["ideal"], 1.0) for kunci in nilai}

    def skor(self, kategori):
        k = KRITERIA_KATEGORI[kategori]
        total = sum(k[kunci]["bobot"] * r for kunci, r in self.rincian(kategori).items())
        return round(total * 100)

    def kategori_cocok(self):
        return [nama for nama in KRITERIA_KATEGORI if self.memenuhi(nama)]


def label_skor(skor):
    if skor >= 85:
        return "Sangat cocok"
    if skor >= 70:
        return "Cocok"
    return "Memenuhi minimum"


# ---------------------------------------------------------------- data
def muat_data_awal():
    """Membuat list of dictionaries dari dataset awal."""
    daftar = []
    for i, (merk, model, cpu, ram, gpu, ssd, harga) in enumerate(_DATA_MENTAH, start=1):
        data = {"id": i, "merk": merk, "model": model, "prosesor": cpu,
                "ram": ram, "gpu": gpu, "ssd": ssd, "harga": harga}
        data["kategori"] = Laptop(**data).kategori_cocok()
        daftar.append(data)
    return daftar


def cari_laptop(daftar, id_laptop):
    for data in daftar:
        if data["id"] == id_laptop:
            return data
    return None


def daftar_merk(daftar):
    return sorted({d["merk"] for d in daftar})


def validasi_input(data):
    """Mengembalikan (daftar_error, data_bersih)."""
    error, bersih = [], {}
    for kunci, nama in (("merk", "Merk"), ("model", "Model"), ("prosesor", "Prosesor")):
        nilai = str(data.get(kunci, "")).strip()
        if not nilai:
            error.append(f"{nama} wajib diisi.")
        bersih[kunci] = nilai
    bersih["gpu"] = str(data.get("gpu", "")).strip() or "Integrated"
    batas = (("ram", "RAM", 2, 256, "GB"), ("ssd", "SSD", 64, 8192, "GB"),
             ("harga", "Harga", 500000, 200000000, "Rupiah"))
    for kunci, nama, kecil, besar, satuan in batas:
        try:
            nilai = int(data.get(kunci))
        except (TypeError, ValueError):
            error.append(f"{nama} harus berupa angka.")
            continue
        if not kecil <= nilai <= besar:
            error.append(f"{nama} harus antara {kecil:,} dan {besar:,} {satuan}.".replace(",", "."))
        bersih[kunci] = nilai
    return error, bersih


# ---------------------------------------------------------------- fitur 1 & 2
def filter_rekomendasi(daftar, kategori, budget_max=None, merk=None):
    """Menyaring laptop sesuai kategori, budget, dan merk; urut skor tertinggi."""
    hasil = []
    for data in daftar:
        laptop = Laptop(**data)
        if not laptop.memenuhi(kategori):
            continue
        if budget_max and laptop.harga > budget_max:
            continue
        if merk and laptop.merk not in merk:
            continue
        skor = laptop.skor(kategori)
        hasil.append({**data, "skor": skor, "label": label_skor(skor),
                      "rincian": laptop.rincian(kategori)})
    hasil.sort(key=lambda d: (-d["skor"], d["harga"]))
    return hasil


def harga_termurah(daftar, kategori, merk=None):
    """Harga terendah laptop yang memenuhi kategori (untuk saran saat hasil kosong)."""
    semua = filter_rekomendasi(daftar, kategori, None, merk)
    return min((d["harga"] for d in semua), default=None)


# ---------------------------------------------------------------- fitur 3
def bandingkan_laptop(data_a, data_b, kategori=None):
    """Membandingkan dua laptop; mengembalikan baris tabel dan kesimpulan."""
    a, b = Laptop(**data_a), Laptop(**data_b)
    aspek = [
        ("Prosesor", a.prosesor, b.prosesor, a.cpu_tier, b.cpu_tier, True),
        ("RAM", f"{a.ram} GB", f"{b.ram} GB", a.ram, b.ram, True),
        ("GPU", a.gpu, b.gpu, a.gpu_tier, b.gpu_tier, True),
        ("SSD", f"{a.ssd} GB", f"{b.ssd} GB", a.ssd, b.ssd, True),
        ("Harga", format_rupiah(a.harga), format_rupiah(b.harga), a.harga, b.harga, False),
    ]
    if kategori:
        aspek.append((f"Skor {kategori}", f"{a.skor(kategori)}/100", f"{b.skor(kategori)}/100",
                      a.skor(kategori), b.skor(kategori), True))
    baris, menang_a, menang_b = [], 0, 0
    for nama, teks_a, teks_b, nilai_a, nilai_b, besar_lebih_baik in aspek:
        if nilai_a == nilai_b:
            pemenang = None
        elif (nilai_a > nilai_b) == besar_lebih_baik:
            pemenang = "a"
        else:
            pemenang = "b"
        if nama not in ("Harga",) and not nama.startswith("Skor"):
            menang_a += pemenang == "a"
            menang_b += pemenang == "b"
        baris.append({"aspek": nama, "a": teks_a, "b": teks_b, "pemenang": pemenang})
    return {"baris": baris, "kesimpulan": _kesimpulan(a, b, menang_a, menang_b, kategori)}


def _kesimpulan(a, b, menang_a, menang_b, kategori):
    if kategori and a.skor(kategori) != b.skor(kategori):
        unggul, kalah = (a, b) if a.skor(kategori) > b.skor(kategori) else (b, a)
        teks = (f"Untuk {kategori}, {unggul.nama} lebih cocok "
                f"(skor {unggul.skor(kategori)} vs {kalah.skor(kategori)}).")
    elif menang_a > menang_b:
        teks = f"{a.nama} unggul di {menang_a} dari 4 aspek performa."
    elif menang_b > menang_a:
        teks = f"{b.nama} unggul di {menang_b} dari 4 aspek performa."
    else:
        teks = "Performa kedua laptop seimbang."
    if a.harga != b.harga:
        murah, mahal = (a, b) if a.harga < b.harga else (b, a)
        teks += f" {murah.nama} lebih murah {format_rupiah(mahal.harga - murah.harga)}."
    return teks


# ---------------------------------------------------------------- fitur 4
def kelola_data_laptop(daftar, aksi, data=None, id_laptop=None):
    """CRUD pada list of dictionaries. Mengembalikan (berhasil, pesan)."""
    if aksi in ("tambah", "edit"):
        error, bersih = validasi_input(data or {})
        if error:
            return False, " ".join(error)
        nama = f"{bersih['merk']} {bersih['model']}".lower()
        for d in daftar:
            if f"{d['merk']} {d['model']}".lower() == nama and d["id"] != id_laptop:
                return False, "Laptop dengan merk dan model yang sama sudah ada."
        bersih["kategori"] = Laptop(id=0, **bersih).kategori_cocok()
        if aksi == "tambah":
            bersih["id"] = max((d["id"] for d in daftar), default=0) + 1
            daftar.append(bersih)
            return True, f"{bersih['merk']} {bersih['model']} ditambahkan."
        target = cari_laptop(daftar, id_laptop)
        if target is None:
            return False, "Laptop yang akan diubah tidak ditemukan."
        target.update(bersih)
        return True, f"{bersih['merk']} {bersih['model']} diperbarui."
    if aksi == "hapus":
        for i, d in enumerate(daftar):
            if d["id"] == id_laptop:
                daftar.pop(i)
                return True, f"{d['merk']} {d['model']} dihapus."
        return False, "Laptop yang akan dihapus tidak ditemukan."
    return False, f"Aksi '{aksi}' tidak dikenal."
