"""logika.py - seluruh logika inti SpekKu (tanpa Streamlit, murni Python).

Isi: kriteria kategori, dataset laptop, class Laptop,
filter rekomendasi, alasan skor, dan perbandingan 2 laptop.
"""
import re

# ---------------------------------------------------------------- konstanta
LABEL_CPU = {1: "Entry", 2: "Menengah", 3: "Tinggi", 4: "Sangat tinggi"}
LABEL_GPU = {0: "Integrated", 1: "Dasar", 2: "Dedicated menengah",
             3: "Dedicated tinggi", 4: "Dedicated sangat tinggi"}

KRITERIA_KATEGORI = {
    "Coding": {
        "deskripsi": "Editor, compiler, Docker ringan, dan banyak tab browser.",
        "cpu": {"min": 2, "ideal": 3, "bobot": 0.35},
        "ram": {"min": 8, "ideal": 16, "bobot": 0.35},
        "ssd": {"min": 256, "ideal": 512, "bobot": 0.20},
        "gpu": {"min": 0, "ideal": 1, "bobot": 0.10},
    },
    "Desain": {
        "deskripsi": "Photoshop, Figma, Illustrator, dan editing video ringan (layar OLED/sRGB jadi nilai plus).",
        "cpu": {"min": 2, "ideal": 3, "bobot": 0.25},
        "ram": {"min": 16, "ideal": 16, "bobot": 0.25},
        "ssd": {"min": 512, "ideal": 512, "bobot": 0.15},
        "gpu": {"min": 0, "ideal": 3, "bobot": 0.35},
    },
    "AI": {
        "deskripsi": "Melatih model, notebook data science, dan menjalankan model lokal (butuh GPU NVIDIA CUDA).",
        "cpu": {"min": 2, "ideal": 4, "bobot": 0.20},
        "ram": {"min": 16, "ideal": 32, "bobot": 0.25},
        "ssd": {"min": 512, "ideal": 1024, "bobot": 0.10},
        "gpu": {"min": 2, "ideal": 4, "bobot": 0.45},
    },
}

# Dataset laptop mahasiswa Indonesia (Desember 2026, harga indikatif dalam Rupiah)
# Format: (merk, model, cpu, ram, jenis_ram, gpu, ssd, harga)
_DATA_MENTAH = [
    # --- Coding ---
    ("Infinix", "XBOOK 15", "AMD Ryzen 5 5500U", 8, "DDR4", "AMD Radeon Graphics", 512, 7299000),
    ("Axioo", "Hype 5 AMD X6-11", "AMD Ryzen 5 6600H", 16, "DDR5", "AMD Radeon 660M", 512, 8499000),
    ("Axioo", "Hype 7 AMD X8-1", "AMD Ryzen 7 6800H", 16, "DDR5", "AMD Radeon 680M", 512, 9499000),
    ("Zyrex", "D Tech Pro", "AMD Ryzen 5 6600H", 16, "LPDDR5", "AMD Integrated Graphics", 256, 8200000),
    ("Advan", "WorkPlus Heritage", "AMD Ryzen 5 7535HS", 8, "LPDDR5", "AMD Radeon 660M", 256, 7800000),
    ("Advan", "WorkPlus AI R7", "Ryzen 7 255", 8, "LPDDR5X", "AMD Radeon 780M", 512, 9700000),
    ("Tecno", "Megabook T1 14", "AMD Ryzen 5 7430U", 16, "DDR4", "AMD Radeon Graphics", 512, 8700000),

    # --- Desain ---
    ("Lenovo", "LOQ Essential 15", "Intel Core 5 205H", 16, "DDR5", "NVIDIA RTX 3050", 512, 15700000),
    ("Asus", "TUF Gaming A15", "Ryzen 7 170", 16, "DDR5", "NVIDIA RTX 3050", 512, 17200000),
    ("Acer", "Nitro V15", "Intel Core 7 240H", 16, "DDR5", "NVIDIA RTX 4050", 512, 17600000),

    # --- AI / Machine Learning ---
    ("Lenovo", "Legion 5 15IRX9", "Intel Core i7-13650HX", 16, "DDR5", "NVIDIA RTX 4060", 512, 21600000),

]


# ---------------------------------------------------------------- helper
def format_rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def nilai_ram(ram, jenis_ram=""):
    """Menghitung skor efektif RAM: kapasitas (GB) jadi utama, DDR5/LPDDR5 jadi nilai tambah."""
    j = (jenis_ram or "").lower()
    bonus = 0.5 if ("ddr5" in j or "lpddr5" in j) else 0
    return ram + bonus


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
    elif re.search(r"\d{3,4}h(s)?\b", p):
        tingkat = min(4, tingkat + 0.5)

    # Bonus kecil untuk Intel Core Series 1/2 (penamaan 3 digit baru) & Ryzen AI/seri 200
    if re.search(r"core\s*[3579]\s*[12]\d{2}", p) or re.search(r"ryzen\s*[3579]\s*2\d{2}", p):
        tingkat = min(4, tingkat + 0.2)

    return tingkat


def tingkat_gpu(gpu):
    """Menebak kelas GPU (0-4) dari nama GPU; 0 = integrated dasar."""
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
    if "780m" in g:
        return 0.7
    if "680m" in g:
        return 0.5
    if "660m" in g:
        return 0.3
    return 0


# ---------------------------------------------------------------- class
class Laptop:
    def __init__(self, id, merk, model, prosesor, ram, gpu, ssd, harga, jenis_ram="", **_):
        self.id, self.merk, self.model = id, merk, model
        self.prosesor, self.ram, self.gpu = prosesor, ram, gpu
        self.ssd, self.harga = ssd, harga
        self.jenis_ram = jenis_ram

    @property
    def nama(self):
        return f"{self.merk} {self.model}"

    @property
    def teks_ram(self):
        return f"{self.ram} GB {self.jenis_ram}".strip()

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

    def detail_skor(self, kategori):
        """Rincian poin kontribusi tiap komponen terhadap total skor 100."""
        k = KRITERIA_KATEGORI[kategori]
        rincian = self.rincian(kategori)
        return {
            komponen: {
                "poin": round(k[komponen]["bobot"] * rincian[komponen] * 100, 1),
                "maks": round(k[komponen]["bobot"] * 100),
            }
            for komponen in rincian
        }

    def penjelasan(self, kategori):
        """Daftar alasan kenapa laptop ini kencang/cocok untuk kategori."""
        alasan = []
        k = KRITERIA_KATEGORI[kategori]
        label_cpu = LABEL_CPU[int(self.cpu_tier)].lower()

        if self.cpu_tier >= k["cpu"]["ideal"]:
            alasan.append(f"CPU kelas {label_cpu} ({self.prosesor}) sudah ideal untuk multitasking & beban {kategori.lower()}.")
        elif self.cpu_tier >= k["cpu"]["min"]:
            alasan.append(f"CPU kelas {label_cpu} ({self.prosesor}) sudah memenuhi standar kerja {kategori.lower()}.")

        if self.ram >= k["ram"]["ideal"]:
            alasan.append(f"RAM {self.teks_ram} sangat lega, aman untuk buka banyak tab, aplikasi berat, atau dataset besar.")
        elif self.ram >= k["ram"]["min"]:
            alasan.append(f"RAM {self.teks_ram} cukup lancar untuk kebutuhan {kategori.lower()} harian.")

        if self.gpu_tier >= 3:
            alasan.append(f"GPU kencang ({self.gpu}) sangat mempercepat render 3D, desain berat, dan komputasi AI.")
        elif self.gpu_tier == 2:
            alasan.append(f"GPU dedicated ({self.gpu}) membantu akselerasi desain grafis & editing lebih cepat dari integrated.")
        elif self.gpu_tier == 1:
            alasan.append(f"GPU {self.gpu} lebih bertenaga untuk grafis dasar dibanding iGPU standar.")

        if self.ssd >= k["ssd"]["ideal"]:
            alasan.append(f"SSD {self.ssd} GB super lega dan cepat untuk booting, proyek besar, & file aplikasi.")
        elif self.ssd >= k["ssd"]["min"]:
            alasan.append(f"SSD {self.ssd} GB sudah memadai untuk OS dan proyek utama.")

        return alasan

    def kategori_cocok(self):
        return [nama for nama in KRITERIA_KATEGORI if self.memenuhi(nama)]


class LaptopGaming(Laptop):
    """Turunan Laptop (inheritance) untuk laptop dengan GPU dedicated kelas 2 ke atas."""

    def penjelasan(self, kategori):
        alasan = super().penjelasan(kategori)  # pakai alasan dari class induk
        alasan.append("Termasuk laptop gaming, jadi sistem pendinginnya umumnya lebih siap untuk beban berat.")
        return alasan


def buat_laptop(data):
    """Membuat objek Laptop atau LaptopGaming sesuai kelas GPU."""
    if tingkat_gpu(data["gpu"]) >= 2:
        return LaptopGaming(**data)
    return Laptop(**data)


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
    for i, (merk, model, cpu, ram, jenis_ram, gpu, ssd, harga) in enumerate(_DATA_MENTAH, start=1):
        data = {
            "id": i,
            "merk": merk,
            "model": model,
            "prosesor": cpu,
            "ram": ram,
            "jenis_ram": jenis_ram,
            "gpu": gpu,
            "ssd": ssd,
            "harga": harga,
        }
        data["kategori"] = Laptop(**data).kategori_cocok()
        daftar.append(data)
    return daftar


def cari_laptop(daftar, id_laptop, indeks=0):
    """Mencari laptop berdasarkan id secara rekursif."""
    if indeks >= len(daftar):          # basis: data habis, tidak ketemu
        return None
    if daftar[indeks]["id"] == id_laptop:  # basis: ketemu
        return daftar[indeks]
    return cari_laptop(daftar, id_laptop, indeks + 1)  # rekursi ke data berikutnya


def daftar_merk(daftar):
    return sorted({d["merk"] for d in daftar})


# ---------------------------------------------------------------- fitur 1 & 2
def filter_rekomendasi(daftar, kategori, budget_max=None, merk=None):
    """Menyaring laptop sesuai kategori, budget, dan merk; urut skor tertinggi."""
    hasil = []
    for data in daftar:
        laptop = buat_laptop(data)
        if not laptop.memenuhi(kategori):
            continue
        if budget_max and laptop.harga > budget_max:
            continue
        if merk and laptop.merk not in merk:
            continue
        skor = laptop.skor(kategori)
        hasil.append({
            **data,
            "skor": skor,
            "label": label_skor(skor),
            "rincian": laptop.rincian(kategori),
            "detail_skor": laptop.detail_skor(kategori),
            "alasan": laptop.penjelasan(kategori),
        })
    hasil.sort(key=lambda d: (-d["skor"], d["harga"]))
    return hasil


def harga_termurah(daftar, kategori, merk=None):
    """Harga terendah laptop yang memenuhi kategori (untuk saran saat hasil kosong)."""
    semua = filter_rekomendasi(daftar, kategori, None, merk)
    return min((d["harga"] for d in semua), default=None)


# ---------------------------------------------------------------- fitur 3
def bandingkan_laptop(data_a, data_b, kategori=None):
    """Membandingkan dua laptop; mengembalikan baris tabel dan kesimpulan."""
    a, b = buat_laptop(data_a), buat_laptop(data_b)
    aspek = [
        ("Prosesor", a.prosesor, b.prosesor, a.cpu_tier, b.cpu_tier, True),
        ("RAM", a.teks_ram, b.teks_ram, nilai_ram(a.ram, a.jenis_ram), nilai_ram(b.ram, b.jenis_ram), True),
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