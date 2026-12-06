"""ilustrasi.py - gambar laptop (SVG) yang dibuat lewat kode, tanpa file gambar eksternal."""
import base64

PALET_MERK = ["#2F5BFF", "#19C3A0", "#FF7A59", "#8B5CF6", "#F5A800", "#EC4899"]


def warna_merk(merk):
    """Warna tetap per merk (tidak berubah antar sesi)."""
    return PALET_MERK[sum(ord(c) for c in merk.lower()) % len(PALET_MERK)]


def _layar(jenis, x, y):
    """Isi layar sesuai peruntukan laptop: Coding, Desain, AI, atau umum."""
    p = "fill='#fff' fill-opacity='.9'"
    if jenis == "Coding":
        baris = [(0, 70), (14, 110), (14, 80), (28, 95), (14, 60), (0, 40)]
        return "".join(f"<rect x='{x + 14 + dx}' y='{y + 18 + i * 14}' width='{w}' height='6' rx='3' {p}/>"
                       for i, (dx, w) in enumerate(baris))
    if jenis == "Desain":
        return (f"<circle cx='{x + 50}' cy='{y + 52}' r='26' {p}/>"
                f"<rect x='{x + 92}' y='{y + 28}' width='56' height='48' rx='8' fill='#fff' fill-opacity='.55'/>"
                f"<polygon points='{x + 40},{y + 98} {x + 80},{y + 98} {x + 60},{y + 70}' fill='#fff' fill-opacity='.7'/>")
    if jenis == "AI":
        titik = [(30, 30), (30, 70), (30, 100), (90, 45), (90, 85), (150, 62)]
        garis = [(0, 3), (0, 4), (1, 3), (1, 4), (2, 4), (3, 5), (4, 5)]
        g = "".join(f"<line x1='{x + titik[a][0]}' y1='{y + titik[a][1]}' x2='{x + titik[b][0]}' "
                    f"y2='{y + titik[b][1]}' stroke='#fff' stroke-opacity='.5' stroke-width='2'/>" for a, b in garis)
        return g + "".join(f"<circle cx='{x + a}' cy='{y + b}' r='7' {p}/>" for a, b in titik)
    tinggi = [30, 55, 40, 75, 60]
    return "".join(f"<rect x='{x + 24 + i * 30}' y='{y + 100 - t}' width='20' height='{t}' rx='4' {p}/>"
                   for i, t in enumerate(tinggi))


def _badan(warna, jenis):
    """Gambar laptop pada kanvas 320x200."""
    return (
        "<ellipse cx='160' cy='176' rx='125' ry='9' fill='#0F172A' fill-opacity='.12'/>"
        "<rect x='58' y='16' width='204' height='130' rx='11' fill='#0F172A'/>"
        f"<rect x='67' y='25' width='186' height='112' rx='5' fill='{warna}'/>"
        + _layar(jenis, 67, 25) +
        "<path d='M28 148h264l-12 18a8 8 0 0 1-7 4H47a8 8 0 0 1-7-4z' fill='#CBD5E1'/>"
        "<rect x='134' y='148' width='52' height='6' rx='3' fill='#94A3B8'/>"
    )


def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def uri_laptop(merk, jenis):
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 190'>{_badan(warna_merk(merk), jenis)}</svg>"
    return _uri(svg)


def _chip(x, y, teks, warna):
    lebar = 44 + len(teks) * 9
    return (f"<g><rect x='{x}' y='{y}' width='{lebar}' height='34' rx='17' fill='#fff'/>"
            f"<circle cx='{x + 17}' cy='{y + 17}' r='6' fill='{warna}'/>"
            f"<text x='{x + 30}' y='{y + 22}' font-family='sans-serif' font-size='14' font-weight='700' "
            f"fill='#0F172A'>{teks}</text></g>")


def uri_hero():
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 560 380'>"
           "<circle cx='290' cy='200' r='170' fill='#2F5BFF'/>"
           "<circle cx='460' cy='80' r='36' fill='#FFC857'/>"
           "<circle cx='110' cy='310' r='22' fill='#19C3A0'/>"
           f"<g transform='translate(60 50) scale(1.4)'>{_badan('#19C3A0', 'Coding')}</g>"
           + _chip(20, 60, "RAM 16 GB", "#2F5BFF") + _chip(390, 170, "SSD 512 GB", "#FF7A59")
           + _chip(380, 300, "GPU RTX", "#19C3A0") + "</svg>")
    return _uri(svg)
