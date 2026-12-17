# Pemetaan Zona Kerusakan Vegetasi dan Deteksi Anomali Panas SWIR Akibat Erupsi Gunung Ibu 2026

Repositori ini memuat alur pengolahan citra penginderaan jauh untuk Tugas Besar mata kuliah Pengolahan Citra Digital (IF2514505) Semester Gasal 2026/2027, Program Studi Informatika, Institut Teknologi Kalimantan. Kajian ini mengukur dampak fisik rangkaian erupsi Gunung Ibu di Kabupaten Halmahera Barat, Maluku Utara sepanjang tahun 2026 dengan memanfaatkan nilai reflektans permukaan (*surface reflectance*) asli dari citra satelit Sentinel-2 Level-2A.

## Anggota Kelompok 11

| No | Nama | NIM | Peran |
|---:|---|---|---|
| 1 | Mochammad Azriel Albian Putra | 11241045 | Akuisisi & validasi GeoTIFF, *pipeline* pra-pemrosesan dan segmentasi Python |
| 2 | Nabilah Al Fadiyah | 11241067 | Ekstraksi fitur, perhitungan metrik, dan pelabelan visual 150 titik (belum dikerjakan; titik saat ini otomatis) |
| 3 | Juan Resq Sukardi | 11231033 | Dokumentasi metadata *scene*, visualisasi peta tematik, dan penyusunan laporan |

## Latar Belakang dan Pertanyaan Penelitian

Sepanjang tahun 2026, aktivitas vulkanik Gunung Ibu berada pada status Level II (Waspada) dengan rangkaian letusan yang berlanjut hingga Oktober dan November 2026. Material abu vulkanik serta lontaran piroklastik berpotensi merusak vegetasi di lereng kawah, sementara material bersuhu tinggi memunculkan anomali termal pada kanal inframerah gelombang pendek (*Short-Wave Infrared*, SWIR). Karena kawasan puncak berada dalam zona bahaya PVMBG dengan akses lapangan terbatas, pemantauan kuantitatif dilakukan memakai data citra satelit terbuka.

Tiga pertanyaan terukur yang dijawab dalam proyek ini adalah sebagai berikut.

1. Berapa hektare (ha) dinamika luas area vegetasi di sekitar kawah Gunung Ibu yang mengalami penurunan nilai *Normalized Difference Vegetation Index* (NDVI) pada empat tanggal pengamatan (`2026-04-26`, `2026-08-02`, `2026-10-26`, dan `2026-11-25`), serta berapa jumlah bercak (*patch*) terpisah yang terbentuk?
2. Bagaimana perkembangan anomali panas pada kanal B11 dan B12 (SWIR) di kawah aktif sepanjang keempat tanggal tersebut, termasuk luas area dan nilai reflektans maksimumnya?
3. Bagaimana karakteristik geometri zona terdampak (luas, keliling, kekompakan, dan eksentrisitas), serta berapa akurasi, presisi, *recall*, dan IoU hasil segmentasi terhadap *baseline* 150 titik referensi?

## Wilayah Kajian dan Data Citra

Wilayah kajian (*Area of Interest*, AOI) berpusat di kawah Gunung Ibu pada koordinat 1,488° LU dan 127,630° BT. Batas poligon disimpan di [`aoi_gunung_ibu.geojson`](aoi_gunung_ibu.geojson) dengan cakupan $1517 \times 1750$ piksel pada resolusi spasial 10 m (sekitar $17,5 \times 15,2\text{ km}$, proyeksi `EPSG:32652` / WGS 84 UTM Zone 52N). Seluruh pengolahan memakai berkas GeoTIFF mentah bertipe `float32` dari Copernicus Data Space Ecosystem untuk empat waktu akuisisi berurutan.

### Tabel Metadata Scene

Label fase berikut mengikuti [`dataset/metadata_scene.json`](dataset/metadata_scene.json), sumber metadata resmi yang juga dipakai dan dicetak langsung oleh Bagian 0 notebook.

| Peran / Fase | Misi & Level | ID Produk | Waktu Akuisisi (UTC) | Awan Scene / AOI | Kanal |
|---|---|---|---|---|---|
| 1. Baseline Awal (Acuan April, gunung sudah aktif) | Sentinel-2A L2A | `S2A_MSIL2A_20260426T015641_N0512_R117_T52NCG_20260426T045812.SAFE` | `2026-04-26 01:57:25` | 2,91% / 10,02% | B02, B03, B04, B08, B11, B12, SCL |
| 2. Pertengahan Tahun (Pra-Agustus) | Sentinel-2C L2A | `S2C_MSIL2A_20260802T015401_N0512_R117_T52NCG_20260802T053713.SAFE` | `2026-08-02 01:57:10` | 2,91% / 6,8% | B02, B03, B04, B08, B11, B12, SCL |
| 3. Puncak Erupsi Oktober 2026 | Sentinel-2B L2A | `S2B_MSIL2A_20261026T015359_N0513_R117_T52NCG_20261026T043733.SAFE` | `2026-10-26 01:57:09` | 11,36% / 30,1% | B02, B03, B04, B08, B11, B12, SCL |
| 4. Kondisi Akhir (Pasca-November) | Sentinel-2B L2A | `S2B_MSIL2A_20261125T015619_N0513_R117_T52NCG_20261125T043925.SAFE` | `2026-11-25 01:57:11` | 24,29% / 33,37% | B02, B03, B04, B08, B11, B12, SCL |

Seluruh scene berbagi resolusi spasial dan sistem koordinat yang sama: $1517 \times 1750$ piksel pada 10 m/piksel, proyeksi `EPSG:32652` (WGS 84 UTM Zone 52N).

## Ringkasan Metodologi dan Hasil Utama

*Pipeline* di dalam [`Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb`](Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb) berjalan mengikuti tujuh tahap (lihat tabel di bawah). Intinya: pembersihan awan dan bayangan berbasis lapisan `SCL` (kelas 0, 3, 8, 9, 10) dengan luas tiap tanggal dihitung pada piksel yang bebas awan di tanggal tersebut dan di *baseline* (46,85% sampai 76,01% AOI, masker awan diperlebar 100 m), segmentasi perubahan vegetasi melalui $\Delta\text{NDVI}$ relatif terhadap *baseline* `2026-04-26` dan ambang otomatis Otsu (`0,2397`) yang diperhalus memakai morfologi biner (`opening` dan `closing` cakram berjari-jari 2 serta penyaringan area $< 0,25\text{ ha}$), deteksi anomali panas pada kanal `B12` dan `B11`, serta ekstraksi fitur geometri dan evaluasi terhadap 150 titik acuan.

1. **Dinamika Kerusakan Vegetasi ($\Delta\text{NDVI}$ + Morfologi):** Rata-rata NDVI piksel bebas awan berturut-turut **0,8003**, **0,7380**, **0,5785**, dan **0,7537**. Luas terdampak **3.944,37 ha** (142 bercak) pada `2026-08-02`, **5.003,94 ha** (444 bercak) pada `2026-10-26`, dan **405,39 ha** (197 bercak) pada `2026-11-25`. Angka Oktober adalah yang terbesar di antara empat citra, bukan bukti puncak erupsi. Dua bercak terbesar pada `2026-11-25` berluas **127,52 ha** (sekitar 9 km timur laut kawah, tertutup kabut tipis sehingga kemungkinan bukan kerusakan) dan **64,99 ha** (sekitar 3 km timur-tenggara, di tepi awan).
2. **Anomali Panas SWIR (`B11` dan `B12`):** Dihitung dalam radius 1 km dari kawah dan terdeteksi pada keempat tanggal:

| Tanggal | Piksel (ha) | Maks B11 | Maks B12 | Maks B12/B11 |
|---|---|---|---|---|
| `2026-04-26` | 126 (1,26) | 0,5262 | 1,5085 | 7,013 |
| `2026-08-02` | 20 (0,20) | 0,1853 | 0,7311 | 4,327 |
| `2026-10-26` | 116 (1,16) | 0,2397 | 1,4597 | 8,266 |
| `2026-11-25` | 60 (0,60) | 0,3162 | 1,3278 | 4,644 |

3. **Evaluasi *Baseline* 150 Titik:** Pengujian masker akhir (`2026-11-25` vs `2026-04-26`) terhadap 75 titik kerusakan kuat dan 75 titik vegetasi stabil menghasilkan matriks kebingungan `TP = 62`, `FP = 0`, `TN = 75`, `FN = 13`, dengan **Accuracy 91,33%**, **Precision 100,00%**, **Recall 82,67%**, **F1-Score 90,51%**, dan **IoU 82,67%**. Sebagai pembanding opsional *Machine Learning* (5-Fold Stratified CV pada 12 fitur reflektans pra & pasca-erupsi), **Random Forest** (Breiman, 2001) dan **SVM RBF** (Cortes & Vapnik, 1995) mencapai **Accuracy 100,00%** dan **99,33%** (keduanya sirkular karena label dibuat dari kanal yang menjadi fitur).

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
│   ├── metadata_scene.json                      # Tabel metadata lengkap keempat scene Sentinel-2
│   ├── 2026-04-26/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
│   ├── 2026-08-02/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
│   ├── 2026-10-26/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
│   └── 2026-11-25/                              # Kanal GeoTIFF mentah (B02, B03, B04, B08, B11, B12, SCL)
├── hasil/
│   ├── 01_perbandingan_rgb_swir.png             # Visualisasi RGB & SWIR keempat tanggal
│   ├── 02_segmentasi_ndvi.png                   # Peta NDVI, tren ΔNDVI, dan masker bersih
│   ├── 03_anomali_panas_swir.png                # Zoom kawah 2x2 km & kanal B12
│   ├── 04_evaluasi_baseline.png                 # Confusion matrix & sebaran titik acuan
│   ├── 05–07_*.png                              # Histogram kanal, NDVI, tutupan awan
│   ├── 08_prapemrosesan_sebelum_sesudah.png
│   ├── 09_perbandingan_segmentasi.png
│   ├── 10_peta_hasil.png
│   ├── statistik_kanal.csv
│   ├── sensitivitas_parameter.csv
│   ├── fitur_tekstur_kontur.csv
│   ├── baseline_150_titik.csv                   # Koordinat dan nilai spektral 150 titik evaluasi
│   ├── fitur_bercak_kerusakan.csv               # Tabel fitur geometri 197 bercak terdampak
│   └── ringkasan_4_tanggal.csv                  # Ringkasan metrik NDVI, kerusakan, 4 tanggal
├── requirements.txt                             # Daftar pustaka Python yang diperlukan
└── README.md
```

## Cara Menjalankan Ulang

1. Siapkan lingkungan Python 3.12 lalu pasang seluruh dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Buka dan jalankan sel secara berurutan pada [`Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb`](Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb). Seluruh keluaran grafik dan berkas CSV akan ditulis ulang ke dalam folder `hasil/`.

## Rujukan

* Breiman, L. (2001) 'Random Forests', *Machine Learning*, 45(1), hlm. 5–32, doi: 10.1023/A:1010933404324.
* Cortes, C. dan Vapnik, V. (1995) 'Support-Vector Networks', *Machine Learning*, 20(3), hlm. 273–297, doi: 10.1007/BF00994018.
* European Space Agency (ESA) (2026) *Copernicus Sentinel-2 L2A Surface Reflectance Data (2026-04-26, 2026-08-02, 2026-10-26, & 2026-11-25)*. Contains modified Copernicus Sentinel data 2026. Tersedia di: Copernicus Data Space Ecosystem (`https://browser.dataspace.copernicus.eu/`).
* Gonzalez, R.C. dan Woods, R.E. (2018) *Digital Image Processing*, edisi ke-4. New York: Pearson.
* Main-Knorn, M., Pflug, B., Louis, J., Debaecker, V., Müller-Wilm, U. dan Gascón, F. (2017) 'Sen2Cor for Sentinel-2', *Image and Signal Processing for Remote Sensing XXIII*, Proceedings of SPIE, Vol. 10427, doi: 10.1117/12.2278218.
* Marchese, F., Genzano, N., Neri, M., Falconieri, A., Mazzeo, G. dan Pergola, N. (2019) 'A Multi-Channel Algorithm for Mapping Volcanic Thermal Anomalies by Means of Sentinel-2 MSI and Landsat-8 OLI Data', *Remote Sensing*, 11(23), 2876, doi: 10.3390/rs11232876.
* Otsu, N. (1979) 'A Threshold Selection Method from Gray-Level Histograms', *IEEE Transactions on Systems, Man, and Cybernetics*, 9(1), hlm. 62–66, doi: 10.1109/TSMC.1979.4310076.
* Pusat Vulkanologi dan Mitigasi Bencana Geologi (PVMBG) (2026) *Laporan Aktivitas Gunung Api Ibu, Halmahera Barat, Maluku Utara*. MAGMA Indonesia, Badan Geologi Kementerian ESDM.
* Tucker, C.J. (1979) 'Red and Photographic Infrared Linear Combinations for Monitoring Vegetation', *Remote Sensing of Environment*, 8(2), hlm. 127–150, doi: 10.1016/0034-4257(79)90013-0.

## Evaluasi Baseline 150 Titik & Ekstraksi Fitur Geometri

### 1. Ekstraksi Fitur Geometri (Connected Components)
Pelabelan komponen terhubung (*connected components*) dilakukan pada masker kerusakan vegetasi bersih kondisi akhir (**2026-11-25** relatif terhadap *baseline* **2026-04-26**) untuk mengekstrak atribut fisik dan geometri setiap bercak (*patch*):
* **Total Kerusakan Persisten:** `405,39 ha` yang terbagi menjadi `197 bercak` terpisah (setelah operasi morfologi *opening/closing* radius 2 piksel dan penyaringan area `< 0,25 ha`).
* **Dua Bercak Terbesar:**
  * **Bercak 1:** `127,52 ha` | Keliling `11.261,2 m` | Kekompakan `0,126` | Eksentrisitas `0,911` | Rerata ΔNDVI `0,3441` (tertutup kabut tipis)
  * **Bercak 2:** `64,99 ha` | Keliling `4.821,4 m` | Kekompakan `0,351` | Eksentrisitas `0,902` | Rerata ΔNDVI `0,3581` (di tepi awan)
* **Catatan:** Bentuk bercak tidak membuktikan penyebabnya.

### 2. Validasi Kuantitatif (Baseline 150 Titik)
Evaluasi masker segmentasi akhir (Otsu `0,2397` + pembersihan morfologi) dilakukan terhadap **150 titik acuan terstratifikasi** yang dilabeli otomatis dengan aturan ambang NDVI pada citra Sentinel-2 L2A (terdiri dari **75 titik kerusakan vegetasi kuat** dan **75 titik vegetasi stabil**). Survei lapangan langsung tidak dilakukan karena area puncak berada di dalam radius kawasan rawan bencana PVMBG.

| Metrik Evaluasi | Segmentasi Otsu + Morfologi | Pembanding ML (Random Forest & SVM RBF) |
| :--- | :---: | :---: |
| **Confusion Matrix** | `TP=62, FP=0, TN=75, FN=13` | RF `[[75, 0], [0, 75]]`; SVM `[[74, 1], [0, 75]]` |
| **Accuracy** | `91,33%` | RF `100,00%`; SVM `99,33%` |
| **Precision** | `100,00%` | RF `100,00%`; SVM `98,68%` |
| **Recall** | `82,67%` | `100,00%` |
| **F1-Score** | `90,51%` | RF `100,00%`; SVM `99,34%` |
| **IoU** | `82,67%` | — |

### 3. Analisis Galat & Pembanding Machine Learning
* **Analisis Segmentasi Otsu + Morfologi:** Evaluasi ini bersifat sirkular karena label acuan dibuat dari NDVI yang sama dengan yang dipakai segmentasi, sehingga *Precision* `100,00%` (`FP = 0`) tidak membuktikan efektivitas morfologi maupun ketepatan di lapangan. Sebanyak `13` titik *False Negative* (`FN`) lolos ambang ΔNDVI tetapi hilang pada tahap *opening*, *closing*, dan penyaringan luas minimum.
* **Pembanding Machine Learning (Opsional):** Pengujian menggunakan *5-Fold Stratified Cross-Validation* pada 12 fitur reflektans (kanal `B02–B12` pra dan pasca-erupsi) menunjukkan model **Random Forest** dan **SVM RBF** mencapai *Accuracy* `100,00%` dan `99,33%`.

## Pelengkap Tujuh Tahap

| Tahap | Isi tambahan di notebook | Keluaran di `hasil/` |
|---|---|---|
| Eksplorasi | Statistik tiap kanal, histogram, grafik awan | `statistik_kanal.csv`, `05`–`07` |
| Prapemrosesan | Citra sebelum dan sesudah | `08_prapemrosesan_sebelum_sesudah.png` |
| Segmentasi | Metode kedua (region growing), Otsu buatan sendiri, uji sensitivitas | `09_perbandingan_segmentasi.png`, `sensitivitas_parameter.csv` |
| Fitur dan representasi | GLCM dan kode rantai buatan sendiri, peta berlegenda dan berskala | `fitur_tekstur_kontur.csv`, `10_peta_hasil.png` |
| Analisis | Penelusuran galat, validasi ML per blok 2 km, klaim–bukti–batasan | di notebook (Bagian 5C dan 7) |

Luas utama tetap memakai Otsu (405,39 ha pada 25 November). Region growing memberi 1.052,38 ha, dengan IoU antar-masker 38,04%. Titik acuan masih otomatis dan belum dilabeli secara visual.

Lingkungan uji: Python 3.12, NumPy 2.5, OpenCV 5.0, scikit-image 0.26, rasterio 1.5, matplotlib 3.11, scikit-learn 1.9. Benih acak: 2026.
