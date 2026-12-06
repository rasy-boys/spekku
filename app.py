"""app.py - antarmuka SpekKu (Streamlit). Logika ada di logika.py."""
from html import escape

import pandas as pd
import streamlit as st

import logika as L

st.set_page_config(page_title="SpekKu", page_icon="💻", layout="wide")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Plus Jakarta Sans', sans-serif; }
.block-container { max-width: 1180px; padding-top: 2.2rem; }
#MainMenu, footer { visibility: hidden; }
.brand { font-size: 2.6rem; font-weight: 800; letter-spacing: -0.03em; color: #12233B; line-height: 1.05; }
.brand span { color: #0B57A4; }
.tagline { color: #4A5A72; font-size: 1.05rem; margin: .35rem 0 1.4rem; max-width: 46rem; }
.syarat { background: #E7F0FB; border-left: 4px solid #0B57A4; border-radius: 8px;
  padding: .7rem 1rem; color: #12233B; margin: .4rem 0 1.2rem; font-size: .93rem; }
.kartu { background: #fff; border: 1px solid #D9E2EF; border-radius: 14px; padding: 1.1rem 1.2rem; height: 100%; }
.kartu.juara { border: 2px solid #0B57A4; }
.kartu h4 { margin: 0; font-size: 1.08rem; font-weight: 800; color: #12233B; }
.harga { color: #0B57A4; font-weight: 800; font-size: 1.15rem; margin: .15rem 0 .5rem; }
.skor { display: flex; align-items: baseline; gap: .5rem; margin-bottom: .6rem; }
.skor b { font-size: 2rem; font-weight: 800; color: #12233B; line-height: 1; }
.skor small { color: #4A5A72; }
.chip { display: inline-block; background: #FDEBDD; color: #9A4A0E; border-radius: 6px;
  padding: .1rem .5rem; font-size: .78rem; font-weight: 600; }
.meter { display: grid; grid-template-columns: 3.2rem 1fr; align-items: center; gap: .5rem; margin: .28rem 0; font-size: .8rem; color: #4A5A72; }
.meter div div { background: #F28A30; height: 8px; border-radius: 4px; }
.meter > div { background: #E6ECF4; height: 8px; border-radius: 4px; overflow: hidden; }
.spek { color: #4A5A72; font-size: .85rem; margin-top: .6rem; line-height: 1.5; }
table.vs { width: 100%; border-collapse: collapse; background: #fff; border-radius: 12px; overflow: hidden; border: 1px solid #D9E2EF; }
table.vs th, table.vs td { padding: .7rem 1rem; text-align: left; border-bottom: 1px solid #E6ECF4; }
table.vs th { background: #12233B; color: #fff; font-weight: 600; }
table.vs td.unggul { background: #FDEBDD; font-weight: 800; color: #12233B; }
table.vs td:first-child { color: #4A5A72; width: 18%; }
.stTabs [data-baseweb="tab"] { font-weight: 600; font-size: 1rem; }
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
def kartu_laptop(d, peringkat):
    meter = "".join(
        f"<div class='meter'><span>{NAMA_KOMPONEN[k]}</span><div><div style='width:{int(r * 100)}%'></div></div></div>"
        for k, r in d["rincian"].items())
    kelas = "kartu juara" if peringkat == 1 else "kartu"
    html(f"""<div class="{kelas}">
        <span class="chip">{d['label']}</span>
        <h4>{escape(d['merk'])} {escape(d['model'])}</h4>
        <div class="harga">{L.format_rupiah(d['harga'])}</div>
        <div class="skor"><b>{d['skor']}</b><small>/100 kecocokan</small></div>
        {meter}
        <div class="spek">{escape(d['prosesor'])}<br>RAM {d['ram']} GB · SSD {d['ssd']} GB<br>{escape(d['gpu'])}</div>
        </div>""")


def tampilkan_rekomendasi():
    daftar = st.session_state.daftar_laptop
    kategori = st.radio("Kebutuhan kuliah", KATEGORI, horizontal=True, key="kategori")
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
    kolom = st.columns(min(3, len(hasil)))
    for i, (kol, d) in enumerate(zip(kolom, hasil[:3]), start=1):
        with kol:
            kartu_laptop(d, i)
    st.caption("Batang oranye = seberapa dekat tiap komponen ke nilai ideal kategori ini. "
               "Harga dan kelas komponen adalah perkiraan.")

    df = pd.DataFrame([{"Peringkat": i, "Laptop": f"{d['merk']} {d['model']}", "Prosesor": d["prosesor"],
                        "RAM (GB)": d["ram"], "GPU": d["gpu"], "SSD (GB)": d["ssd"],
                        "Harga (Rp)": d["harga"], "Skor": d["skor"], "Kecocokan": d["label"]}
                       for i, d in enumerate(hasil, start=1)])
    st.markdown("**Semua hasil**")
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
    hasil = L.bandingkan_laptop(a, b, None if pilihan == "Tanpa kategori" else pilihan)

    baris = ""
    for r in hasil["baris"]:
        kelas_a = " class='unggul'" if r["pemenang"] == "a" else ""
        kelas_b = " class='unggul'" if r["pemenang"] == "b" else ""
        baris += f"<tr><td>{r['aspek']}</td><td{kelas_a}>{escape(r['a'])}</td><td{kelas_b}>{escape(r['b'])}</td></tr>"
    html(f"""<table class="vs"><tr><th></th><th>{escape(a['merk'])} {escape(a['model'])}</th>
        <th>{escape(b['merk'])} {escape(b['model'])}</th></tr>{baris}</table>""")
    st.success(hasil["kesimpulan"])
    st.caption("Sel oranye menandai yang unggul di aspek tersebut (untuk harga, yang lebih murah).")


# ------------------------------------------------------------ fitur 4
def form_laptop(prefix, awal=None):
    awal = awal or {"merk": "", "model": "", "prosesor": "", "ram": 16, "gpu": "", "ssd": 512, "harga": 8000000}
    kol1, kol2 = st.columns(2)
    data = {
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
    return data


def jalankan(aksi, **kwargs):
    st.session_state.flash = L.kelola_data_laptop(st.session_state.daftar_laptop, aksi, **kwargs)
    st.rerun()


def tampilkan_kelola_data():
    daftar = st.session_state.daftar_laptop
    pesan_flash()
    aksi = st.radio("Aksi", ["Tambah", "Edit", "Hapus"], horizontal=True, key="aksi_crud")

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

html("""<div class="brand">Spek<span>Ku</span></div>
    <div class="tagline">Pilih laptop yang cukup untuk kuliahmu. Pilih kebutuhan dan budget, SpekKu menyaring
    dan memberi skor kecocokan, atau bandingkan dua laptop langsung.</div>""")

tab1, tab2, tab3 = st.tabs(["Rekomendasi", "Bandingkan", "Kelola data"])
with tab1:
    tampilkan_rekomendasi()
with tab2:
    tampilkan_perbandingan()
with tab3:
    tampilkan_kelola_data()
