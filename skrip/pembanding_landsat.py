"""Bandingkan penurunan NDVI dan anomali panas Sentinel-2 dengan Landsat 8/9 pada grid 30 m yang sama.

Jalankan dari akar repositori:  python3 skrip/pembanding_landsat.py
"""
import csv, json, os
import matplotlib.pyplot as plt
import numpy as np, rasterio
from affine import Affine
from rasterio.warp import reproject, Resampling
from umum import *

LS = os.path.join(ROOT, "dataset", "landsat")
catatan = {c["pasangan_sentinel"]: c for c in json.load(open(os.path.join(LS, "metadata_landsat.json")))}
_, meta = s2(DATES[0])
H, W = (meta["shape"][0] // 3, meta["shape"][1] // 3)
grid = meta["transform"] * Affine.scale(3)
px_ha = abs(grid.a * grid.e) / 10000


def blok(a):
    return a[:H * 3, :W * 3].reshape(H, 3, W, 3)


def sentinel(tgl):
    b, _ = s2(tgl)
    awan = blok(perlebar(np.isin(b["SCL"], [0, 3, 8, 9, 10]), 10)).any((1, 3))
    return {k: blok(b[k]).mean((1, 3)) for k in ["B04", "B08", "B11", "B12"]}, awan


def landsat(tgl):
    folder = os.path.join(LS, catatan[tgl]["waktu_utc"][:10])
    keluar = {}
    for k in ["red", "nir08", "swir16", "swir22", "qa_pixel"]:
        with rasterio.open(os.path.join(folder, f"{k}.tif")) as src:
            tujuan = np.zeros((H, W), np.float32 if k != "qa_pixel" else np.uint16)
            reproject(src.read(1), tujuan, src_transform=src.transform, src_crs=src.crs,
                      dst_transform=grid, dst_crs=meta["crs"],
                      resampling=Resampling.nearest if k == "qa_pixel" else Resampling.bilinear)
        # faktor skala resmi Collection 2 Level-2
        keluar[k] = tujuan if k == "qa_pixel" else tujuan * 0.0000275 - 0.2
    awan = perlebar((keluar["qa_pixel"] & 0b11111) > 0, 3)  # isi kosong, awan, sirus, bayangan; +90 m
    return {"B04": keluar["red"], "B08": keluar["nir08"], "B11": keluar["swir16"], "B12": keluar["swir22"]}, awan


S = {d: sentinel(d) for d in DATES}
L = {d: landsat(d) for d in DATES}
baris, gambar = [], []
yy, xx = np.indices((H, W))
dekat = np.hypot(yy * 3 + 1 - KAWAH[0], xx * 3 + 1 - KAWAH[1]) * 10 <= 1000
a = DATES[0]
for d in DATES:
    panas = {}
    for nama, data in (("s2", S[d]), ("ls", L[d])):
        b = data[0]  # piksel awan tidak dibuang di kawah, sama seperti notebook
        panas[nama] = dekat & (b["B12"] > 0.45) & (b["B12"] / (b["B11"] + 1e-6) > 1.15) & (b["B04"] < 0.35)
    r = {"tanggal_sentinel": d, "tanggal_landsat": catatan[d]["waktu_utc"][:10],
         "panas_s2_ha": round(panas["s2"].sum() * px_ha, 2), "panas_landsat_ha": round(panas["ls"].sum() * px_ha, 2),
         "maks_swir2_s2": round(float(S[d][0]["B12"][dekat].max()), 3),
         "maks_swir2_landsat": round(float(L[d][0]["B12"][dekat].max()), 3)}
    if d != a:
        valid = ~(S[a][1] | S[d][1] | L[a][1] | L[d][1])
        m = {}
        for nama, X in (("s2", S), ("ls", L)):
            n0, n1 = (ndvi(X[t][0]["B08"], X[t][0]["B04"]) for t in (a, d))
            m[nama] = valid & (n0 > 0.35) & (n0 - n1 > AMBANG)
            r[f"ndvi_{nama}"] = round(float(n1[valid].mean()), 4)
            r[f"turun_{nama}_ha"] = round(float(m[nama].sum() * px_ha), 2)
        gab = (m["s2"] | m["ls"]).sum()
        r["iou_pct"] = round(float((m["s2"] & m["ls"]).sum() / gab * 100), 2) if gab else 0
        r["area_bersama_pct"] = round(float(valid.mean() * 100), 2)
        gambar.append((d, r, m, valid))
    baris.append(r)

kolom = list(baris[1])
with open(os.path.join(HASIL, "pembanding_landsat.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, kolom)
    w.writeheader()
    w.writerows(baris)
for r in baris:
    print(r)

fig, ax = plt.subplots(1, 3, figsize=(15, 5.6))
for axis, (d, r, m, valid) in zip(ax, gambar):
    img = np.where(valid[..., None], 0.25, 0.65) * np.ones((H, W, 3))
    img[m["s2"] & m["ls"]] = (0.85, 0.1, 0.1)
    img[m["s2"] & ~m["ls"]] = (1.0, 0.8, 0.1)
    img[m["ls"] & ~m["s2"]] = (0.1, 0.6, 1.0)
    axis.imshow(img)
    axis.set_title(f"S2 {d} / Landsat {r['tanggal_landsat']}\nIoU {r['iou_pct']:.1f}%".replace(".", ","), fontsize=10)
    axis.axis("off")
fig.suptitle("Penurunan NDVI terhadap April: merah = keduanya, kuning = hanya Sentinel-2, biru = hanya Landsat, abu terang = tidak teramati", fontsize=10)
fig.text(0.5, 0.01, "Contains modified Copernicus Sentinel data 2026 · Landsat imagery courtesy of the U.S. Geological Survey", ha="center", fontsize=8, style="italic")
plt.tight_layout()
plt.savefig(os.path.join(HASIL, "11_pembanding_landsat.png"), dpi=140)
