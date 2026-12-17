"""Bangun dua PDF modul belajar PCD dari konsep.txt, panduan.txt, dan notebook.

Jalankan dari mana saja:  python3 modul/sumber/build.py
Butuh macOS (swiftc + WebKit). Nomor baris dibaca langsung dari notebook.
"""
import html, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.dirname(OUT)
NB = os.path.join(ROOT, "Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb")
esc = html.escape

cells = []
for c in json.load(open(NB))["cells"]:
    if c["cell_type"] == "code":
        out = "".join("".join(o.get("text", [])) for o in c.get("outputs", []))
        cells.append(("".join(c["source"]).rstrip("\n").split("\n"), out.rstrip()))

PARTS = {
    "A": ("Dasar Citra Digital dan Data Sentinel-2", "#4c6ef5"),
    "B": ("Python dan NumPy yang Dipakai", "#7048e8"),
    "C": ("Pra-pengolahan dan Visualisasi", "#0c8599"),
    "D": ("Indeks Spektral, Segmentasi, dan Morfologi", "#e8590c"),
    "E": ("Ekstraksi Fitur dan Analisis Waktu", "#2b8a3e"),
    "F": ("Evaluasi dan Machine Learning", "#c2255c"),
}


def fmt(s):
    s = esc(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def chip(c):
    return f'<span class="chip" style="background:{PARTS[c[0]][1]}">{c}</span>'


def codeblock(cell, a, b):
    src = cells[cell - 1][0]
    rows = "".join(
        f'<tr><td class="n">{n}</td><td class="c">{esc(src[n-1].rstrip()) or "&nbsp;"}</td></tr>'
        for n in range(a, b + 1))
    return f'<table class="code">{rows}</table>'


def parse_konsep():
    topics = []
    for line in open(os.path.join(HERE, "konsep.txt")).read().split("\n"):
        if line.startswith("@"):
            code, name = line[1:].split(" ", 1)
            topics.append({"code": code, "name": name})
        elif line.strip():
            k, v = line.split(": ", 1)
            topics[-1][k] = v
    return topics


def parse_panduan():
    secs = []
    for line in open(os.path.join(HERE, "panduan.txt")).read().split("\n"):
        if line.startswith("## "):
            n, title = line[3:].split(" ~~ ")
            secs.append({"n": int(n), "title": title, "blocks": []})
        elif re.match(r"^(P|IO|K): ", line):
            k, v = line.split(": ", 1)
            secs[-1][k] = v
        elif line.strip():
            rng, title, codes, what, why = line.split(" ~~ ")
            a, b = map(int, rng.split("-"))
            secs[-1]["blocks"].append(dict(a=a, b=b, title=title, codes=codes.split(","), what=what, why=why))
    return secs


topics, secs = parse_konsep(), parse_panduan()
NAME = {t["code"]: t["name"] for t in topics}

# ---- pemeriksaan: tiap baris kode tercakup tepat sekali, tiap kode topik ada
problems = []
for s in secs:
    src = cells[s["n"] - 1][0]
    seen = {}
    for k in s["blocks"]:
        for n in range(k["a"], k["b"] + 1):
            seen[n] = seen.get(n, 0) + 1
        problems += [f"sel {s['n']}: topik {c} tidak ada" for c in k["codes"] if c not in NAME]
    for n, t in enumerate(src, 1):
        if t.strip() and seen.get(n, 0) != 1:
            problems.append(f"sel {s['n']} L{n}: tercakup {seen.get(n, 0)} kali")
    problems += [f"sel {s['n']}: L{n} di luar kode" for n in seen if n > len(src)]
if len(secs) != len(cells):
    problems.append("jumlah bagian != jumlah sel kode")
USE = {c: [] for c in NAME}
for s in secs:
    for k in s["blocks"]:
        rng = f'L{k["a"]}' if k["a"] == k["b"] else f'L{k["a"]}–L{k["b"]}'
        for c in k["codes"]:
            USE.get(c, []).append(f"§{s['n']} {rng}")
problems += [f"topik {c} tidak dipakai di panduan" for c, u in USE.items() if not u]
if problems:
    sys.exit("\n".join(problems))

CSS = open(os.path.join(HERE, "style.css")).read()


def page(title, body):
    return (f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def peta():
    items = "".join(f'<div>{chip(t["code"])}{fmt(t["name"])}</div>' for t in topics)
    return f'<div class="two">{items}</div>'


def topic_html(t):
    cell, rng = t["loc"].split(":")
    a, b = map(int, rng.split("-"))
    rumus = f'<div class="rumus">{fmt(t["rumus"])}</div>' if "rumus" in t else ""
    use = USE[t["code"]]
    more = f" dan {len(use)-14} tempat lain" if len(use) > 14 else ""
    lines = f"L{a}" if a == b else f"L{a}–L{b}"
    return (f'<section><h3>{chip(t["code"])}{fmt(t["name"])}</h3>'
            f'<p><b>Konsep:</b> {fmt(t["konsep"])}</p>{rumus}'
            f'<p><b>Lokasi di kode:</b> <code>Tubes_PCD_Kel11 · Sel {cell}</code> ({lines})</p>{codeblock(int(cell), a, b)}'
            f'<p><b>Penjelasan di modul ini:</b> {fmt(t["jelas"])}</p>'
            f'<p><b>Kenapa ini digunakan:</b> {fmt(t["kenapa"])}</p>'
            f'<div class="use"><b>Dipakai di <i>Panduan Line-by-Line</i> ({len(use)} tempat):</b> '
            + "".join(f"<span>{u}</span>" for u in use[:14]) + f"{more}</div></section>")


counts = {p: sum(t["code"][0] == p for t in topics) for p in PARTS}
isi = ", ".join(f"{p} ({counts[p]}) {PARTS[p][0]}" for p in PARTS)
judul_k = f"Konsep Pengolahan Citra Digital — Erupsi Gunung Ibu ({len(topics)} Topik)"
body = f"""<h1>{judul_k}</h1>
<div class="lead"><p>Glosarium ini menjawab <i>apa konsep itu</i> dan <i>kenapa dipakai di proyek ini</i>. Pasangannya, <i>Panduan Belajar PCD Line-by-Line</i>, membedah setiap baris notebook Tugas Besar dan menandai tiap catatan dengan kode topik di sini. Di bawah setiap topik ada daftar <b>Dipakai di</b> berisi nomor sel (§) dan baris pada dokumen pasangan.</p>
<p>Isi: {esc(isi)}.</p></div>
<h2>Peta Kode Topik</h2>{peta()}"""
for p, (nm, _) in PARTS.items():
    cls = ' class="baru"' if p == "A" else ""
    body += f'<h2{cls}>{p}. {esc(nm)}</h2>' + "".join(topic_html(t) for t in topics if t["code"][0] == p)
KONSEP = page("Konsep PCD — Erupsi Gunung Ibu", body)

# ---- panduan
FIG = {
    2: [("01_perbandingan_rgb_swir.png", "Baris atas True-Color, baris bawah False-Color SWIR. Cari awan (putih), lahan terbuka di sekitar kawah, dan titik merah–kuning. Jangan membandingkan kecerahan antar tanggal karena tiap citra diregangkan sendiri.")],
    3: [("05_histogram_kanal.png", "Sumbu x reflektans, sumbu y kepadatan piksel. Bandingkan garis 26 Oktober dengan 26 April: B04 bergeser naik, B08 turun."),
        ("06_histogram_ndvi.png", "Sebaran NDVI piksel bebas awan. Kurva 26 Oktober bergeser ke kiri."),
        ("07_tutupan_awan.png", "Persentase awan dan bayangan asli dari SCL, sebelum diperlebar."),
        ("08_prapemrosesan_sebelum_sesudah.png", "Atas: RGB sebelum dan sesudah peregangan (bedanya kecil karena awan ikut dihitung). Bawah: NDVI tanpa dan dengan masker awan.")],
    4: [("02_segmentasi_ndvi.png", "Atas: NDVI April dan November, putih berarti awan. Kiri bawah: garis NDVI dan batang luas; kanan bawah: merah adalah masker kerusakan akhir.")],
    5: [("09_perbandingan_segmentasi.png", "Merah: ditandai kedua metode; kuning: hanya Otsu; biru: hanya region growing.")],
    6: [("03_anomali_panas_swir.png", "Baris atas: piksel kuning adalah anomali dalam radius 1 km dari kawah. Baris bawah: reflektans B12 dengan skala sama.")],
    9: [("10_peta_hasil.png", "Merah: vegetasi terdampak; abu-abu: tak teramati; segitiga: kawah. Bercak besar di timur laut berada di bawah kabut.")],
    10: [("04_evaluasi_baseline.png", "Kiri: confusion matrix (baris acuan, kolom prediksi). Kanan: sebaran 150 titik; merah acuan terdampak, hijau acuan aman.")],
}


def bloc(k):
    rng = f'L{k["a"]}' if k["a"] == k["b"] else f'L{k["a"]}–L{k["b"]}'
    return (f'<div class="blk"><span class="rng">{rng}</span> <span class="pill"><b>Konsep:</b> {fmt(k["title"])}</span> '
            + "".join(chip(c) for c in k["codes"])
            + f' {fmt(k["what"])} <b>Kenapa:</b> {fmt(k["why"])}</div>')


def sec_html(s):
    n = s["n"]
    h = (f'<h2>{n}. Sel {n} — {esc(s["title"])}</h2><div class="meta"><p><b>Lokasi:</b> <code>Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb</code>, sel kode ke-{n} ({len(cells[n-1][0])} baris)</p>'
         f'<p><b>Peran:</b> {fmt(s["P"])}</p><p><b>Input / Output:</b> {fmt(s["IO"])}</p><p><b>Kenapa digunakan:</b> {fmt(s["K"])}</p></div>')
    for k in s["blocks"]:
        h += codeblock(n, k["a"], k["b"]) + bloc(k)
    out = cells[n - 1][1]
    if out:
        rows = "".join(f'<tr><td class="c">{esc(l) or "&nbsp;"}</td></tr>' for l in out.split("\n"))
        h += f'<h3>Output Sel {n}</h3><table class="code out">{rows}</table>'
    for f, cap in FIG.get(n, []):
        h += f'<figure><img src="img/{f}"><figcaption><b>Cara membaca:</b> {esc(cap)}</figcaption></figure>'
    return h


PETA_IO = [("1 Persiapan", "metadata_scene.json", "DATES, folder hasil/"),
           ("2 Muat dan masker awan", "28 GeoTIFF", "data_by_date, awan_scl, clouds_by_date, dekat_kawah, Gambar 01"),
           ("3 Eksplorasi", "kanal dan masker awan", "statistik_kanal.csv, Gambar 05–08"),
           ("4 NDVI dan segmentasi", "B04, B08, masker awan", "clean_loss_filt, CSV ringkasan, Gambar 02"),
           ("5 Pembanding dan sensitivitas", "ΔNDVI, veg_pre", "mask_wilayah, sensitivitas_parameter.csv, Gambar 09"),
           ("6 Anomali panas", "B04, B11, B12, dekat_kawah", "hot_results, Gambar 03"),
           ("7 Fitur bentuk", "clean_loss_filt, ΔNDVI", "CSV 197 bercak"),
           ("8 Tekstur dan kontur", "bercak, B08", "fitur_tekstur_kontur.csv"),
           ("9 Peta", "masker akhir, meta", "Gambar 10"),
           ("10 Evaluasi", "masker, ΔNDVI, NDVI akhir", "CSV 150 titik, metrik, Gambar 04"),
           ("11 Machine learning", "12 reflektans di 150 titik", "metrik RF dan SVM"),
           ("12 Galat dan validasi blok", "150 titik, dua masker", "asal false negative, metrik per blok")]

QA = [
    ("Apa alur pengolahan citranya secara singkat?", "Muat 7 kanal 4 tanggal, buang awan dengan SCL yang diperlebar 100 m, hitung NDVI, selisihkan terhadap April, ambang Otsu, opening–closing dan filter luas, ukur bercak (bentuk dan tekstur), deteksi panas SWIR di kawah, lalu evaluasi.", ["C1", "D1", "D4", "D9"]),
    ("Kenapa NDVI dan bukan warna RGB?", "Kerusakan vegetasi paling jelas pada kontras NIR dan merah. NIR tidak ada pada citra RGB.", ["D1", "A3"]),
    ("Dari mana angka 0,2397?", "Dari Otsu pada ΔNDVI > 0,05 di vegetasi pasangan April–November. Implementasi sendiri memberi angka yang sama dengan scikit-image.", ["D4"]),
    ("Kenapa masker awan diperlebar 100 m?", "Tepi awan dan kabut tipis lolos dari SCL dan terbaca sebagai penurunan NDVI. Tanpa pelebaran luas November 731,8 ha, dengan 100 m menjadi 405,4 ha.", ["C5"]),
    ("Kenapa opening dulu baru closing?", "Opening membuang bintik terlebih dulu. Bila closing lebih dulu, bintik yang berdekatan bisa menyatu dan lolos.", ["D9"]),
    ("Jadi yang paling parah di tanggal mana?", "Untuk luas vegetasi turun, 26 Oktober (5.003,94 ha; tetap tertinggi pada persen vegetasi teramati dan area bersama), tetapi angka itu ikut dipengaruhi kabut. Untuk jumlah piksel panas, April (126) sedikit di atas Oktober (116). Jangan menyebut satu tanggal puncak untuk semua ukuran.", ["E4", "D5"]),
    ("Kenapa November jauh lebih kecil daripada Oktober?", "NDVI November naik lagi ke 0,7537. Sebagian penurunan Oktober kemungkinan akibat kabut atau abu di udara, dan awan November menutup 45,91% area setelah diperlebar. Ini bukan bukti vegetasi sudah pulih.", ["C6", "C1"]),
    ("Apakah penurunan NDVI pasti karena abu vulkanik?", "Tidak bisa dipastikan dari NDVI saja. Kabut, awan tipis, atau pembukaan lahan juga menurunkannya. Bercak terbesar (127,52 ha) berada sekitar 9 km di timur laut kawah, di bawah kabut.", ["D2"]),
    ("Apakah precision 100% berarti metodenya sempurna?", "Tidak. Acuan dibuat otomatis dari NDVI yang sama, dan titik aman dipilih jauh di bawah ambang. Angka itu menunjukkan konsistensi, bukan akurasi lapangan.", ["F10"]),
    ("Kenapa recall 82,67%?", "Semua titik acuan rusak lolos ambang. Yang hilang, 13 titik, terbuang oleh opening–closing (12) dan filter 25 piksel (1).", ["D11", "F4"]),
    ("Apa keterbatasan utama proyek ini?", "Awan tebal dan kabut, tidak ada validasi lapangan, titik acuan otomatis (bukan visual) sehingga evaluasinya sirkular, ambang SWIR manual, kanal SWIR aslinya 20 m, dan belum ada pembanding Landsat.", ["C1", "F10", "A3"]),
]

judul_p = f"Panduan Belajar PCD Line-by-Line: Erupsi Gunung Ibu ({len(cells)} Sel)"
total = sum(len(c[0]) for c in cells)
body = f"""<h1>{judul_p}</h1>
<div class="lead"><p>Dokumen ini menjelaskan setiap baris kode pada {len(cells)} sel notebook <code>Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb</code>, total {total} baris. Kode dan output dibaca langsung dari notebook, jadi nomor baris selalu cocok.</p>
<p><b>Pasangan dokumen:</b> <i>{esc(judul_k)}</i> adalah glosarium. Dokumen ini menjawab <i>kenapa konsep dipakai di baris itu</i>; glosarium menjawab <i>apa konsep itu</i>. Cari kode topik seperti {chip("D4")} (Metode Otsu) di glosarium.</p></div>
<h2>Peta Kode Topik Glosarium</h2>{peta()}
<h2 class="baru">0. Data dari Mana? dan Peta Input–Output</h2>
<ol><li>Citra Sentinel-2 Level-2A diunduh dari Copernicus Data Space Ecosystem, dipotong pada poligon <code>aoi_gunung_ibu.geojson</code>.</li>
<li>Untuk tiap tanggal ada 7 berkas GeoTIFF <code>float32</code> (B02, B03, B04, B08, B11, B12, SCL) di <code>dataset/&lt;tanggal&gt;/</code>.</li>
<li><code>dataset/metadata_scene.json</code> mencatat tanggal, misi, ID produk, dan persentase awan.</li>
<li>Semua keluaran ditulis ke <code>hasil/</code>.</li></ol>
<table class="map"><tr><th>Sel</th><th>Input</th><th>Output</th></tr>{"".join(f"<tr><td>{a}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in PETA_IO)}</table>
{"".join(sec_html(s) for s in secs)}
<h2>{len(cells)+1}. Tanya-Jawab Inti Persiapan Presentasi</h2>
<dl class="qa">{"".join(f'<dt>{i}. {esc(q)} {"".join(chip(c) for c in cs)}</dt><dd>{esc(a)}</dd>' for i, (q, a, cs) in enumerate(QA, 1))}</dl>"""
PANDUAN = page("Panduan PCD Line-by-Line — Erupsi Gunung Ibu", body)

tool = os.path.join(tempfile.mkdtemp(), "pdf")
subprocess.run(["swiftc", os.path.join(HERE, "pdf.swift"), "-o", tool], check=True)
for name, doc in (("Konsep-PCD-Gunung-Ibu", KONSEP), ("Panduan-PCD-Line-by-Line-Gunung-Ibu", PANDUAN)):
    src = os.path.join(HERE, f".{name}.html")
    open(src, "w").write(doc)
    try:
        subprocess.run([tool, src, os.path.join(OUT, name + ".pdf"), os.path.join(HERE, "paginate.js")], check=True)
    finally:
        if "--keep-html" not in sys.argv:
            os.remove(src)
print(f"{len(topics)} topik, {sum(len(s['blocks']) for s in secs)} blok, {total} baris kode")
