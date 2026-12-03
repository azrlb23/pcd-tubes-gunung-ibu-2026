# Pemetaan Zona Kerusakan Vegetasi dan Deteksi Anomali Panas SWIR Akibat Erupsi Gunung Ibu 2026

Repositori ini memuat alur pengolahan citra penginderaan jauh untuk Tugas Besar mata kuliah Pengolahan Citra Digital (IF2514505) Semester Gasal 2026/2027, Program Studi Informatika, Institut Teknologi Kalimantan. Kajian ini mengukur dampak fisik rangkaian erupsi Gunung Ibu di Kabupaten Halmahera Barat, Maluku Utara sepanjang tahun 2026 dengan memanfaatkan nilai reflektans permukaan (*surface reflectance*) asli dari citra satelit Sentinel-2 Level-2A.

## Anggota Kelompok 11

| No | Nama | NIM | Peran |
|---:|---|---|---|
| 1 | Mochammad Azriel Albian Putra | 11241045 | Akuisisi & validasi GeoTIFF, *pipeline* pra-pemrosesan dan segmentasi Python |
| 2 | Nabilah Al Fadiyah | 11241067 | Penyusunan *baseline* 150 titik evaluasi, ekstraksi fitur, dan perhitungan metrik |
| 3 | Juan Resq Sukardi | - | Dokumentasi metadata *scene*, visualisasi peta tematik, dan penyusunan laporan |

## Latar Belakang dan Pertanyaan Penelitian

Sepanjang tahun 2026, aktivitas vulkanik Gunung Ibu berada pada status Level II (Waspada) dengan rangkaian letusan yang berlanjut hingga Oktober dan November 2026. Material abu vulkanik serta lontaran piroklastik merusak vegetasi di lereng kawah, sementara material bersuhu tinggi memunculkan anomali termal pada kanal inframerah gelombang pendek (*Short-Wave Infrared*, SWIR). Karena kawasan puncak berada dalam zona bahaya PVMBG dengan akses lapangan terbatas, pemantauan kuantitatif dilakukan memakai data citra satelit terbuka.

Tiga pertanyaan terukur yang dijawab dalam proyek ini adalah sebagai berikut.

1. Berapa hektare (ha) luas area vegetasi di sekitar kawah Gunung Ibu yang mengalami penurunan nilai *Normalized Difference Vegetation Index* (NDVI) antara tanggal 26 April 2026 dan 25 November 2026, serta berapa jumlah bercak (*patch*) terpisah yang terbentuk?
2. Apakah anomali panas pada kanal B11 dan B12 (SWIR) terdeteksi di kawah aktif, dan berapa luas area serta nilai reflektans maksimumnya pada kedua tanggal tersebut?
3. Bagaimana karakteristik geometri zona terdampak (luas, keliling, kekompakan, dan eksentrisitas), serta berapa akurasi, presisi, *recall*, dan IoU hasil segmentasi terhadap *baseline* 150 titik referensi?

## Wilayah Kajian dan Data Citra

Wilayah kajian (*Area of Interest*, AOI) berpusat di kawah Gunung Ibu pada koordinat 1,488° LU dan 127,630° BT. Batas poligon disimpan di [`aoi_gunung_ibu.geojson`](aoi_gunung_ibu.geojson) dengan cakupan $1517 \times 1750$ piksel pada resolusi spasial 10 m (sekitar $15,2 \times 17,5\text{ km}$, proyeksi `EPSG:32652` / WGS 84 UTM Zone 52N). Seluruh pengolahan memakai berkas GeoTIFF mentah bertipe `float32` dari Copernicus Data Space Ecosystem.

| Peran | Misi & Level | ID Produk | Waktu Akuisisi (UTC) | Awan Scene / AOI | Kanal |
|---|---|---|---|---|---|
| Sebelum Erupsi (*Baseline*) | Sentinel-2A L2A | `S2A_MSIL2A_20260426T015641_N0512_R117_T52NCG_20260426T045812.SAFE` | `2026-04-26 01:57:25` | 2,91% / 10,02% | B02, B03, B04, B08, B11, B12, SCL |
| Sesudah Erupsi | Sentinel-2B L2A | `S2B_MSIL2A_20261125T015619_N0513_R117_T52NCG_20261125T043925.SAFE` | `2026-11-25 01:57:11` | 24,29% / 33,37% | B02, B03, B04, B08, B11, B12, SCL |

## Ringkasan Metodologi dan Hasil Utama

*Pipeline* di dalam [`Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb`](Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb) berjalan dalam empat tahap utama: pembersihan awan dan bayangan berbasis lapisan `SCL` (kelas 0, 3, 8, 9, 10), segmentasi perubahan vegetasi melalui $\Delta\text{NDVI}$ dan ambang otomatis Otsu yang diperhalus memakai morfologi biner (`opening` dan `closing` cakram berjari-jari 2 serta penyaringan area $< 0,25\text{ ha}$), deteksi anomali panas pada kanal `B12` dan `B11`, serta ekstraksi fitur geometri dan evaluasi terhadap 150 titik acuan.

1. **Kerusakan Vegetasi ($\Delta\text{NDVI}$ + Morfologi):** Rata-rata NDVI di area bebas awan turun dari **0,8054** (26 April 2026) menjadi **0,7454** (25 November 2026), dengan ambang Otsu **0,2459**. Setelah pembersihan morfologi, terukur total luas area terdampak sebesar **699,16 ha** (69.940 piksel) yang terpecah menjadi **313 bercak**. Dua bercak utama di lereng kawah memiliki luas **197,53 ha** (kekompakan 0,070; eksentrisitas 0,800) dan **120,29 ha** (kekompakan 0,090; eksentrisitas 0,826).
2. **Anomali Panas SWIR (`B11` dan `B12`):** Anomali termal kawah aktif terdeteksi konsisten pada kedua periode. Pada 26 April 2026 tercatat **126 piksel (1,26 ha)** dengan reflektans maksimum `B12 = 1,5085` dan rasio `B12/B11 = 7,013` di koordinat `(684, 901)`. Pada 25 November 2026 tercatat **67 piksel (0,67 ha)** dengan `B12 = 1,3278` dan rasio `4,644` di koordinat `(681, 927)`, karena sebagian kawah tertutup asap letusan dan awan tipis.
3. **Evaluasi *Baseline* 150 Titik:** Pengujian masker akhir terhadap 75 titik kerusakan kuat dan 75 titik vegetasi stabil menghasilkan matriks kebingungan `TP = 57`, `FP = 0`, `TN = 75`, `FN = 18`, dengan **Accuracy 88,00%**, **Precision 100,00%**, **Recall 76,00%**, **F1-Score 86,36%**, dan **IoU 76,00%**. Area bebas awan bersama pada kedua tanggal mencakup **60,69%** wilayah AOI (1.611.174 piksel).

### Visualisasi Hasil

| Perbandingan RGB & False-Color SWIR | Segmentasi Kerusakan ΔNDVI |
|---|---|
| ![Perbandingan Citra](hasil/01_perbandingan_rgb_swir.png) | ![Segmentasi NDVI](hasil/02_segmentasi_ndvi.png) |
| **Deteksi Anomali Panas SWIR** | **Evaluasi Baseline 150 Titik** |
| ![Anomali Panas SWIR](hasil/03_anomali_panas_swir.png) | ![Evaluasi Baseline](hasil/04_evaluasi_baseline.png) |

*Atribusi data: Contains modified Copernicus Sentinel data 2026.*

## Struktur Repositori

```text
.
├── aoi_gunung_ibu.geojson                       # Batas poligon wilayah kajian (AOI)
├── Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb      # Notebook pipeline utama (sudah dieksekusi penuh)
├── dataset/
│   ├── metadata_scene.json                      # Tabel metadata lengkap kedua scene Sentinel-2
│   ├── 2026-04-26/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
│   └── 2026-11-25/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
├── hasil/
│   ├── 01_perbandingan_rgb_swir.png             # Visualisasi RGB & SWIR sebelum-sesudah
│   ├── 02_segmentasi_ndvi.png                   # Peta NDVI, ΔNDVI, dan masker bersih
│   ├── 03_anomali_panas_swir.png                # Zoom kawah 2x2 km & intensitas B12
│   ├── 04_evaluasi_baseline.png                 # Confusion matrix & sebaran titik acuan
│   ├── baseline_150_titik.csv                   # Koordinat dan nilai spektral 150 titik evaluasi
│   └── fitur_bercak_kerusakan.csv               # Tabel fitur geometri 313 bercak terdampak
├── requirements.txt                             # Daftar pustaka Python yang diperlukan
└── README.md
```

## Cara Menjalankan Ulang

1. Siapkan lingkungan Python 3.10+ lalu pasang seluruh dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Buka dan jalankan sel secara berurutan pada [`Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb`](Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb). Seluruh keluaran grafik dan berkas CSV akan ditulis ulang ke dalam folder `hasil/`.

## Rujukan

* European Space Agency (ESA) (2026) *Copernicus Sentinel-2 L2A Surface Reflectance Data (2026-04-26 & 2026-11-25)*. Contains modified Copernicus Sentinel data 2026. Tersedia di: Copernicus Data Space Ecosystem (`https://browser.dataspace.copernicus.eu/`).
* Gonzalez, R.C. dan Woods, R.E. (2018) *Digital Image Processing*, edisi ke-4. New York: Pearson.
* Pusat Vulkanologi dan Mitigasi Bencana Geologi (PVMBG) (2026) *Laporan Aktivitas Gunung Api Ibu, Halmahera Barat, Maluku Utara*. MAGMA Indonesia, Badan Geologi Kementerian ESDM.
