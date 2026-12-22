"""Pengujian logika SpekKu. Jalankan: python test_logika.py"""
import logika as L


def test_tingkat():
    assert L.tingkat_cpu("Intel Core i5-1335U") == 2
    assert L.tingkat_cpu("AMD Ryzen 7 7735HS") == 3.5  # seri H/HS +0.5
    assert L.tingkat_cpu("Intel Core Ultra 7 155H") == 3.5
    assert L.tingkat_cpu("Intel Core 5 120U") == 2
    assert L.tingkat_cpu("Intel Core i7-14650HX") == 4
    assert L.tingkat_cpu("Apple M4 Pro") == 4
    assert L.tingkat_gpu("NVIDIA RTX 4050") == 2
    assert L.tingkat_gpu("NVIDIA RTX 4060") == 3
    assert L.tingkat_gpu("NVIDIA RTX 4070") == 4
    assert L.tingkat_gpu("NVIDIA GTX 1650") == 1
    assert L.tingkat_gpu("AMD Radeon Graphics") == 0
    assert L.tingkat_gpu("Intel Iris Xe") == 0
    assert L.tingkat_gpu("AMD Radeon 680M") == 0.5  # iGPU modern


def test_filter():
    data = L.muat_data_awal()
    ai = L.filter_rekomendasi(data, "AI")
    assert ai and all(d["gpu"] and d["ram"] >= 16 for d in ai)
    assert all(ai[i]["skor"] >= ai[i + 1]["skor"] for i in range(len(ai) - 1))
    murah = L.filter_rekomendasi(data, "Coding", budget_max=8000000)
    assert murah and all(d["harga"] <= 8000000 for d in murah)
    asus = L.filter_rekomendasi(data, "Coding", merk=["Asus"])
    assert asus and all(d["merk"] == "Asus" for d in asus)
    assert L.filter_rekomendasi(data, "AI", budget_max=1000000) == []
    assert L.harga_termurah(data, "AI") is not None


def test_bandingkan():
    data = L.muat_data_awal()
    hasil = L.bandingkan_laptop(data[0], data[1], "AI")
    assert len(hasil["baris"]) == 6  # 5 aspek + baris Skor AI
    assert len(L.bandingkan_laptop(data[0], data[1])["baris"]) == 5
    assert "kesimpulan" in hasil and hasil["kesimpulan"]
    seri = L.bandingkan_laptop(data[0], data[0])
    assert all(b["pemenang"] is None for b in seri["baris"])


def test_format_dan_ram():
    assert L.format_rupiah(7299000) == "Rp 7.299.000"
    assert L.nilai_ram(16, "DDR5") > L.nilai_ram(16, "DDR4")


def test_inheritance_dan_rekursi():
    data = L.muat_data_awal()
    for d in data:
        laptop = L.buat_laptop(d)
        assert isinstance(laptop, L.Laptop)
        assert isinstance(laptop, L.LaptopGaming) == (laptop.gpu_tier >= 2)
    assert L.cari_laptop(data, data[-1]["id"]) == data[-1]
    assert L.cari_laptop(data, 999) is None
    assert L.cari_laptop([], 1) is None


if __name__ == "__main__":
    for nama, fungsi in list(globals().items()):
        if nama.startswith("test_"):
            fungsi()
            print("OK  ", nama)