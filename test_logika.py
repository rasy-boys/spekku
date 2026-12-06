"""Pengujian logika SpekKu. Jalankan: python test_logika.py"""
import logika as L


def test_tingkat():
    assert L.tingkat_cpu("Intel Core i5-1335U") == 2
    assert L.tingkat_cpu("AMD Ryzen 7 7735HS") == 3
    assert L.tingkat_cpu("Intel Core Ultra 7 155H") == 3
    assert L.tingkat_cpu("Intel Core 5 120U") == 2
    assert L.tingkat_cpu("Intel Core i7-14650HX") == 4
    assert L.tingkat_cpu("Apple M4 Pro") == 4
    assert L.tingkat_gpu("NVIDIA RTX 4050") == 2
    assert L.tingkat_gpu("NVIDIA RTX 4060") == 3
    assert L.tingkat_gpu("NVIDIA RTX 4070") == 4
    assert L.tingkat_gpu("NVIDIA GTX 1650") == 1
    assert L.tingkat_gpu("AMD Radeon Graphics") == 0
    assert L.tingkat_gpu("Intel Iris Xe") == 0


def test_filter():
    data = L.muat_data_awal()
    ai = L.filter_rekomendasi(data, "AI")
    assert ai and all(d["gpu"] and d["ram"] >= 16 for d in ai)
    assert all(ai[i]["skor"] >= ai[i + 1]["skor"] for i in range(len(ai) - 1))
    murah = L.filter_rekomendasi(data, "Coding", budget_max=7000000)
    assert murah and all(d["harga"] <= 7000000 for d in murah)
    asus = L.filter_rekomendasi(data, "Coding", merk=["Asus"])
    assert asus and all(d["merk"] == "Asus" for d in asus)
    assert L.filter_rekomendasi(data, "AI", budget_max=1000000) == []
    assert L.harga_termurah(data, "AI") is not None


def test_bandingkan():
    data = L.muat_data_awal()
    hasil = L.bandingkan_laptop(data[6], data[7], "AI")
    assert len(hasil["baris"]) == 6
    assert "lebih cocok" in hasil["kesimpulan"]
    seri = L.bandingkan_laptop(data[0], data[0])
    assert all(b["pemenang"] is None for b in seri["baris"])


def test_crud():
    data = L.muat_data_awal()
    n = len(data)
    baru = {"merk": "Test", "model": "X1", "prosesor": "Intel Core i5-1235U",
            "ram": 16, "gpu": "", "ssd": 512, "harga": 9000000}
    ok, _ = L.kelola_data_laptop(data, "tambah", baru)
    assert ok and len(data) == n + 1 and data[-1]["id"] == n + 1
    ok, pesan = L.kelola_data_laptop(data, "tambah", baru)
    assert not ok and "sudah ada" in pesan
    ok, _ = L.kelola_data_laptop(data, "edit", {**baru, "ram": 32}, id_laptop=n + 1)
    assert ok and data[-1]["ram"] == 32
    ok, _ = L.kelola_data_laptop(data, "hapus", id_laptop=n + 1)
    assert ok and len(data) == n
    ok, _ = L.kelola_data_laptop(data, "hapus", id_laptop=999)
    assert not ok


def test_validasi():
    error, _ = L.validasi_input({"merk": "", "model": "A", "prosesor": "B",
                                 "ram": "abc", "ssd": 10, "harga": 10})
    assert len(error) == 4


if __name__ == "__main__":
    for nama, fungsi in list(globals().items()):
        if nama.startswith("test_"):
            fungsi()
            print("OK  ", nama)
