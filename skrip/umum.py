"""Pemuatan data bersama untuk skrip pelengkap. Parameternya sama dengan notebook."""
import json, os
import cv2, numpy as np, rasterio
from skimage.morphology import disk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HASIL = os.path.join(ROOT, "hasil")
META = json.load(open(os.path.join(ROOT, "dataset", "metadata_scene.json")))
DATES = [m["tanggal"] for m in META]
AMBANG = 0.2397  # ambang Otsu dari notebook
KAWAH = (684, 900)  # (baris, kolom), sama dengan notebook


def s2(tgl):
    bands, meta = {}, None
    for b in ["B02", "B03", "B04", "B08", "B11", "B12", "SCL"]:
        p = os.path.join(ROOT, "dataset", tgl, f"{tgl}-00_00_{tgl}-23_59_Sentinel-2_L2A_{b}_(Raw).tiff")
        with rasterio.open(p) as src:
            bands[b] = src.read(1)
            meta = meta or {"crs": src.crs, "transform": src.transform, "shape": src.shape}
    return bands, meta


def perlebar(mask, px):
    return cv2.dilate(mask.astype(np.uint8), disk(px).astype(np.uint8)) > 0


def ndvi(nir, red):
    return (nir - red) / (nir + red + 1e-6)
