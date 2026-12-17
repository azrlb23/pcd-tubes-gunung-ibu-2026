# Pemetaan Zona Kerusakan Vegetasi dan Deteksi Anomali Panas SWIR Akibat Erupsi Gunung Ibu 2026

Repositori ini memuat alur pengolahan citra penginderaan jauh untuk Tugas Besar mata kuliah Pengolahan Citra Digital (IF2514505) Semester Gasal 2026/2027, Program Studi Informatika, Institut Teknologi Kalimantan. Kajian ini mengukur dampak fisik rangkaian erupsi Gunung Ibu di Kabupaten Halmahera Barat, Maluku Utara sepanjang tahun 2026 dengan memanfaatkan nilai reflektans permukaan (*surface reflectance*) asli dari citra satelit Sentinel-2 Level-2A.

## Anggota Kelompok 11

| No | Nama | NIM | Peran |
|---:|---|---|---|
| 1 | Mochammad Azriel Albian Putra | 11241045 | Akuisisi & validasi GeoTIFF, *pipeline* pra-pemrosesan dan segmentasi Python |
| 2 | Nabilah Al Fadiyah | 11241067 | Penyusunan *baseline* 150 titik evaluasi, ekstraksi fitur, dan perhitungan metrik |
| 3 | Juan Resq Sukardi | 11231033 | Dokumentasi metadata *scene*, visualisasi peta tematik, dan penyusunan laporan |

## Latar Belakang dan Pertanyaan Penelitian

Sepanjang tahun 2026, aktivitas vulkanik Gunung Ibu berada pada status Level II (Waspada) dengan rangkaian letusan yang berlanjut hingga Oktober dan November 2026. Material abu vulkanik serta lontaran piroklastik merusak vegetasi di lereng kawah, sementara material bersuhu tinggi memunculkan anomali termal pada kanal inframerah gelombang pendek (*Short-Wave Infrared*, SWIR). Karena kawasan puncak berada dalam zona bahaya PVMBG dengan akses lapangan terbatas, pemantauan kuantitatif dilakukan memakai data citra satelit terbuka.

Tiga pertanyaan terukur yang dijawab dalam proyek ini adalah sebagai berikut.

1. Berapa hektare (ha) dinamika luas area vegetasi di sekitar kawah Gunung Ibu yang mengalami penurunan nilai *Normalized Difference Vegetation Index* (NDVI) pada empat tanggal pengamatan (`2026-04-26`, `2026-08-02`, `2026-10-26`, dan `2026-11-25`), serta berapa jumlah bercak (*patch*) terpisah yang terbentuk?
2. Bagaimana perkembangan anomali panas pada kanal B11 dan B12 (SWIR) di kawah aktif sepanjang keempat tanggal tersebut, termasuk luas area dan nilai reflektans maksimumnya?
3. Bagaimana karakteristik geometri zona terdampak (luas, keliling, kekompakan, dan eksentrisitas), serta berapa akurasi, presisi, *recall*, dan IoU hasil segmentasi terhadap *baseline* 150 titik referensi?

## Wilayah Kajian dan Data Citra

Wilayah kajian (*Area of Interest*, AOI) berpusat di kawah Gunung Ibu pada koordinat 1,488° LU dan 127,630° BT. Batas poligon disimpan di [`aoi_gunung_ibu.geojson`](aoi_gunung_ibu.geojson) dengan cakupan $1517 \times 1750$ piksel pada resolusi spasial 10 m (sekitar $15,2 \times 17,5\text{ km}$, proyeksi `EPSG:32652` / WGS 84 UTM Zone 52N). Seluruh pengolahan memakai berkas GeoTIFF mentah bertipe `float32` dari Copernicus Data Space Ecosystem untuk empat waktu akuisisi berurutan.

### Tabel Metadata Scene

Label fase berikut mengikuti [`dataset/metadata_scene.json`](dataset/metadata_scene.json), sumber metadata resmi yang juga dipakai dan dicetak langsung oleh Bagian 0 notebook.

| Peran / Fase | Misi & Level | ID Produk | Waktu Akuisisi (UTC) | Awan Scene / AOI | Kanal |
|---|---|---|---|---|---|
| 1. Baseline Awal (Sebelum Erupsi) | Sentinel-2A L2A | `S2A_MSIL2A_20260426T015641_N0512_R117_T52NCG_20260426T045812.SAFE` | `2026-04-26 01:57:25` | 2,91% / 10,02% | B02, B03, B04, B08, B11, B12, SCL |
| 2. Pertengahan Tahun (Pra-Agustus) | Sentinel-2C L2A | `S2C_MSIL2A_20260802T015401_N0512_R117_T52NCG_20260802T053713.SAFE` | `2026-08-02 01:57:10` | 2,91% / 6,8% | B02, B03, B04, B08, B11, B12, SCL |
| 3. Puncak Erupsi Oktober 2026 | Sentinel-2B L2A | `S2B_MSIL2A_20261026T015359_N0513_R117_T52NCG_20261026T043733.SAFE` | `2026-10-26 01:57:09` | 11,36% / 30,1% | B02, B03, B04, B08, B11, B12, SCL |
| 4. Kondisi Akhir (Pasca-November) | Sentinel-2B L2A | `S2B_MSIL2A_20261125T015619_N0513_R117_T52NCG_20261125T043925.SAFE` | `2026-11-25 01:57:11` | 24,29% / 33,37% | B02, B03, B04, B08, B11, B12, SCL |

Seluruh scene berbagi resolusi spasial dan sistem koordinat yang sama: $1517 \times 1750$ piksel pada 10 m/piksel, proyeksi `EPSG:32652` (WGS 84 UTM Zone 52N).

## Ringkasan Metodologi dan Hasil Utama

*Pipeline* di dalam [`Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb`](Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb) berjalan dalam empat tahap utama: pembersihan awan dan bayangan berbasis lapisan `SCL` (kelas 0, 3, 8, 9, 10) dengan luas tiap tanggal dihitung pada piksel yang bebas awan di tanggal tersebut dan di *baseline* (60,69% sampai 84,32% AOI), segmentasi perubahan vegetasi melalui $\Delta\text{NDVI}$ relatif terhadap *baseline* `2026-04-26` dan ambang otomatis Otsu (`0,2459`) yang diperhalus memakai morfologi biner (`opening` dan `closing` cakram berjari-jari 2 serta penyaringan area $< 0,25\text{ ha}$), deteksi anomali panas pada kanal `B12` dan `B11`, serta ekstraksi fitur geometri dan evaluasi terhadap 150 titik acuan.

1. **Dinamika Kerusakan Vegetasi ($\Delta\text{NDVI}$ + Morfologi):** Rata-rata NDVI piksel bebas awan turun dari **0,7952** (`2026-04-26`) menjadi **0,7321** (`2026-08-02`) dengan luas rusak bersih **4.320,54 ha** (198 bercak), mencapai puncaknya pada `2026-10-26` dengan NDVI rata-rata **0,5632** dan luas rusak bersih **6.429,35 ha** (495 bercak), lalu berangsur pulih menjadi **0,7434** dengan luas rusak bersih **699,16 ha** (313 bercak) pada `2026-11-25`. Pada kondisi akhir `2026-11-25`, dua bercak utama (sekitar 9 km timur laut dan 3 km timur kawah) memiliki luas **197,53 ha** (keliling 18.880,8 m; kekompakan 0,070; eksentrisitas 0,800) dan **120,29 ha** (keliling 12.981,7 m; kekompakan 0,090; eksentrisitas 0,826).
2. **Anomali Panas SWIR (`B11` dan `B12`):** Anomali termal kawah aktif terdeteksi konsisten pada seluruh periode pengamatan. Pada `2026-04-26` tercatat **126 piksel (1,26 ha)** dengan `B12 = 1,5085` dan rasio `B12/B11 = 7,013` di `(684, 901)`. Pada `2026-08-02` tercatat **20 piksel (0,20 ha)** dengan `B12 = 0,7311` (`B12/B11 = 4,327`) di `(683, 911)`. Puncak sinyal termal muncul pada `2026-10-26` seluas **140 piksel (1,40 ha)** dengan `B12 = 1,4597` dan rasio `8,266` di `(726, 905)`, lalu mereda menjadi **67 piksel (0,67 ha)** dengan `B12 = 1,3278` (`B12/B11 = 4,644`) di `(681, 927)` pada `2026-11-25`.
3. **Evaluasi *Baseline* 150 Titik:** Pengujian masker akhir (`2026-11-25` vs `2026-04-26`) terhadap 75 titik kerusakan kuat dan 75 titik vegetasi stabil menghasilkan matriks kebingungan `TP = 57`, `FP = 0`, `TN = 75`, `FN = 18`, dengan **Accuracy 88,00%**, **Precision 100,00%**, **Recall 76,00%**, **F1-Score 86,36%**, dan **IoU 76,00%**. Sebagai pembanding opsional *Machine Learning* (5-Fold Stratified CV pada 12 fitur reflektans pra & pasca-erupsi), **Random Forest** (Breiman, 2001) dan **SVM RBF** (Cortes & Vapnik, 1995) sama-sama mencapai **Accuracy 99,33%**, **Precision 98,68%**, **Recall 100,00%**, dan **F1-Score 99,34%** (`CM = [[74, 1], [0, 75]]`).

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
│   ├── 03_anomali_panas_swir.png                # Zoom kawah 2x2 km & tren anomali B12
│   ├── 04_evaluasi_baseline.png                 # Confusion matrix & sebaran titik acuan
│   ├── baseline_150_titik.csv                   # Koordinat dan nilai spektral 150 titik evaluasi
│   ├── fitur_bercak_kerusakan.csv               # Tabel fitur geometri 313 bercak terdampak
│   └── ringkasan_4_tanggal.csv                  # Ringkasan metrik NDVI, kerusakan, dan SWIR 4 tanggal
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
* **Total Kerusakan Persisten:** `699,16 ha` yang terbagi menjadi `313 bercak` terpisah (setelah operasi morfologi *opening/closing* radius 2 piksel dan penyaringan area `< 0,25 ha`).
* **Dominasi Bercak Utama:** Dua bercak terbesar (sekitar 9 km timur laut dan 3 km timur kawah) menyumbang `317,82 ha` (hampir separuh total kerusakan akhir), yaitu:
  * **Bercak 1:** Luas `197,53 ha` | Keliling `18.880,8 m` | Kekompakan `0,070` | Eksentrisitas `0,800` | Rerata ΔNDVI `0,3883`
  * **Bercak 2:** Luas `120,29 ha` | Keliling `12.981,7 m` | Kekompakan `0,090` | Eksentrisitas `0,826` | Rerata ΔNDVI `0,3720`
* **Interpretasi Bentuk:** Nilai kekompakan yang rendah (`0,070` dan `0,090`) disertai eksentrisitas tinggi (`0,800` dan `0,826`) menunjukkan kedua bercak memanjang dan tidak kompak. Bentuk saja tidak membuktikan penyebabnya.

### 2. Validasi Kuantitatif (Baseline 150 Titik)
Evaluasi masker segmentasi akhir (Otsu `0,2459` + pembersihan morfologi) dilakukan terhadap **150 titik acuan terstratifikasi** yang dilabeli otomatis dengan aturan ambang NDVI pada citra Sentinel-2 L2A (terdiri dari **75 titik kerusakan vegetasi kuat** dan **75 titik vegetasi stabil**). Survei lapangan langsung tidak dilakukan karena area puncak berada di dalam radius kawasan rawan bencana PVMBG.

| Metrik Evaluasi | Segmentasi Otsu + Morfologi | Pembanding ML (Random Forest & SVM RBF) |
| :--- | :---: | :---: |
| **Confusion Matrix** | `TP=57, FP=0, TN=75, FN=18` | `[[74, 1], [0, 75]]` |
| **Accuracy** | `88,00%` | `99,33%` |
| **Precision** | `100,00%` | `98,68%` |
| **Recall** | `76,00%` | `100,00%` |
| **F1-Score** | `86,36%` | `99,34%` |
| **IoU** | `76,00%` | — |

### 3. Analisis Galat & Pembanding Machine Learning
* **Analisis Segmentasi Otsu + Morfologi:** Evaluasi ini bersifat sirkular karena label acuan dibuat dari NDVI yang sama dengan yang dipakai segmentasi, sehingga *Precision* `100,00%` (`FP = 0`) tidak membuktikan efektivitas morfologi maupun ketepatan di lapangan. Sebanyak `18` titik *False Negative* (`FN`) lolos ambang ΔNDVI tetapi hilang pada tahap *opening*, *closing*, dan penyaringan luas minimum.
* **Pembanding Machine Learning (Opsional):** Pengujian menggunakan *5-Fold Stratified Cross-Validation* pada 12 fitur reflektans (kanal `B02–B12` pra dan pasca-erupsi) menunjukkan model **Random Forest** dan **SVM RBF** sama-sama mencapai *Accuracy* `99,33%` dan *F1-Score* `99,34%`.