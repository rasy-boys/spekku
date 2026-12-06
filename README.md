# SpekKu

Aplikasi rekomendasi dan perbandingan spesifikasi laptop untuk mahasiswa.
Proyek Akhir Dasar-Dasar Pemrograman, Kelompok 1 (KODE), TI 02 Pagi, STT Terpadu Nurul Fikri.

## Fitur
1. **Rekomendasi** laptop sesuai kebutuhan kuliah (Coding, Desain, AI) dengan skor kecocokan 0-100.
2. **Filter** berdasarkan budget maksimal dan merk.
3. **Bandingkan 2 laptop** berdampingan beserta kesimpulan.
4. **Kelola data** laptop: tambah, edit, hapus (tersimpan selama sesi berjalan), unduh CSV.

## Struktur
| File | Isi |
|------|-----|
| `logika.py` | Backend murni Python: class `Laptop`, `KRITERIA_KATEGORI`, `muat_data_awal()`, `validasi_input()`, `filter_rekomendasi()`, `bandingkan_laptop()`, `kelola_data_laptop()` |
| `app.py` | Antarmuka Streamlit: `tampilkan_rekomendasi()`, `tampilkan_perbandingan()`, `tampilkan_kelola_data()` |
| `test_logika.py` | Pengujian logika |

## Cara menjalankan
```
pip install -r requirements.txt
python -m streamlit run app.py
python test_logika.py
```

## Cara kerja skor
Tiap kategori punya syarat minimal dan nilai ideal untuk prosesor, RAM, SSD, dan GPU
(lihat `KRITERIA_KATEGORI`). Laptop yang memenuhi semua syarat minimal lolos, lalu skornya
dihitung dari kedekatan tiap komponen ke nilai ideal dikali bobot. Kelas prosesor dan GPU
ditebak dari nama (misal Ryzen 5 = menengah, RTX 4060 = dedicated tinggi).

Catatan: harga pada dataset awal adalah perkiraan, silakan perbarui lewat tab Kelola data.
