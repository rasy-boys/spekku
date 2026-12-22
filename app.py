"""app.py - Antarmuka Modern SpekKu (Topbar Navigation + Bento UI + Pagination)."""
from html import escape
import pandas as pd
import streamlit as st
import ilustrasi as G
import logika as L
import base64
from pathlib import Path


@st.cache_data
def uri_aset(path_str: str) -> str:
    p = Path(path_str)
    if not p.exists():
        return ""
    ext = p.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


st.set_page_config(
    page_title="SpekKu Rekomendasi Laptop Kuliah",
    page_icon=":material/laptop_mac:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

with open("style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

KATEGORI = list(L.KRITERIA_KATEGORI)
NAMA_KOMPONEN = {"cpu": "CPU", "ram": "RAM", "gpu": "GPU", "ssd": "SSD"}
INFO_KAT = {
    "Coding": {"icon": ":material/code:", "sub": "Editor, compiler, Docker ringan"},
    "Desain": {"icon": ":material/palette:", "sub": "Figma, Photoshop, editing ringan"},
    "AI": {"icon": ":material/smart_toy:", "sub": "Machine learning & model lokal"},
}
PILIHAN_BUDGET = {
    "Semua": None,
    "≤ 8 Jt": 8_000_000,
    "≤ 12 Jt": 12_000_000,
    "≤ 15 Jt": 15_000_000,
    "≤ 20 Jt": 20_000_000,
    "≤ 35 Jt": 35_000_000,
}


def html(teks):
    st.markdown(" ".join(b.strip() for b in teks.splitlines()), unsafe_allow_html=True)


def label_ram(d):
    return f"{d['ram']} GB {d.get('jenis_ram', '')}".strip()


def label_laptop(id_laptop):
    d = L.cari_laptop(st.session_state.daftar_laptop, id_laptop)
    return f"{d['merk']} {d['model']} — {L.format_rupiah(d['harga'])}"


def gambar(d, jenis=None):
    folder = Path("assets")
    if folder.exists():
        kandidat = {
            str(d["id"]),
            d["model"].lower(),
            d["model"].lower().replace(" ", "_"),
            d["merk"].lower(),
        }
        for file in folder.iterdir():
            if file.is_file() and file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                if file.stem.lower() in kandidat:
                    uri = uri_aset(str(file))
                    if uri:
                        return uri
    return G.uri_laptop(d["merk"], jenis or (d["kategori"][0] if d.get("kategori") else "Umum"))


def teks_syarat(kat):
    k = L.KRITERIA_KATEGORI[kat]
    gpu = "GPU dedicated" if k["gpu"]["min"] >= 2 else "GPU bebas"
    return (
        f"<span><b>{kat}:</b> {escape(k['deskripsi'])} &nbsp;·&nbsp; "
        f"Minimal: <b>RAM {k['ram']['min']} GB</b>, <b>SSD {k['ssd']['min']} GB</b>, "
        f"prosesor <b>{L.LABEL_CPU[k['cpu']['min']].lower()}</b>, <b>{gpu}</b>.</span>"
    )


def label_kekuatan(r):
    if r >= 0.85:
        return "Sangat Kuat"
    if r >= 0.65:
        return "Bagus"
    if r >= 0.45:
        return "Cukup"
    return "Standar"


def ringkasan_cocok(d):
    kats = d.get("kategori") or []
    if not kats:
        return "Cocok untuk kebutuhan kuliah umum, mengetik dokumen, browsing, & presentasi ringan."
    daftar_kat = ", ".join(f"<b>{escape(k)}</b>" for k in kats)
    detail = " · ".join(escape(L.KRITERIA_KATEGORI[k]["deskripsi"].rstrip(".")) for k in kats)
    return f"Cocok untuk {daftar_kat} — {detail}."


@st.dialog("Detail & Alasan Kecocokan")
def popup_detail_laptop(d, kat):
    alasan_html = "".join(f"<li>{escape(a)}</li>" for a in d["alasan"])
    html(f"""
    <div class="pop-wrap">
        <div class="pop-img" style="background:{G.warna_merk(d['merk'])}14">
            <img src="{gambar(d, kat)}" alt="{escape(d['model'])}">
        </div>
        <div class="pop-mid">
            <div class="pop-left">
                <div class="pop-merk">{escape(d['merk'])}</div>
                <h3 class="pop-title">{escape(d['model'])}</h3>
                <div class="pop-spek">
                    <span><b>CPU:</b> {escape(d['prosesor'])}</span>
                    <span><b>GPU:</b> {escape(d['gpu'])}</span>
                    <span><b>RAM:</b> {escape(label_ram(d))}</span>
                    <span><b>SSD:</b> {d['ssd']} GB</span>
                </div>
            </div>
            <div class="pop-right">
                <div class="pop-price">{L.format_rupiah(d['harga'])}</div>
                <div class="pop-badges">
                    <span class="chip-label">{d['label']}</span>
                    <span class="pop-skor">Skor <b>{d['skor']}/100</b></span>
                </div>
            </div>
        </div>
        <div class="pop-alasan">
            <div class="pop-alasan-title">Kenapa laptop ini cocok &amp; kencang?</div>
            <ul>{alasan_html}</ul>
        </div>
    </div>
    """)


def kartu_laptop(d, peringkat, kat):
    meter = "".join(
        f"<div class='meter'><span>{NAMA_KOMPONEN[k]}</span>"
        f"<div class='meter-bar'><div class='meter-fill' style='width:{int(r*100)}%'></div></div>"
        f"<span class='meter-val'>{label_kekuatan(r)}</span></div>"
        for k, r in d["rincian"].items()
    )
    tag = "<span class='tag-juara'>Pilihan Terbaik</span>" if peringkat == 1 else ""
    html(f"""
    <div class="kartu{' juara' if peringkat == 1 else ''}">
        <div class="foto-wrap" style="background:{G.warna_merk(d['merk'])}14">
            {tag}<span class="tag-rank">#{peringkat}</span>
            <img src="{gambar(d, kat)}" alt="{escape(d['model'])}">
        </div>
        <div class="isi">
            <div class="baris-atas">
                <span class="chip-label">{d['label']}</span>
                <div class="cincin" style="--p:{d['skor']}"><span>{d['skor']}</span></div>
            </div>
            <div class="nama-merk">{escape(d['merk'])}</div>
            <h4>{escape(d['model'])}</h4>
            <div class="harga">{L.format_rupiah(d['harga'])}</div>
            <div class="spek-grid">
                <div class="spek-item"><span class="spek-k">CPU</span><span class="spek-v">{escape(d['prosesor'])}</span></div>
                <div class="spek-item"><span class="spek-k">GPU</span><span class="spek-v">{escape(d['gpu'])}</span></div>
                <div class="spek-item"><span class="spek-k">RAM</span><span class="spek-v">{escape(label_ram(d))}</span></div>
                <div class="spek-item"><span class="spek-k">SSD</span><span class="spek-v">{d['ssd']} GB</span></div>
            </div>
            <div class="meter-head">Kekuatan Tiap Bagian</div>
            {meter}
        </div>
    </div>""")
    if st.button(
        "Kenapa laptop ini cocok?",
        icon=":material/info:",
        key=f"btn_detail_{d['id']}_{kat}",
        use_container_width=True,
    ):
        popup_detail_laptop(d, kat)


def tampilkan_rekomendasi():
    daftar = st.session_state.daftar_laptop
    st.session_state.setdefault("kategori_aktif", KATEGORI[0])
    st.session_state.setdefault("budget_aktif", "Semua")
    st.session_state.setdefault("urut_aktif", "Skor Tertinggi")

    html("<div class='kat-label'>Pilih kebutuhan kuliah</div>")
    for kol, nama_k in zip(st.columns(len(KATEGORI)), KATEGORI):
        aktif = st.session_state.kategori_aktif == nama_k
        meta = INFO_KAT.get(nama_k, {"icon": ":material/laptop_mac:", "sub": "Kebutuhan kuliah"})
        if kol.button(
            f"**{nama_k}**\n{meta['sub']}",
            icon=meta["icon"],
            type="primary" if aktif else "secondary",
            use_container_width=True,
            key=f"btn_kat_{nama_k}",
        ):
            st.session_state.kategori_aktif = nama_k
            st.rerun()

    kat = st.session_state.kategori_aktif
    html(f"<div class='syarat-bar'>{teks_syarat(kat)}</div>")

    with st.container(border=True):
        # Baris 1: Filter Merk & Cari berdasarkan nama laptop (di atas Budget)
        c_merk, c_cari = st.columns([1.2, 1.8])
        with c_merk:
            html("<div style='font-size:0.84rem;font-weight:700;color:#475569;margin-bottom:0.35rem'>Filter merk</div>")
            merk = st.multiselect(
                "Filter Merk",
                L.daftar_merk(daftar),
                placeholder="Semua merk",
                label_visibility="collapsed",
                key="merk",
            )
        with c_cari:
            html("<div style='font-size:0.84rem;font-weight:700;color:#475569;margin-bottom:0.35rem'>Cari nama laptop</div>")
            cari = st.text_input(
                "Cari nama laptop",
                placeholder="Contoh: Hype 7, LOQ, Nitro V15",
                label_visibility="collapsed",
                key="kata_cari",
            ).strip().lower()

        # Baris 2: Rentang budget maksimal
        html("<div style='font-size:0.84rem;font-weight:700;color:#475569;margin:0.65rem 0 0.45rem'>Rentang budget maksimal</div>")
        for kol, lb in zip(st.columns(len(PILIHAN_BUDGET)), PILIHAN_BUDGET):
            aktif_b = st.session_state.budget_aktif == lb
            if kol.button(
                f"**{lb}**" if aktif_b else lb,
                type="primary" if aktif_b else "secondary",
                use_container_width=True,
                key=f"btn_b_{lb}",
            ):
                st.session_state.budget_aktif = lb
                st.rerun()
        budget = PILIHAN_BUDGET[st.session_state.budget_aktif]

        # Baris 3: Urutkan tampilan
        html("<div style='font-size:0.84rem;font-weight:700;color:#475569;margin:0.65rem 0 0.45rem'>Urutkan tampilan</div>")
        opsi_urut = [
            ("Skor Tertinggi", ":material/star:"),
            ("Termurah", ":material/arrow_downward:"),
            ("Termahal", ":material/arrow_upward:"),
        ]
        for kol, (label_u, ikon_u) in zip(st.columns(len(opsi_urut)), opsi_urut):
            aktif_u = st.session_state.urut_aktif == label_u
            if kol.button(
                f"**{label_u}**" if aktif_u else label_u,
                icon=ikon_u,
                type="primary" if aktif_u else "secondary",
                use_container_width=True,
                key=f"btn_urut_{label_u}",
            ):
                st.session_state.urut_aktif = label_u
                st.rerun()

    hasil = L.filter_rekomendasi(daftar, kat, budget, merk or None)
    if cari:
        hasil = [d for d in hasil if cari in f"{d['merk']} {d['model']}".lower()]

    if not hasil:
        tm = L.harga_termurah(daftar, kat, merk or None)
        pesan = f"Harga termurah untuk kategori ini mulai **{L.format_rupiah(tm)}**." if tm else "Belum ada laptop yang memenuhi syarat."
        st.warning(f"Belum ada laptop **{kat}** yang sesuai filter. {pesan}", icon=":material/info:")
        return

    urut = st.session_state.urut_aktif
    if urut == "Termurah":
        hasil.sort(key=lambda d: (d["harga"], -d["skor"]))
    elif urut == "Termahal":
        hasil.sort(key=lambda d: (-d["harga"], -d["skor"]))

    html(f"""<div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Cocok Ditemukan</div><div class="kpi-val green">{len(hasil)} Laptop</div></div>
        <div class="kpi-card"><div class="kpi-label">Harga Termurah</div><div class="kpi-val">{L.format_rupiah(min(d['harga'] for d in hasil))}</div></div>
        <div class="kpi-card"><div class="kpi-label">Skor Tertinggi</div><div class="kpi-val green">{max(d['skor'] for d in hasil)}/100</div></div>
    </div>""")

    per_hal = 9
    total_hal = max(1, (len(hasil) + per_hal - 1) // per_hal)
    kunci = (kat, budget, tuple(sorted(merk or [])), cari, urut)
    if st.session_state.get("filter_terakhir") != kunci:
        st.session_state.halaman_rekom, st.session_state.filter_terakhir = 1, kunci
    hal = min(st.session_state.get("halaman_rekom", 1), total_hal)
    mulai, akhir = (hal - 1) * per_hal, hal * per_hal
    hasil_hal = hasil[mulai:akhir]

    for i in range(0, len(hasil_hal), 3):
        for kol, (rank, d) in zip(st.columns(3), list(enumerate(hasil_hal, start=mulai + 1))[i:i + 3]):
            with kol:
                kartu_laptop(d, rank, kat)

    if total_hal > 1:
        st.write("")
        p1, p2, p3 = st.columns([1.2, 2, 1.2])
        if p1.button("Sebelumnya", icon=":material/arrow_back:", disabled=(hal <= 1), use_container_width=True, key="btn_prev"):
            st.session_state.halaman_rekom = hal - 1
            st.rerun()
        with p2:
            html(f"<div class='page-info'>Halaman <b>{hal}</b> dari <b>{total_hal}</b> · menampilkan {mulai+1}–{min(akhir, len(hasil))} dari {len(hasil)} laptop</div>")
        if p3.button("Berikutnya", icon=":material/arrow_forward:", disabled=(hal >= total_hal), use_container_width=True, key="btn_next"):
            st.session_state.halaman_rekom = hal + 1
            st.rerun()

    st.caption(
        "**Cara baca skor:** Angka di dalam cincin adalah total skor kecocokan (maks. 100). "
        "Bar hijau menunjukkan kekuatan tiap bagian (**CPU, RAM, GPU, SSD**) untuk kategori yang dipilih. "
        "Klik tombol **Kenapa laptop ini cocok?** di bawah tiap kartu untuk melihat alasan lengkapnya."
    )
    df = pd.DataFrame([
        {
            "Peringkat": i,
            "Laptop": f"{d['merk']} {d['model']}",
            "Prosesor": d["prosesor"],
            "RAM": label_ram(d),
            "GPU": d["gpu"],
            "SSD (GB)": d["ssd"],
            "Harga (Rp)": d["harga"],
            "Skor": d["skor"],
            "Kecocokan": d["label"],
        }
        for i, d in enumerate(hasil, 1)
    ])
    with st.expander(f"Lihat ringkasan semua {len(hasil)} laptop dalam tabel", icon=":material/table_rows:"):
        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Harga (Rp)": st.column_config.NumberColumn(format="localized"),
                "Skor": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d"),
            },
        )


def tampilkan_perbandingan():
    daftar = st.session_state.daftar_laptop
    ids = [d["id"] for d in daftar]

    if len(ids) < 2:
        st.warning("Minimal harus ada 2 laptop di dalam data untuk dibandingkan.", icon=":material/info:")
        return

    with st.container(border=True):
        c1, c2 = st.columns(2)
        id_a = c1.selectbox("Laptop A", ids, index=0, format_func=label_laptop, key="bd_a")
        id_b = c2.selectbox("Laptop B", ids, index=1, format_func=label_laptop, key="bd_b")

    if id_a == id_b:
        st.warning(
            "Kamu memilih dua laptop yang sama. Silakan pilih dua laptop yang berbeda untuk dibandingkan.",
            icon=":material/info:",
        )
        return

    a, b = L.cari_laptop(daftar, id_a), L.cari_laptop(daftar, id_b)
    if not a or not b:
        st.warning("Data laptop tidak ditemukan. Silakan pilih ulang.", icon=":material/info:")
        return

    hasil = L.bandingkan_laptop(a, b, None)
    for kol, d in zip(st.columns(2), (a, b)):
        with kol:
            html(
                f"<div class='vs-card'><img src='{gambar(d)}' alt='{escape(d['model'])}'>"
                f"<h4>{escape(d['merk'])} {escape(d['model'])}</h4>"
                f"<div class='vs-price'>{L.format_rupiah(d['harga'])}</div></div>"
            )
    baris = "".join(
        f"<tr><td class='aspek'>{r['aspek']}</td>"
        f"<td{' class=unggul' if r['pemenang']=='a' else ''}>{escape(r['a'])}{' ✓' if r['pemenang']=='a' else ''}</td>"
        f"<td{' class=unggul' if r['pemenang']=='b' else ''}>{escape(r['b'])}{' ✓' if r['pemenang']=='b' else ''}</td></tr>"
        for r in hasil["baris"]
    )
    html(f"<table class='vs'>{baris}</table><div class='vs-verdict'>Kesimpulan: {escape(hasil['kesimpulan'])}</div>")

    st.write("")
    for kol, d in zip(st.columns(2), (a, b)):
        with kol:
            html(f"""<div class='syarat-bar' style='margin:0;height:100%;flex-direction:column;align-items:flex-start;gap:.25rem'>
                <div style='font-weight:800;color:#0F172A;font-size:.86rem'>{escape(d['merk'])} {escape(d['model'])} cocok untuk:</div>
                <div style='font-size:.82rem;line-height:1.45'>{ringkasan_cocok(d)}</div>
            </div>""")

    st.caption("Sel hijau dengan tanda centang menunjukkan aspek yang lebih unggul (untuk harga, nominal lebih murah lebih unggul).")


# --- State & Topbar ---
st.session_state.setdefault("daftar_laptop", L.muat_data_awal())
st.session_state.setdefault("halaman", "rekomendasi")

c_logo, _, c_n1, c_n2 = st.columns([3.5, 2.5, 1.5, 1.5])
with c_logo:
    html("<div class='brand-wrap'><span class='brand-dot'></span><span class='brand-text'>Spek<span>Ku</span></span><span class='brand-sub'>Laptop Mahasiswa</span></div>")
if c_n1.button(
    "Rekomendasi",
    icon=":material/search:",
    type="primary" if st.session_state.halaman == "rekomendasi" else "secondary",
    use_container_width=True,
):
    st.session_state.halaman = "rekomendasi"
    st.rerun()
if c_n2.button(
    "Bandingkan",
    icon=":material/compare_arrows:",
    type="primary" if st.session_state.halaman == "bandingkan" else "secondary",
    use_container_width=True,
):
    st.session_state.halaman = "bandingkan"
    st.rerun()

semua = st.session_state.daftar_laptop
html(f"""<div class="hero"><div>
    <h1>Pilih laptop <em>paling pas</em> untuk kuliahmu, bukan yang termahal.</h1>
    <p>Saring berdasarkan kebutuhan <b>Coding</b>, <b>Desain</b>, atau <b>AI</b>, lihat rincian skor tiap komponen beserta alasannya, lalu bandingkan langsung dua laptop.</p>
    <div class="hero-stats"><span class="hstat"><b>{len(semua)}</b> laptop terbaru</span><span class="hstat">mulai <b>{L.format_rupiah(min((d['harga'] for d in semua), default=0))}</b></span><span class="hstat"><b>{len(L.daftar_merk(semua))}</b> merk</span></div>
</div><img src="{G.uri_hero()}" alt="Ilustrasi SpekKu"></div>""")

tampilkan_rekomendasi() if st.session_state.halaman == "rekomendasi" else tampilkan_perbandingan()