"""Unduh potongan AOI citra Landsat 8/9 Collection 2 Level-2 (USGS) lewat Microsoft Planetary Computer.

Jalankan dari akar repositori:  python3 skrip/unduh_landsat.py
"""
import json, os, urllib.request
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://planetarycomputer.microsoft.com/api"
SCENE = {  # tanggal Sentinel-2 pasangannya -> ID scene Landsat
    "2026-04-26": "LC09_L2SP_110059_20260427_02_T1",
    "2026-08-02": "LC09_L2SP_110059_20260801_02_T1",
    "2026-10-26": "LC09_L2SP_110059_20261020_02_T1",
    "2026-11-25": "LC08_L2SP_110059_20261129_02_T1",
}
KANAL = ["red", "nir08", "swir16", "swir22", "qa_pixel"]


def ambil(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


ring = json.load(open(os.path.join(ROOT, "aoi_gunung_ibu.geojson")))["features"][0]["geometry"]["coordinates"][0]
lon, lat = zip(*ring)
token = ambil(f"{API}/sas/v1/token/landsat-c2-l2")["token"]
catatan = []

for tgl, sid in SCENE.items():
    item = ambil(f"{API}/stac/v1/collections/landsat-c2-l2/items/{sid}")
    folder = os.path.join(ROOT, "dataset", "landsat", item["properties"]["datetime"][:10])
    os.makedirs(folder, exist_ok=True)
    for k in KANAL:
        with rasterio.open(item["assets"][k]["href"] + "?" + token) as src:
            b = transform_bounds("EPSG:4326", src.crs, min(lon), min(lat), max(lon), max(lat))
            w = from_bounds(*b, src.transform).round_offsets().round_lengths()
            data = src.read(1, window=w)
            profil = dict(driver="GTiff", height=data.shape[0], width=data.shape[1], count=1,
                          dtype=data.dtype, crs=src.crs, transform=src.window_transform(w), compress="deflate")
        with rasterio.open(os.path.join(folder, f"{k}.tif"), "w", **profil) as dst:
            dst.write(data, 1)
    catatan.append({"pasangan_sentinel": tgl, "id_produk": sid, "waktu_utc": item["properties"]["datetime"][:19],
                    "misi": item["properties"]["platform"], "awan_scene_pct": item["properties"]["eo:cloud_cover"]})
    print(tgl, sid, data.shape)

json.dump(catatan, open(os.path.join(ROOT, "dataset", "landsat", "metadata_landsat.json"), "w"), indent=2)
