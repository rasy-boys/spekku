"""app.py - antarmuka SpekKu (Streamlit). Logika ada di logika.py, gambar di ilustrasi.py."""
from html import escape

import pandas as pd
import streamlit as st

import ilustrasi as G
import logika as L

st.set_page_config(page_title="SpekKu - Pilih laptop kuliah", page_icon="💻", layout="wide")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Manrope:wght@400;500;600;700&display=swap');
:root { --ink:#0F172A; --biru:#2F5BFF; --mint:#19C3A0; --kuning:#FFC857; --bg:#F5F7FB; --garis:#E2E8F4; --abu:#5B6882; }
html, body, [class*="css"], .stApp { font-family: 'Manrope', sans-serif; }
.stApp { background: var(--bg); }
.block-container { max-width: 1200px; padding-top: 1rem; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
h1, h2, h3, h4, .logo { font-family: 'Bricolage Grotesque', sans-serif; }
.nav { display:flex; justify-content:space-between; align-items:center; padding:.4rem .2rem 1rem; }
.logo { font-size:1.6rem; font-weight:800; color:var(--ink); letter-spacing:-.02em; }
.logo span { color:var(--biru); }
.navtag { color:var(--abu); font-size:.9rem; }
.hero { background:var(--ink); border-radius:28px; padding:2.4rem 2.6rem; display:grid;
  grid-template-columns: 1.05fr 1fr; align-items:center; gap:1rem; margin-bottom:1.6rem; }
.hero h1 { color:#fff; font-size:2.7rem; line-height:1.08; font-weight:800; letter-spacing:-.025em; margin:0 0 .9rem; padding:0; }
.hero p { color:#B8C2DA; font-size:1.05rem; line-height:1.6; max-width:30rem; margin:0 0 1.3rem; }
.hero img { width:100%; max-width:520px; justify-self:center; }
.stat { display:inline-block; background:rgba(255,255,255,.1); color:#fff; border-radius:999px;
  padding:.4rem .95rem; font-size:.88rem; font-weight:600; margin:0 .5rem .5rem 0; }
.stat b { color:var(--kuning); }
.syarat { background:#fff; border:1px solid var(--garis); border-left:5px solid var(--biru); border-radius:12px;
  padding:.8rem 1.1rem; color:var(--ink); margin:.5rem 0 1.2rem; font-size:.93rem; line-height:1.55; }
.kartu { background:#fff; border:1px solid var(--garis); border-radius:20px; overflow:hidden; height:100%;
  transition: transform .18s, box-shadow .18s; }
.kartu:hover { transform:translateY(-4px); box-shadow:0 14px 30px rgba(15,23,42,.10); }
.kartu.juara { border:2px solid var(--biru); }
.foto { padding:1.1rem 1.4rem .4rem; position:relative; }
.foto img { width:100%; display:block; }
.tag { position:absolute; top:.9rem; left:.9rem; background:var(--kuning); color:var(--ink); font-size:.78rem;
  font-weight:700; padding:.2rem .65rem; border-radius:999px; }
.isi { padding:.9rem 1.3rem 1.3rem; }
.baris { display:flex; justify-content:space-between; align-items:center; }
.chip { background:#E6FAF5; color:#0B7F68; border-radius:999px; padding:.15rem .7rem; font-size:.8rem; font-weight:700; }
.cincin { width:52px; height:52px; border-radius:50%; display:grid; place-items:center; font-weight:800;
  font-size:1rem; color:var(--ink); position:relative;
  background: conic-gradient(var(--mint) calc(var(--p) * 1%), #E5E9F5 0); }
.cincin::before { content:""; position:absolute; inset:5px; background:#fff; border-radius:50%; }
.cincin span { position:relative; }
.kartu h4 { margin:.6rem 0 0; font-size:1.15rem; font-weight:800; color:var(--ink); }
.harga { color:var(--biru); font-weight:800; font-size:1.2rem; margin:.1rem 0 .6rem; }
.meter { display:grid; grid-template-columns:2.6rem 1fr; align-items:center; gap:.5rem; margin:.3rem 0; font-size:.78rem; color:var(--abu); font-weight:600; }
.meter > div { background:#E9EDF7; height:7px; border-radius:4px; overflow:hidden; }
.meter div div { background:var(--mint); height:7px; border-radius:4px; }
.spek { color:var(--abu); font-size:.84rem; margin-top:.7rem; line-height:1.55; }
.kepala { background:#fff; border:1px solid var(--garis); border-radius:20px; padding:.8rem 1.2rem 1rem; text-align:center; }
.kepala img { width:70%; }
.kepala h4 { margin:0; font-size:1.1rem; color:var(--ink); }
.kepala div { color:var(--biru); font-weight:800; }
table.vs { width:100%; border-collapse:separate; border-spacing:0; background:#fff; border-radius:16px;
  overflow:hidden; border:1px solid var(--garis); margin-top:1rem; }
table.vs td { padding:.8rem 1.1rem; border-bottom:1px solid var(--garis); }
table.vs tr:last-child td { border-bottom:none; }
table.vs td.unggul { background:#E6FAF5; font-weight:800; color:#0B7F68; }
table.vs td:first-child { color:var(--abu); width:18%; font-weight:600; }
.stTabs [data-baseweb="tab-list"] { gap:.5rem; }
.stTabs [data-baseweb="tab"] { background:#fff; border:1px solid var(--garis); border-radius:999px; padding:.45rem 1.2rem; height:auto; }
.stTabs [data-baseweb="tab"] p { font-weight:700; }
.stTabs [aria-selected="true"] { background:var(--ink); border-color:var(--ink); }
.stTabs [aria-selected="true"] p { color:#fff; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none; }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button { border-radius:999px; font-weight:700; }
@media (max-width: 800px) { .hero { grid-template-columns:1fr; padding:1.6rem; } .hero h1 { font-size:2rem; } }
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

KATEGORI = list(L.KRITERIA_KATEGORI)
NAMA_KOMPONEN = {"cpu": "CPU", "ram": "RAM", "gpu": "GPU", "ssd": "SSD"}


def html(teks):
    """Render HTML satu baris (menghindari blok kode Markdown)."""
    st.markdown(" ".join(baris.strip() for baris in teks.splitlines()), unsafe_allow_html=True)


def label_laptop(id_laptop):
    d = L.cari_laptop(st.session_state.daftar_laptop, id_laptop)
    return f"{d['merk']} {d['model']} ({L.format_rupiah(d['harga'])})"


def gambar(d, jenis=None):
    """Gambar laptop; layar menyesuaikan kategori yang dipilih, atau kategori pertama laptop."""
    jenis = jenis or (d["kategori"][0] if d.get("kategori") else "Umum")
    return G.uri_laptop(d["merk"], jenis)


def teks_syarat(kategori):
    k = L.KRITERIA_KATEGORI[kategori]
    gpu = "GPU dedicated" if k["gpu"]["min"] >= 2 else "GPU bebas"
    return (f"<b>{kategori}</b>: {escape(k['deskripsi'])} Syarat minimal: RAM {k['ram']['min']} GB, "
            f"SSD {k['ssd']['min']} GB, prosesor kelas {L.LABEL_CPU[k['cpu']['min']].lower()}, {gpu}.")


def pesan_flash():
    if st.session_state.get("flash"):
        ok, teks = st.session_state.pop("flash")
        (st.success if ok else st.error)(teks)


# ------------------------------------------------------------ fitur 1 & 2
def kartu_laptop(d, peringkat, kategori):
    meter = "".join(
        f"<div class='meter'><span>{NAMA_KOMPONEN[k]}</span><div><div style='width:{int(r * 100)}%'></div></div></div>"
        for k, r in d["rincian"].items())
    kelas = "kartu juara" if peringkat == 1 else "kartu"
    tag = "<span class='tag'>Pilihan terbaik</span>" if peringkat == 1 else ""
    html(f"""<div class="{kelas}">
        <div class="foto" style="background:{G.warna_merk(d['merk'])}1A">{tag}<img src="{gambar(d, kategori)}" alt=""></div>
        <div class="isi">
        <div class="baris"><span class="chip">{d['label']}</span><div class="cincin" style="--p:{d['skor']}"><span>{d['skor']}</span></div></div>
        <h4>{escape(d['merk'])} {escape(d['model'])}</h4>
        <div class="harga">{L.format_rupiah(d['harga'])}</div>
        {meter}
        <div class="spek">{escape(d['prosesor'])}<br>RAM {d['ram']} GB · SSD {d['ssd']} GB<br>{escape(d['gpu'])}</div>
        </div></div>""")


def tampilkan_rekomendasi():
    daftar = st.session_state.daftar_laptop
    kategori = st.segmented_control("Kebutuhan kuliah", KATEGORI, default=KATEGORI[0], key="kategori") or KATEGORI[0]
    html(f"<div class='syarat'>{teks_syarat(kategori)}</div>")
    kol1, kol2 = st.columns(2)
    budget = kol1.number_input("Budget maksimal (Rp, 0 = tanpa batas)", min_value=0, step=500000,
                               value=15000000, key="budget")
    merk = kol2.multiselect("Merk (kosongkan untuk semua)", L.daftar_merk(daftar), key="merk")

    hasil = L.filter_rekomendasi(daftar, kategori, budget or None, merk or None)
    if not hasil:
        termurah = L.harga_termurah(daftar, kategori, merk or None)
        if termurah:
            st.warning(f"Belum ada laptop {kategori} dalam budget ini. "
                       f"Yang termurah mulai {L.format_rupiah(termurah)}.")
        else:
            st.warning(f"Belum ada laptop yang memenuhi syarat {kategori} untuk merk yang dipilih.")
        return

    st.subheader(f"{len(hasil)} laptop cocok untuk {kategori}")
    for baris_mulai in range(0, min(len(hasil), 6), 3):
        kolom = st.columns(3)
        for kol, (i, d) in zip(kolom, list(enumerate(hasil, start=1))[baris_mulai:baris_mulai + 3]):
            with kol:
                kartu_laptop(d, i, kategori)
    st.caption("Lingkaran = skor kecocokan. Batang hijau = seberapa dekat tiap komponen ke nilai ideal. "
               "Harga dan kelas komponen adalah perkiraan.")

    df = pd.DataFrame([{"Peringkat": i, "Laptop": f"{d['merk']} {d['model']}", "Prosesor": d["prosesor"],
                        "RAM (GB)": d["ram"], "GPU": d["gpu"], "SSD (GB)": d["ssd"],
                        "Harga (Rp)": d["harga"], "Skor": d["skor"], "Kecocokan": d["label"]}
                       for i, d in enumerate(hasil, start=1)])
    with st.expander(f"Lihat semua {len(hasil)} hasil dalam tabel"):
        st.dataframe(df, hide_index=True, use_container_width=True, column_config={
            "Harga (Rp)": st.column_config.NumberColumn(format="localized"),
            "Skor": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d")})


# ------------------------------------------------------------ fitur 3
def tampilkan_perbandingan():
    daftar = st.session_state.daftar_laptop
    if len(daftar) < 2:
        st.info("Tambahkan minimal 2 laptop di tab Kelola data untuk membandingkan.")
        return
    ids = [d["id"] for d in daftar]
    kol1, kol2, kol3 = st.columns(3)
    id_a = kol1.selectbox("Laptop pertama", ids, format_func=label_laptop, key="bd_a")
    id_b = kol2.selectbox("Laptop kedua", ids, index=1, format_func=label_laptop, key="bd_b")
    pilihan = kol3.selectbox("Nilai untuk kebutuhan", ["Tanpa kategori"] + KATEGORI, key="bd_kat")
    if id_a == id_b:
        st.warning("Pilih dua laptop yang berbeda.")
        return
    a, b = L.cari_laptop(daftar, id_a), L.cari_laptop(daftar, id_b)
    kat = None if pilihan == "Tanpa kategori" else pilihan
    hasil = L.bandingkan_laptop(a, b, kat)

    for kol, d in zip(st.columns(2), (a, b)):
        with kol:
            html(f"""<div class="kepala"><img src="{gambar(d, kat)}" alt="">
                <h4>{escape(d['merk'])} {escape(d['model'])}</h4><div>{L.format_rupiah(d['harga'])}</div></div>""")
    baris = ""
    for r in hasil["baris"]:
        kelas_a = " class='unggul'" if r["pemenang"] == "a" else ""
        kelas_b = " class='unggul'" if r["pemenang"] == "b" else ""
        baris += f"<tr><td>{r['aspek']}</td><td{kelas_a}>{escape(r['a'])}</td><td{kelas_b}>{escape(r['b'])}</td></tr>"
    html(f"<table class='vs'>{baris}</table>")
    st.success(hasil["kesimpulan"])
    st.caption("Sel hijau menandai yang unggul di aspek tersebut (untuk harga, yang lebih murah).")


# ------------------------------------------------------------ fitur 4
def form_laptop(prefix, awal=None):
    awal = awal or {"merk": "", "model": "", "prosesor": "", "ram": 16, "gpu": "", "ssd": 512, "harga": 8000000}
    kol1, kol2 = st.columns(2)
    return {
        "merk": kol1.text_input("Merk", awal["merk"], key=f"{prefix}_merk"),
        "model": kol2.text_input("Model", awal["model"], key=f"{prefix}_model"),
        "prosesor": kol1.text_input("Prosesor", awal["prosesor"], placeholder="Contoh: Intel Core i5-1335U",
                                    key=f"{prefix}_cpu"),
        "gpu": kol2.text_input("GPU", awal["gpu"], placeholder="Kosongkan jika integrated", key=f"{prefix}_gpu"),
        "ram": kol1.number_input("RAM (GB)", 2, 256, int(awal["ram"]), key=f"{prefix}_ram"),
        "ssd": kol2.number_input("SSD (GB)", 64, 8192, int(awal["ssd"]), step=64, key=f"{prefix}_ssd"),
        "harga": kol1.number_input("Harga (Rp)", 500000, 200000000, int(awal["harga"]), step=250000,
                                   key=f"{prefix}_harga"),
    }


def jalankan(aksi, **kwargs):
    st.session_state.flash = L.kelola_data_laptop(st.session_state.daftar_laptop, aksi, **kwargs)
    st.rerun()


def tampilkan_kelola_data():
    daftar = st.session_state.daftar_laptop
    pesan_flash()
    aksi = st.segmented_control("Aksi", ["Tambah", "Edit", "Hapus"], default="Tambah", key="aksi_crud") or "Tambah"

    if aksi == "Tambah":
        with st.form("form_tambah", clear_on_submit=True):
            data = form_laptop("tambah")
            if st.form_submit_button("Simpan laptop", type="primary"):
                jalankan("tambah", data=data)
    elif not daftar:
        st.info("Belum ada data laptop.")
    else:
        id_pilih = st.selectbox("Pilih laptop", [d["id"] for d in daftar], format_func=label_laptop,
                                key=f"pilih_{aksi}")
        if aksi == "Edit":
            with st.form("form_edit"):
                data = form_laptop(f"edit{id_pilih}", L.cari_laptop(daftar, id_pilih))
                if st.form_submit_button("Simpan perubahan", type="primary"):
                    jalankan("edit", data=data, id_laptop=id_pilih)
        else:
            yakin = st.checkbox("Saya yakin ingin menghapus laptop ini", key=f"yakin_{id_pilih}")
            if st.button("Hapus laptop", disabled=not yakin, type="primary"):
                jalankan("hapus", id_laptop=id_pilih)

    st.divider()
    st.markdown(f"**Daftar laptop ({len(daftar)})**")
    df = pd.DataFrame([{**d, "kategori": ", ".join(d["kategori"]) or "-"} for d in daftar])
    if not df.empty:
        df = df[["id", "merk", "model", "prosesor", "ram", "gpu", "ssd", "harga", "kategori"]]
        st.dataframe(df, hide_index=True, use_container_width=True,
                     column_config={"harga": st.column_config.NumberColumn(format="localized")})
        st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8"), "data_laptop.csv", "text/csv")
    if st.button("Kembalikan ke data awal"):
        st.session_state.daftar_laptop = L.muat_data_awal()
        st.session_state.flash = (True, "Data dikembalikan ke dataset awal.")
        st.rerun()


# ------------------------------------------------------------ halaman utama
if "daftar_laptop" not in st.session_state:
    st.session_state.daftar_laptop = L.muat_data_awal()

semua = st.session_state.daftar_laptop
termurah = min((d["harga"] for d in semua), default=0)
html(f"""<div class="nav"><div class="logo">Spek<span>Ku</span></div>
    <div class="navtag">Rekomendasi laptop untuk mahasiswa STT-NF</div></div>
    <div class="hero"><div>
    <h1>Laptop yang pas untuk kuliahmu, bukan yang paling mahal.</h1>
    <p>Pilih kebutuhan Coding, Desain, atau AI, atur budget, lalu SpekKu menyaring dan memberi skor kecocokan.
    Masih ragu di antara dua laptop? Bandingkan langsung.</p>
    <span class="stat"><b>{len(semua)}</b> laptop</span>
    <span class="stat">mulai <b>{L.format_rupiah(termurah)}</b></span>
    <span class="stat"><b>{len(L.daftar_merk(semua))}</b> merk</span>
    </div><img src="{G.uri_hero()}" alt="Ilustrasi laptop"></div>""")

tab1, tab2, tab3 = st.tabs(["Rekomendasi", "Bandingkan", "Kelola data"])
with tab1:
    tampilkan_rekomendasi()
with tab2:
    tampilkan_perbandingan()
with tab3:
    tampilkan_kelola_data()
