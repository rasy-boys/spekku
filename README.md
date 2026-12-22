# SpekKu: Rekomendasi Laptop Mahasiswa

SpekKu adalah aplikasi web untuk membantu mahasiswa memilih laptop sesuai kebutuhan (Coding, Desain, atau AI) dan budget. Setiap laptop diberi skor kecocokan 0-100 beserta alasannya. Dibuat dengan Python dan Streamlit sebagai Proyek Akhir Dasar-Dasar Pemrograman (DDP).

**Aplikasi online:** https://spekku-ynuucdfn7lhsktrccfrdhk.streamlit.app/

## Fitur

- **Filter dan rekomendasi:** pilih kategori, budget, merk, dan kata kunci, lalu lihat laptop yang cocok lengkap dengan skornya.
- **Urutkan tampilan:** skor tertinggi, harga termurah, atau harga termahal.
- **Detail dan alasan kecocokan:** pop-up berisi foto, spesifikasi, skor, dan alasan laptop itu cocok.
- **Bandingkan 2 laptop:** tabel spesifikasi berdampingan, pemenang tiap aspek, dan kesimpulan.

## Struktur proyek

| File | Isi |
|---|---|
| `app.py` | Tampilan Streamlit (kartu, pop-up, halaman bandingkan) |
| `logika.py` | Data laptop, class `Laptop`, perhitungan skor, filter, dan perbandingan |
| `ilustrasi.py` | Pengambilan foto laptop dan warna merk |
| `style.css` | Gaya tampilan |
| `assets/` | Foto laptop |
| `test_logika.py` | Pengujian fungsi logika |
| `requirements.txt` | Daftar library yang dibutuhkan |

## Menjalankan di komputer

1. Pasang Python, lalu clone repositori ini:
   ```
   git clone https://github.com/rasy-boys/spekku.git
   cd spekku
   ```
2. Pasang library:
   ```
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```
   python -m streamlit run app.py
   ```

Untuk menjalankan pengujian logika: `python test_logika.py`

## Tim

Kelompok 1, Dasar-Dasar Pemrograman, STT Terpadu Nurul Fikri

- Muhamad Rasya Fattah Ar Rizqy (0110226094)
- Tinuk Nike Widi Asmoro (0110226031)
- Afdiah Hasanah Lubis (0110226081)
- Abdullah Azzam (0110226028)

## Keterbatasan

Data laptop masih statis (ada di `logika.py`), sehingga harga diperbarui manual lewat kode.