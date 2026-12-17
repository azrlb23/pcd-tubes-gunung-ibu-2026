"""Peta wilayah kajian (AOI) di atas komposit warna asli 26 April 2026.

Jalankan dari akar repositori:  python3 skrip/peta_aoi.py
"""
import os
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from rasterio.warp import transform as ubah
from umum import *

b, meta = s2(DATES[0])
T = meta["transform"]
rgb = np.stack([b["B04"], b["B03"], b["B02"]], -1)
lo, hi = np.percentile(rgb, [2, 98])
H, W = meta["shape"]
kiri, atas = T.c, T.f
kanan, bawah = kiri + T.a * W, atas + T.e * H

fig, ax = plt.subplots(figsize=(8.6, 8))
ax.imshow(np.clip((rgb - lo) / (hi - lo), 0, 1), extent=[kiri / 1000, kanan / 1000, bawah / 1000, atas / 1000])
kx, ky = (kiri + T.a * (KAWAH[1] + 0.5)) / 1000, (atas + T.e * (KAWAH[0] + 0.5)) / 1000
ax.plot(kx, ky, "^", color="white", mec="red", ms=11, label="Kawah (anomali panas 26 April)")
ax.add_patch(Circle((kx, ky), 1.0, fill=False, color="white", lw=1.2, ls="--", label="Radius 1 km"))
x0, y0 = kiri / 1000 + 0.8, bawah / 1000 + 0.8
ax.plot([x0, x0 + 2], [y0, y0], color="white", lw=4)
ax.text(x0 + 1, y0 + 0.3, "2 km", color="white", ha="center", fontsize=9)
xu, yu = kanan / 1000 - 0.9, atas / 1000 - 2.2
ax.annotate("U", (xu, yu + 1.4), (xu, yu), color="white", ha="center", arrowprops=dict(arrowstyle="->", color="white", lw=2))
lon, lat = ubah(meta["crs"], "EPSG:4326", [kiri, kanan], [bawah, atas])
ax.set_title(f"Wilayah kajian Gunung Ibu, Halmahera Barat (17,5 × 15,2 km)\n"
             f"{lat[0]:.3f}–{lat[1]:.3f}° LU, {lon[0]:.3f}–{lon[1]:.3f}° BT".replace(".", ","), fontsize=10)
ax.set_xlabel("Timur, km (UTM 52N, EPSG:32652)")
ax.set_ylabel("Utara, km")
ax.legend(loc="upper left", fontsize=8)
fig.text(0.5, 0.01, "Contains modified Copernicus Sentinel data 2026", ha="center", fontsize=8, style="italic")
plt.tight_layout(rect=[0, 0.02, 1, 1])
plt.savefig(os.path.join(HASIL, "12_peta_aoi.png"), dpi=150)
