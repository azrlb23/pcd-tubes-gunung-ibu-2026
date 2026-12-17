"""Bangun PDF pemahaman proyek dari isi di berkas ini, potongan kode notebook, dan gambar di hasil/.

Jalankan:  python3 modul/sumber/pemahaman.py   (butuh macOS: swiftc + WebKit)
"""
import base64, html, json, os, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.dirname(OUT)
esc = html.escape
NAMA = "Panduan-Pemahaman-Tubes-PCD"

KODE = ["".join(c["source"]) for c in json.load(open(os.path.join(ROOT, "Tubes_PCD_Kel11_Erupsi_Gunung_Ibu.ipynb")))["cells"] if c["cell_type"] == "code"]


def potong(awal, maks=30):
    """Ambil blok kode mulai dari baris yang diawali `awal` sampai indentasinya selesai."""
    for i, s in enumerate(KODE, 1):
        L = s.split("\n")
        for a, l in enumerate(L):
            if l.startswith(awal):
                b = a + 1
                while b < len(L) and b - a < maks and (L[b].startswith((" ", "\t")) or (awal.startswith("def") and not L[b])):
                    b += 1
                if not awal.startswith("def"):
                    b = min(len(L), a + maks)
                baris = L[a:b]
                while not baris[-1].strip():
                    baris.pop()
                rows = "".join(f'<tr><td class="n">{a+k+1}</td><td class="c">{esc(x) or "&nbsp;"}</td></tr>' for k, x in enumerate(baris))
                return f'<p>Sel kode ke-{i}:</p><table class="code">{rows}</table>'
    raise SystemExit("kode tidak ditemukan: " + awal)


def gambar(nama, ket):
    data = base64.b64encode(open(os.path.join(ROOT, "hasil", nama), "rb").read()).decode()
    return f'<figure><img src="data:image/png;base64,{data}"><figcaption><b>Cara membaca:</b> {ket}</figcaption></figure>'


def tabel(kepala, baris):
    h = "".join(f"<th>{k}</th>" for k in kepala)
    b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in baris)
    return f'<table class="map"><tr>{h}</tr>{b}</table>'


def materi(judul, konsep, rumus, proyek, kenapa, tanya, jawab, kode=""):
    r = f'<div class="rumus">{rumus}</div>' if rumus else ""
    return (f"<h3>{judul}</h3><p><b>Konsep:</b> {konsep}</p>{r}<p><b>Di proyek kita:</b> {proyek}</p>"
            f"<p><b>Kenapa dipakai:</b> {kenapa}</p>{kode}"
            f'<div class="meta"><p><b>Kalau ditanya:</b> {tanya}</p><p><b>Jawab:</b> {jawab}</p></div>')


B = []
w = B.append

w("""<h1>Panduan Pemahaman Tugas Besar PCD: Erupsi Gunung Ibu</h1>
<div class="lead"><p>Kelompok 11: Mochammad Azriel Albian Putra (11241045), Nabilah Al Fadiyah (11241067), Juan Resq Sukardi (11231033).</p>
<p>Isinya: apa yang ditanyakan, apa yang dikerjakan, apa kata brief, materi yang harus dipahami, kenapa ada yang berbeda dari proposal, cara menjawab soal titik acuan, tanya jawab, dan daftar rujukan. Ini bahan belajar, bukan laporan yang dikumpulkan.</p></div>""")

# 1
w("<h2>1. Konsep Utama dalam Satu Halaman</h2>")
w("<p><b>Pertanyaan:</b> seberapa luas vegetasi terdampak di sekitar kawah Gunung Ibu pada 2026, dan apakah panas kawah terdeteksi?</p>")
w("<p><b>Ide dasarnya:</b> tumbuhan sehat memantulkan banyak inframerah dekat dan sedikit cahaya merah. Kalau tertutup abu atau rusak, perbedaan itu mengecil. Material yang sangat panas terlihat di kanal inframerah gelombang pendek (SWIR). Jadi kita membandingkan citra sebelum (26 April) dengan tiga tanggal sesudahnya.</p>")
w(tabel(["Tahap brief", "Yang kami lakukan", "Hasil"], [
    ["1 Akuisisi", "4 tanggal Sentinel-2 L2A, kanal B02, B03, B04, B08, B11, B12, SCL", "Tabel scene, AOI GeoJSON"],
    ["2 Eksplorasi", "Statistik tiap kanal, histogram, grafik awan, komposit RGB dan SWIR", "statistik_kanal.csv, Gambar 05–07"],
    ["3 Prapemrosesan", "Grid seragam 10 m, masker awan SCL diperlebar 100 m, peregangan kontras untuk tampilan", "Gambar 08"],
    ["4 Segmentasi", "ΔNDVI, Otsu dan region growing, morfologi, pelabelan", "Gambar 09, uji sensitivitas"],
    ["5 Fitur", "Luas, keliling, bentuk, rerata ΔNDVI, tekstur GLCM", "Dua CSV fitur"],
    ["6 Representasi", "Kontur kode rantai, peta berlegenda dan berskala", "Gambar 10"],
    ["7 Analisis", "Metrik pada 150 titik, telusur galat, 3 klaim–bukti–batasan", "Gambar 04, notebook Bagian 7"],
    ["Tambahan", "Random Forest dan SVM, dibagi per blok 2 km", "Akurasi 100% dan 99,33%"]]))
w("<h3>Angka yang wajib hafal</h3>")
w(tabel(["Tanggal", "Rerata NDVI", "Luas terdampak (ha)", "Bercak", "Piksel panas"], [
    ["26 April (acuan)", "0,8003", "0", "0", "126"], ["2 Agustus", "0,7380", "3.944,37", "142", "20"],
    ["26 Oktober", "0,5785", "5.003,94", "444", "116"], ["25 November", "0,7537", "405,39", "197", "60"]]))
w("<p>Ambang Otsu 0,2397 • 25 November dengan region growing: 1.052,38 ha • Akurasi 150 titik: 91,33% (TP 62, FP 0, TN 75, FN 13).</p>")
w("""<h3>Jadi yang paling puncak di mana?</h3>
<p><b>Di antara empat citra kita, 26 Oktober</b>: 5.003,94 ha, atau 38,15% dari vegetasi yang teramati hari itu (2 Agustus 19,84%; 25 November 3,29%). Di area yang bebas awan pada keempat tanggal pun tetap Oktober (2.996,46 ha; 1.369,11; 106,57).</p>
<p><b>Tetapi itu bukan bukti puncak erupsi.</b> Kita hanya melihat empat hari, citra 26 Oktober berkabut, dan pada lebar masker 200 m selisih Oktober dan Agustus tipis (3.776,8 vs 3.653,1 ha). Ucapkan: "paling luas teramati pada 26 Oktober".</p>""")

# 2
w('<h2 class="baru">2. Fokus Brief Tugas Besar</h2>')
w("<p>Brief meminta satu pipeline, satu pertanyaan terukur, dan satu isu nyata. Nilai utama datang dari tujuh tahap, masing-masing dengan alasan dan bukti visual. Model ML hanya poin tambahan.</p>")
w(tabel(["Aspek rubrik", "Bobot", "Yang dicari dosen"], [
    ["Masalah dan relevansi isu", "10%", "Pertanyaan terukur, kejadian bersumber"],
    ["Akuisisi dan dokumentasi data", "10%", "Tabel scene, alasan tanggal dan kanal, atribusi"],
    ["Eksplorasi dataset", "10%", "Statistik dan grafik yang dipakai untuk memutuskan"],
    ["Prapemrosesan", "15%", "Bukti sebelum dan sesudah, alasan tiap langkah"],
    ["Pemrosesan dan segmentasi", "15%", "Dua metode dibandingkan angka, parameter diuji"],
    ["Fitur dan representasi", "15%", "Fitur relevan bersatuan fisik, kontur dan peta benar"],
    ["Analisis dan evaluasi", "15%", "Metrik terhadap acuan, galat ditelusuri, keterbatasan"],
    ["Komunikasi dan reprodusibilitas", "10%", "Repo berjalan ulang, gambar jelas, presentasi runtut"]]))
w("<p><b>Bobot komponen:</b> proposal 5%, progres 10%, laporan dan repositori 20%, presentasi akhir 15%, kontribusi 5%.</p>")
w("<h3>Aturan teknis dan status kita</h3>")
w(tabel(["Syarat brief", "Status"], [
    ["AOI maksimal sekitar 20 × 20 km, disimpan GeoJSON", "Terpenuhi (17,5 × 15,2 km, berkas sudah diperbaiki)"],
    ["Minimal dua waktu akuisisi, data kanal asli", "Terpenuhi (4 tanggal, float32)"],
    ["Minimal 2 algoritma inti ditulis sendiri", "Terpenuhi (Otsu, GLCM, kode rantai)"],
    ["Alasan atau uji sensitivitas tiap parameter", "Terpenuhi di notebook"],
    ["Kebenaran dasar 100–200 titik visual atau digitasi", "<b>Tidak dipenuhi</b>: kelompok memakai titik otomatis, ditulis sebagai keterbatasan (bagian 5)"],
    ["Peta AOI dan alasan pemilihan tanggal (tahap 1)", "<b>Belum</b>"],
    ["Landsat 8/9 sebagai pembanding (tema 4)", "<b>Belum</b>"],
    ["Bagian kaitan hasil dengan isu (tahap 7)", "<b>Belum ada bagian khusus</b>"],
    ["Data latih dan uji dibagi per blok wilayah (bonus)", "Terpenuhi, tetapi label masih otomatis"],
    ["Laporan maksimal 15 halaman memuat tujuh tahap", "<b>Belum diperbarui</b>"],
    ["Lampiran pengungkapan alat bantu AI", "<b>Belum</b>, isi sesuai pemakaian sebenarnya"],
    ["README: cara jalan, versi, benih acak, tautan data", "Ada, perlu dirapikan"],
    ["Repositori terbaru", "<b>Belum di-push</b>"],
    ["Log kontribusi mingguan dan penilaian sejawat", "Belum diperiksa"]]))
w("<p><b>Format presentasi:</b> 15 menit presentasi dan 10 menit tanya jawab. Setiap anggota menjawab minimal satu pertanyaan dan harus mampu menjelaskan kodenya.</p>")

# 3 materi
w('<h2 class="baru">3. Materi yang Harus Dipahami</h2>')
w(materi("3.1 Reflektans, kanal, dan luas piksel", "Citra satelit adalah matriks angka per kanal. Level-2A berisi reflektans permukaan, yaitu pecahan cahaya yang dipantulkan.", "luas (ha) = jumlah piksel × 10 m × 10 m / 10.000",
    "Ukuran 1517 × 1750 piksel. B11, B12, dan SCL aslinya 20 m lalu disamakan ke 10 m.", "Perhitungan harus dari nilai asli, bukan dari gambar PNG.", "Satu piksel berapa hektare?", "Sekitar 0,01 ha. Jadi 25 piksel sama dengan 0,25 ha."))
w(materi("3.2 Masker awan SCL", "SCL adalah peta kelas tiap piksel buatan prosesor Sen2Cor (Main-Knorn dkk., 2017).", "buang kelas 0, 3, 8, 9, 10, lalu lebarkan 10 piksel (100 m)",
    "Kelas kosong, bayangan awan, awan sedang, awan tebal, dan sirus dibuang. Awan di AOI 6,80% sampai 33,37%, menjadi 12,47% sampai 45,91% setelah dilebarkan.", "Awan dan bayangan akan terbaca sebagai vegetasi hilang.", "Apakah masker awannya sempurna?", "Tidak. Kabut tipis tetap lolos. Bercak terbesar 127,52 ha tertutup kabut, jadi kemungkinan bukan kerusakan."))
w(materi("3.3 Peregangan kontras 2–98%", "Nilai di bawah persentil 2 dibuat hitam, di atas persentil 98 dibuat putih, sisanya diskalakan.", "keluaran = (nilai − p2) / (p98 − p2), dipotong ke 0–1",
    "Hanya untuk gambar RGB dan SWIR (Gonzalez dan Woods, 2018).", "Citra asli tampak gelap.", "Apakah ini mengubah hasil luas?", "Tidak. Semua perhitungan memakai reflektans asli."))
w(materi("3.4 NDVI dan ΔNDVI", "NDVI mengukur kehijauan (Rouse dkk., 1974; Tucker, 1979). Selisih antar tanggal disebut image differencing (Singh, 1989).", "NDVI = (B08 − B04) / (B08 + B04)<br>ΔNDVI = NDVI 26 April − NDVI tanggal uji",
    "Hanya piksel bebas awan di kedua tanggal dan NDVI awal &gt; 0,35.", "Penurunan vegetasi muncul sebagai ΔNDVI positif.", "Apakah NDVI turun pasti karena abu?", "Belum tentu. Kabut, awan tipis, dan pembukaan lahan juga menurunkan NDVI."))
w(materi("3.5 Ambang Otsu (ditulis sendiri)", "Mencari ambang yang memisahkan histogram menjadi dua kelompok sejauh mungkin (Otsu, 1979).", "varians antar kelas = w0 × w1 × (m0 − m1)²<br>w = proporsi piksel tiap kelompok, m = reratanya",
    "Dihitung pada ΔNDVI &gt; 0,05 pasangan April–November, hasil 0,239675, sama dengan scikit-image. Dipakai untuk semua tanggal.", "Ambang tidak dipilih dengan perasaan.", "Kenapa satu ambang untuk semua tanggal?", "Supaya perubahan luas berasal dari citranya, bukan dari ambang yang berubah-ubah.", potong("def otsu_sendiri")))
w(materi("3.6 Morfologi dan pelabelan komponen", "Opening menghapus bintik kecil; closing menutup lubang kecil (Serra, 1982). Pelabelan memberi nomor pada tiap gumpalan piksel yang tersambung (Haralick dan Shapiro, 1992).", "opening = erosi lalu dilasi • closing = dilasi lalu erosi",
    "Cakram radius 2, ketetanggaan 8, bercak &lt; 25 piksel dibuang.", "Piksel tunggal biasanya derau.", "Apa efek sampingnya?", "Kerusakan tipis ikut hilang: 12 dari 13 titik terlewat hilang di tahap ini.", potong("def bersihkan")))
w(materi("3.7 Region growing lewat ambang hysteresis", "Ambil semua piksel di atas batas rendah, lalu simpan hanya kelompok yang menyentuh piksel di atas batas tinggi (benih). Teknik dua ambang ini diperkenalkan pada detektor tepi Canny (1986).", "benih: ΔNDVI &gt; 0,40 • tumbuh: ΔNDVI &gt; 0,15",
    "25 November: 1.052,38 ha, 303 bercak, IoU dengan Otsu 38,04%.", "Brief minta dua metode. Metode ini melihat ketersambungan, bukan hanya nilai tiap piksel.", "Ini region growing atau hysteresis?", "Hysteresis, yaitu bentuk region growing dengan batas tetap. Bukan algoritma Adams dan Bischof (1994).", potong("HYS_RENDAH", 3)))
w(gambar("09_perbandingan_segmentasi.png", "kiri Otsu, tengah region growing, kanan perbandingan. Biru hanya ditemukan region growing."))
w("<h3>3.8 Uji sensitivitas</h3>")
w(tabel(["Parameter", "Nilai dan hasil 25 November"], [
    ["Lebar masker awan", "0 m → 731,80 • 50 m → 509,97 • 100 m → 405,39 • 200 m → 294,18 ha"],
    ["Ambang ΔNDVI", "0,15 → 1.128,29 • 0,20 → 576,11 • 0,2397 → 405,39 • 0,30 → 242,00 • 0,35 → 159,14 ha"],
    ["Radius morfologi", "1 → 485,40 • 2 → 405,39 • 3 → 321,88 ha"],
    ["Luas minimum", "10 px → 423,55 • 25 px → 405,39 • 50 px → 372,40 ha"],
    ["Batas tumbuh", "0,10 → 2.475,56 • 0,15 → 1.052,38 • 0,20 → 550,78 ha"],
    ["Ambang SWIR", "×0,9 → 75 • ×1,0 → 60 • ×1,1 → 48 piksel"]]))
w("<p><b>Intinya:</b> ambang dan masker awan sangat menentukan; luas minimum pengaruhnya kecil. Sebut angka luas selalu bersama metodenya.</p>")
w(materi("3.9 Fitur bentuk", "Angka yang menggambarkan ukuran dan bentuk tiap bercak (Gonzalez dan Woods, 2018; Polsby dan Popper, 1991 untuk kekompakan).", "kekompakan = 4πA / P² (lingkaran = 1)<br>eksentrisitas: 0 bulat, mendekati 1 memanjang",
    "Bercak terbesar 127,52 ha (kekompakan 0,126; eksentrisitas 0,911; berkabut) dan 64,99 ha (0,351; 0,902).", "Menjawab apakah bercak memanjang dan bercabang.", "Apakah bentuk membuktikan penyebab?", "Tidak. Bentuk hanya deskripsi."))
w(materi("3.10 Tekstur GLCM (ditulis sendiri)", "Matriks yang menghitung seberapa sering dua tingkat keabuan bertetangga (Haralick dkk., 1973).", "kontras = Σ(i−j)² P • homogenitas = Σ P/(1+(i−j)²) • energi = √ΣP²",
    "B08 dijadikan 32 tingkat, jarak 1 piksel, rata-rata 4 arah. Cocok dengan scikit-image pada 197 dari 197 bercak. Bercak 1 | 2: kontras 1,619 | 2,456; homogenitas 0,608 | 0,542.", "Menggambarkan seragam tidaknya permukaan.", "Apa arti angka bercak 2 lebih kontras?", "Permukaannya lebih tidak seragam daripada bercak 1.", potong("def glcm_sendiri") + potong("def fitur_glcm")))
w(materi("3.11 Kode rantai Freeman (ditulis sendiri)", "Batas objek ditulis sebagai urutan arah 0–7 (Freeman, 1961).", "panjang = jumlah langkah lurus + √2 × jumlah langkah diagonal",
    "Panjang kontur cocok dengan OpenCV pada 197 dari 197 bercak. Bercak 1: 9.867 m.", "Brief minta representasi kontur.", "Kenapa beda dengan keliling 11.261,2 m?", "Cara mengukurnya beda: tabel geometri memakai perkiraan keliling scikit-image, kode rantai menjumlahkan langkah batas luar.", potong("def kode_rantai")))
w(gambar("10_peta_hasil.png", "merah area terdampak, kuning kontur, abu-abu tidak teramati, segitiga posisi kawah."))
w(materi("3.12 Anomali panas SWIR", "Benda sangat panas memancarkan energi di sekitar 2,2 µm (B12) lebih kuat daripada di 1,6 µm (B11). Sentinel-2 dipakai untuk ini oleh Marchese dkk. (2019) dan Massimetti dkk. (2020) dengan rumus yang berbeda dari kita.", "B12 &gt; 0,45 dan B12/B11 &gt; 1,15 dan B04 &lt; 0,35, dalam 1 km dari kawah",
    "Ambang ditentukan sendiri. B04 rendah mencegah awan terang ikut terhitung.", "Menjawab pertanyaan kedua.", "Berapa suhunya?", "Tidak bisa disebut. Kita mendeteksi anomali, bukan mengukur suhu."))
w(tabel(["Tanggal", "Piksel panas", "Maks B11", "Maks B12", "Rasio maks"], [
    ["26 April", "126", "0,5262", "1,5085", "7,013"], ["2 Agustus", "20", "0,1853", "0,7311", "4,327"],
    ["26 Oktober", "116", "0,2397", "1,4597", "8,266"], ["25 November", "60", "0,3162", "1,3278", "4,644"]]))
w("<p>Maks B11 dan B12 dihitung pada piksel yang lolos ambang panas. Piksel terbanyak dan B12 tertinggi ada di April; rasio tertinggi di Oktober.</p>")
w(materi("3.13 Metrik evaluasi", "Confusion matrix membandingkan acuan dengan prediksi (Congalton, 1991). IoU berasal dari indeks Jaccard (1912).", "precision = TP/(TP+FP) • recall = TP/(TP+FN)<br>F1 = 2PR/(P+R) • IoU = TP/(TP+FP+FN)",
    "TP 62, FP 0, TN 75, FN 13: akurasi 91,33%, precision 100%, recall 82,67%, F1 90,51%, IoU 82,67%.", "Brief meminta metrik terhadap acuan.", "Precision 100% berarti sempurna?", "Tidak. Acuannya dibuat dari NDVI yang sama."))
w(materi("3.14 Random Forest, SVM, dan validasi per blok", "Random Forest (Breiman, 2001) menggabungkan banyak pohon keputusan. SVM (Cortes dan Vapnik, 1995) mencari batas pemisah dengan jarak terlebar. Validasi per blok menjaga titik yang berdekatan tidak masuk data latih dan uji sekaligus (Roberts dkk., 2017).", "",
    "12 fitur reflektans, 5 lipatan, 52 blok 2 × 2 km. Random Forest 100%, SVM 99,33%.", "Poin tambahan, pembanding cara berbasis ambang.", "Kenapa bisa 99%?", "Label dibuat dari NDVI dan fiturnya memuat B04 dan B08, jadi model menebak aturan yang membuat label."))

# 4 beda proposal
w('<h2 class="baru">4. Beda dengan Proposal dan Argumennya</h2>')
w("<p>Proposal adalah rencana. Perubahan boleh saja asalkan <b>ditulis terbuka</b> di laporan. Jangan menyebut sesuatu sudah dilakukan kalau belum.</p>")
w("<h3>4.1 Titik acuan</h3><p><b>Proposal:</b> 150 titik hasil interpretasi visual, dilabeli Nabilah. <b>Kenyataan:</b> titik dan labelnya dibuat otomatis oleh kode. <b>Argumen:</b> kelompok memutuskan memakai titik otomatis dan menuliskannya sebagai keterbatasan, sehingga metrik kami hanya menunjukkan konsistensi terhadap aturan NDVI. Ini kekurangan, bukan pilihan metode.</p>")
w("<h3>4.2 Cara menghitung luas</h3><p><b>Proposal:</b> hanya area bebas awan di keempat tanggal (27,35% AOI setelah masker dilebarkan). <b>Kenyataan:</b> tiap tanggal dibandingkan dengan 26 April pada piksel yang bebas awan di kedua tanggal itu (46,85–76,01% AOI).</p>")
w(tabel(["Tanggal", "Per pasangan (dipakai)", "Area bersama (rencana proposal)"], [
    ["2 Agustus", "3.944,37 ha, 142 bercak", "1.369,11 ha, 59 bercak"], ["26 Oktober", "5.003,94 ha, 444 bercak", "2.996,46 ha, 305 bercak"],
    ["25 November", "405,39 ha, 197 bercak", "106,57 ha, 109 bercak"], ["Recall / akurasi 150 titik", "82,67% / 91,33%", "33,33% / 66,67%"]]))
w("""<p><b>Argumen:</b> per pasangan memakai lebih banyak piksel yang benar-benar teramati, sehingga kerusakan di area yang tertutup awan pada tanggal lain tidak ikut terbuang. Harganya: luas antar tanggal tidak dihitung pada wilayah yang persis sama.</p>
<p><b>Penguat:</b> urutannya sama pada kedua cara, yaitu Oktober paling luas, lalu Agustus, lalu November. <b>Jangan</b> beralasan memilih per pasangan karena akurasinya lebih tinggi; titik ujinya berbeda dan sama-sama otomatis. Sebaiknya kedua hasil ditampilkan.</p>""")
w("<h3>4.3 Sumber ambang SWIR</h3><p><b>Proposal:</b> menulis (Marchese dkk., 2019) di belakang angka ambang. <b>Kenyataan:</b> makalah itu memakai indeks lain dan tidak memuat angka kita. <b>Argumen:</b> ambang ditentukan sendiri, makalah hanya mendukung bahwa SWIR Sentinel-2 bisa mendeteksi panas vulkanik. Ketahanannya diuji: ×0,9 → 75, ×1,1 → 48 piksel pada 25 November. Perhitungan juga dibatasi 1 km dari kawah.</p>")
w("<h3>4.4 Sumber galat</h3><p><b>Proposal:</b> memperkirakan titik terlewat akibat filter luas. <b>Kenyataan:</b> 12 hilang di opening/closing, 1 di filter luas. <b>Argumen:</b> ini temuan dari penelusuran tahap demi tahap.</p>")
w("<h3>4.5 Yang sekarang terpenuhi dan yang ditambahkan</h3>")
w(tabel(["Hal", "Alasan"], [
    ["Statistik kanal (dijanjikan proposal)", "Sekarang ada di notebook"],
    ["Maks B11 (dijanjikan proposal)", "Sudah ada di notebook dan README"],
    ["Region growing", "Brief minta minimal dua metode"],
    ["GLCM dan kode rantai", "Brief minta tekstur, kontur, dan algoritma sendiri"],
    ["Peta berlegenda dan berskala", "Brief minta peta hasil"],
    ["Uji sensitivitas, validasi per blok", "Brief minta alasan parameter dan pembagian per blok"]]))
w("<div class='meta'><p><b>Kalimat siap ucap:</b> \"Ada beberapa perbedaan dari proposal. Luas kami hitung per pasangan tanggal agar data teramati lebih banyak, dan urutan hasilnya sama dengan cara area bersama. Ambang SWIR kami tentukan sendiri. Titik acuan kami buat otomatis, bukan visual, jadi angka akurasi kami baca sebagai konsistensi internal, bukan akurasi lapangan.\"</p></div>")

# 5 titik
w('<h2>5. Soal Titik Manual, Dijelaskan Pelan-pelan</h2>')
w("""<p><b>Apa maksudnya?</b> Bayangkan kunci jawaban ujian. Program menebak piksel mana yang rusak. Untuk tahu tebakannya benar, perlu kunci jawaban yang dibuat <b>tanpa melihat tebakan atau rumus program</b>. Kunci itu dibuat manusia: melihat citra, lalu menandai "rusak" atau "aman".</p>
<p><b>Contoh satu titik.</b> Misalnya program memberi satu titik di peta. Kamu buka potongan foto kecil di sekitar titik itu pada April, lalu pada November. April hijau lebat, November abu-abu atau cokelat: tulis <b>terdampak</b>. Sama-sama hijau: tulis <b>aman</b>. Tertutup awan atau tidak yakin: tulis <b>ragu</b>. Ulangi 150 kali, baru bandingkan dengan jawaban program. Itulah "titik acuan visual": label dari mata kalian, bukan dari rumus.</p><p><b>Apa yang terjadi di proyek kita?</b> Kunci jawabannya dibuat oleh program memakai NDVI, angka yang sama dengan yang dipakai untuk menebak. Seperti murid menilai ujiannya dengan kunci buatannya sendiri. Nilainya tinggi, tetapi tidak membuktikan banyak. Ini yang disebut <b>sirkular</b>.</p>""")
w(tabel(["Label", "Aturan otomatis (75 titik dipilih acak, benih 2026)"], [
    ["Terdampak", "NDVI awal &gt; 0,35 dan ΔNDVI &gt; 0,25 dan NDVI akhir &lt; 0,35"],
    ["Aman", "NDVI awal &gt; 0,35 dan |ΔNDVI| &lt; 0,10"]]))
w(potong("ref_pos_mask =", 2))
w("""<p>Karena titik aman selalu jauh di bawah ambang 0,2397, FP = 0 hampir pasti terjadi. Titik rusak selalu di atas ambang, jadi yang terlewat hanya akibat pembersihan.</p>
<div class="meta"><p><b>Kalau dosen bertanya:</b> "Titik acuannya dilabeli manual?"</p><p><b>Jawab jujur:</b> "Tidak. Titiknya dibuat otomatis dari aturan NDVI, jadi angka 91% hanya menunjukkan konsistensi metode, bukan akurasi lapangan. Itu keterbatasan kami."</p><p><b>Jangan</b> mengatakan sudah dilabeli manual.</p></div>
<h3>Kalimat keterbatasan untuk laporan</h3>
<p>"150 titik acuan (75 terdampak, 75 aman) diambil secara acak dan dilabeli otomatis dengan aturan ambang NDVI, bukan dengan interpretasi visual, digitasi manual, atau survei lapangan. Karena aturan label memakai NDVI yang sama dengan metode yang diuji, evaluasinya sirkular. Akurasi 91,33%, presisi 100%, recall 82,67%, F1 90,51%, dan IoU 82,67% karena itu hanya menunjukkan konsistensi internal, bukan ketepatan di lapangan."</p>""")

# 6 QA
w('<h2 class="baru">6. Tanya Jawab Latihan</h2>')
QA = [
    ("Apa alur singkatnya?", "Empat citra, buang awan, NDVI, selisih terhadap April, Otsu, bersihkan, ukur bercak dan petakan, deteksi panas, lalu evaluasi."),
    ("Kenapa Sentinel-2?", "Gratis, 10 m, punya kanal merah, NIR, SWIR, dan lapisan SCL."),
    ("Kenapa 26 April jadi acuan?", "Tanggal paling awal dalam rangkaian kami dengan awan AOI rendah (10,02%). Gunung sudah aktif saat itu, jadi bukan kondisi tanpa erupsi sama sekali."),
    ("Dari mana 0,2397?", "Otsu pada ΔNDVI > 0,05 pasangan April–November."),
    ("Kenapa opening dulu?", "Bintik dibuang dulu supaya tidak disatukan oleh closing."),
    ("Kenapa region growing jauh lebih luas?", "Ia mengambil penurunan lemah yang tersambung ke inti kuat."),
    ("Mana yang benar, 405 atau 1.052 ha?", "Belum bisa diputuskan tanpa acuan independen. Kami memakai Otsu sebagai hasil utama."),
    ("Kenapa luas November turun jauh?", "Diduga sebagian karena abu tersapu hujan dan vegetasi pulih, tetapi tidak diuji; cakupan bebas awan juga berbeda."),
    ("Kenapa Oktober paling luas?", "Diduga terkait abu setelah erupsi Oktober. Kabut atau asap bisa membuat angkanya terlalu besar."),
    ("Kawah panas terus?", "Terdeteksi pada keempat tanggal. Dalam 1 km, piksel terbanyak 26 April (126), lalu 26 Oktober (116)."),
    ("Apa kasus gagal?", "13 titik terlewat: 12 di opening/closing, 1 di filter luas. Contoh lain: bercak berkabut 127,52 ha yang ikut terdeteksi."),
    ("Apa keterbatasan utama?", "Awan, kanal SWIR asli 20 m, tidak ada survei lapangan, ambang SWIR manual, dan acuan otomatis."),
    ("Mana kode buatan sendiri?", "Otsu, GLCM, dan kode rantai, masing-masing dicocokkan dengan pustaka."),
]
for i, (q, a) in enumerate(QA, 1):
    w(f'<div class="meta"><p><b>{i}. {q}</b></p><p>{a}</p></div>')

# 7
w("<h2>7. Pembagian Presentasi dan Bahan Belajar</h2>")
w(tabel(["Pembicara", "Slide", "Isi", "Pelajari"], [
    ["Azriel", "1–6", "Kasus, data, eksplorasi, metode, komposit", "Bagian 1, 3.1–3.5"],
    ["Juan", "7–12", "Prapemrosesan, hasil vegetasi, segmentasi, fitur", "Bagian 3.3, 3.6–3.11"],
    ["Nabilah", "13–18", "Peta, panas SWIR, evaluasi, klaim, penutup", "Bagian 3.12–3.14, 4, 5"]]))
w("<p>Semua anggota tetap harus paham bagian 1, 4, dan 5 karena pertanyaan bisa ke siapa saja. Waktunya sekitar 50 detik per slide.</p>")
w("<h3>Yang masih harus dikerjakan</h3><ol><li>Perbarui laporan: angka, klaim, hasil baru, rujukan, lampiran.</li><li>Push versi terbaru ke GitHub dan rapikan README.</li><li>Lengkapi log kontribusi dan penilaian sejawat.</li><li>Tambahkan peta AOI, alasan pemilihan tanggal, pembahasan kaitan dengan isu, dan putuskan soal pembanding Landsat.</li></ol><p>Penjelasan per baris kode ada di <i>Panduan PCD Line-by-Line</i>, dan istilahnya di <i>Konsep PCD</i> (folder yang sama).</p>")

# 8 rujukan
w('<h2 class="baru">8. Daftar Rujukan (gaya Harvard)</h2>')
w("<p>Tanda † = belum ada di notebook atau laporan; perlu ditambahkan bila dipakai di laporan. Keberadaan artikel ber-DOI sudah dicocokkan lewat Crossref. Itu bukan pemeriksaan isi: baca dulu sebelum mengutip untuk klaim tertentu.</p>")


def doi(d):
    return f"doi: {d}."


R = [
    ("Adams, R. dan Bischof, L. (1994) 'Seeded region growing', <i>IEEE TPAMI</i>, 16(6), hlm. 641–647, " + doi("10.1109/34.295913"), "Teori region growing", True),
    ("Breiman, L. (2001) 'Random forests', <i>Machine Learning</i>, 45(1), hlm. 5–32, " + doi("10.1023/A:1010933404324"), "Random Forest", False),
    ("Canny, J. (1986) 'A computational approach to edge detection', <i>IEEE TPAMI</i>, 8(6), hlm. 679–698, " + doi("10.1109/TPAMI.1986.4767851"), "Ambang hysteresis", True),
    ("Congalton, R.G. (1991) 'A review of assessing the accuracy of classifications of remotely sensed data', <i>Remote Sensing of Environment</i>, 37(1), hlm. 35–46, " + doi("10.1016/0034-4257(91)90048-B"), "Confusion matrix", False),
    ("Cortes, C. dan Vapnik, V. (1995) 'Support-vector networks', <i>Machine Learning</i>, 20(3), hlm. 273–297, " + doi("10.1007/BF00994018"), "SVM", False),
    ("Drusch, M. dkk. (2012) 'Sentinel-2: ESA's optical high-resolution mission for GMES operational services', <i>Remote Sensing of Environment</i>, 120, hlm. 25–36, " + doi("10.1016/j.rse.2011.11.026"), "Sensor", False),
    ("European Space Agency (2026) <i>Copernicus Sentinel-2 L2A data</i>. https://browser.dataspace.copernicus.eu/. Contains modified Copernicus Sentinel data 2026.", "Data citra", False),
    ("Fadhlurrahman, I. (2026) 'Waspada! Malam ini Gunung Ibu kembali erupsi (Kamis, 22 Oktober 2026)', <i>Databoks</i>, 22 Oktober. https://databoks.katadata.co.id/lingkungan/statistik/001b3fc09cbc377/waspada-malam-ini-gunung-ibu-kembali-erupsi-kamis-22-oktober-2026.", "34 erupsi sepekan", True),
    ("Freeman, H. (1961) 'On the encoding of arbitrary geometric configurations', <i>IRE Transactions on Electronic Computers</i>, EC-10(2), hlm. 260–268, " + doi("10.1109/TEC.1961.5219197"), "Kode rantai", True),
    ("Gonzalez, R.C. dan Woods, R.E. (2018) <i>Digital image processing</i>. Edisi ke-4. New York: Pearson.", "Kontras, morfologi, fitur", False),
    ("Haralick, R.M., Shanmugam, K. dan Dinstein, I. (1973) 'Textural features for image classification', <i>IEEE Transactions on Systems, Man, and Cybernetics</i>, SMC-3(6), hlm. 610–621, " + doi("10.1109/TSMC.1973.4309314"), "GLCM", True),
    ("Haralick, R.M. dan Shapiro, L.G. (1992) <i>Computer and robot vision</i>. Vol. 1. Reading: Addison-Wesley.", "Komponen terhubung", False),
    ("Harris, C.R. dkk. (2020) 'Array programming with NumPy', <i>Nature</i>, 585, hlm. 357–362, " + doi("10.1038/s41586-020-2649-2"), "NumPy", True),
    ("Hunter, J.D. (2007) 'Matplotlib: a 2D graphics environment', <i>Computing in Science &amp; Engineering</i>, 9(3), hlm. 90–95, " + doi("10.1109/MCSE.2007.55"), "Grafik", True),
    ("Jaccard, P. (1912) 'The distribution of the flora in the alpine zone', <i>New Phytologist</i>, 11(2), hlm. 37–50, " + doi("10.1111/j.1469-8137.1912.tb05611.x"), "IoU", False),
    ("Katadata (2026) <i>Gunung Ibu erupsi pada Kamis dini hari, statusnya Waspada</i>. Databoks. https://databoks.katadata.co.id/demografi/statistik/d71ef638fc184f6/gunung-ibu-erupsi-pada-kamis-dini-hari-statusnya-waspada.", "Status Waspada", True),
    ("Kohavi, R. (1995) 'A study of cross-validation and bootstrap for accuracy estimation and model selection', <i>Proceedings of IJCAI-95</i>, hlm. 1137–1143.", "Cross-validation", False),
    ("Lillesand, T.M., Kiefer, R.W. dan Chipman, J.W. (2015) <i>Remote sensing and image interpretation</i>. Edisi ke-7. Hoboken: Wiley.", "Komposit warna", False),
    ("Main-Knorn, M. dkk. (2017) 'Sen2Cor for Sentinel-2', <i>Proceedings of SPIE</i>, 10427, " + doi("10.1117/12.2278218"), "SCL", False),
    ("Marchese, F. dkk. (2019) 'A multi-channel algorithm for mapping volcanic thermal anomalies by means of Sentinel-2 MSI and Landsat-8 OLI data', <i>Remote Sensing</i>, 11(23), 2876, " + doi("10.3390/rs11232876"), "Panas vulkanik", False),
    ("Massimetti, F. dkk. (2020) 'Volcanic hot-spot detection using Sentinel-2: a comparison with MODIS–MIROVA thermal data series', <i>Remote Sensing</i>, 12(5), 820, " + doi("10.3390/rs12050820"), "Rasio SWIR", False),
    ("Olofsson, P. dkk. (2014) 'Good practices for estimating area and assessing accuracy of land change', <i>Remote Sensing of Environment</i>, 148, hlm. 42–57, " + doi("10.1016/j.rse.2014.02.015"), "Praktik penilaian akurasi", False),
    ("Otsu, N. (1979) 'A threshold selection method from gray-level histograms', <i>IEEE Transactions on Systems, Man, and Cybernetics</i>, 9(1), hlm. 62–66, " + doi("10.1109/TSMC.1979.4310076"), "Ambang otomatis", False),
    ("Pedregosa, F. dkk. (2011) 'Scikit-learn: machine learning in Python', <i>Journal of Machine Learning Research</i>, 12, hlm. 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html.", "scikit-learn", True),
    ("Polsby, D.D. dan Popper, R.D. (1991) 'The third criterion: compactness as a procedural safeguard against partisan gerrymandering', <i>Yale Law &amp; Policy Review</i>, 9(2), hlm. 301–353.", "Kekompakan", False),
    ("Powers, D.M.W. (2011) 'Evaluation: from precision, recall and F-measure to ROC, informedness, markedness and correlation', <i>Journal of Machine Learning Technologies</i>, 2(1), hlm. 37–63. https://arxiv.org/abs/2010.16061.", "Precision, recall, F1", False),
    ("PVMBG (2026) <i>Informasi aktivitas Gunung Ibu</i>. MAGMA Indonesia. https://magma.esdm.go.id/ (lengkapi tanggal akses).", "Status resmi", False),
    ("Roberts, D.R. dkk. (2017) 'Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure', <i>Ecography</i>, 40(8), hlm. 913–929, " + doi("10.1111/ecog.02881"), "Validasi per blok", True),
    ("Rouse, J.W. dkk. (1974) 'Monitoring vegetation systems in the Great Plains with ERTS', <i>NASA SP-351</i>. https://ntrs.nasa.gov/citations/19740022614.", "NDVI", False),
    ("Serra, J. (1982) <i>Image analysis and mathematical morphology</i>. London: Academic Press.", "Morfologi", False),
    ("Singh, A. (1989) 'Digital change detection techniques using remotely-sensed data', <i>International Journal of Remote Sensing</i>, 10(6), hlm. 989–1003, " + doi("10.1080/01431168908903939"), "Selisih citra", False),
    ("Tucker, C.J. (1979) 'Red and photographic infrared linear combinations for monitoring vegetation', <i>Remote Sensing of Environment</i>, 8(2), hlm. 127–150, " + doi("10.1016/0034-4257(79)90013-0"), "NDVI", False),
    ("van der Walt, S. dkk. (2014) 'scikit-image: image processing in Python', <i>PeerJ</i>, 2, e453, " + doi("10.7717/peerj.453"), "scikit-image", True),
]
for ref, untuk, baru in R:
    w(f'<div class="blk">{"<b>†</b> " if baru else ""}{ref} <span class="pill">{untuk}</span></div>')
w("<div class='meta'><p><b>Sumber angka 34 erupsi:</b> artikel Fadhlurrahman (22 Oktober 2026) di daftar di atas, yang mengutip PVMBG lewat MAGMA Indonesia. Pustaka rasterio dan OpenCV juga dipakai; kutip sesuai petunjuk sitasi di dokumentasi resminya.</p></div>")

css = open(os.path.join(HERE, "style.css")).read()
doc = (f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Pemahaman Tubes PCD — Gunung Ibu</title>'
       f'<style>{css}</style></head><body>{"".join(B)}</body></html>')

tool = os.path.join(tempfile.mkdtemp(), "pdf")
subprocess.run(["swiftc", os.path.join(HERE, "pdf.swift"), "-o", tool], check=True)
src = os.path.join(HERE, f".{NAMA}.html")
open(src, "w").write(doc)
try:
    subprocess.run([tool, src, os.path.join(OUT, NAMA + ".pdf"), os.path.join(HERE, "paginate.js")], check=True)
finally:
    os.remove(src)
