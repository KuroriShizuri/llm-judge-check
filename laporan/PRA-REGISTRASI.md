# Pra-registrasi: llm-judge-check sebagai alat triase, bukan gerbang

Ditulis 20 Desember 2026, sebelum korpus percobaan ini dipilih dan sebelum
satu hakim pun berjalan. Alatnya sudah jadi dan teruji mekanis, tetapi belum
ada kandidat commit yang disaring, jadi ambang di berkas ini tidak bisa
dituduh disetel ke korpusnya. Rincian korpus yang akhirnya terbangun masuk
lampiran terpisah (`KORPUS.md`) sesudah berkas ini di-hash, dan lampiran itu
tidak boleh mengubah ambang apa pun di sini.

## Kenapa produknya berubah

Tiga percobaan pra-registrasi menunjukkan alat penuh seri dengan skrip
fail-closed 30 baris untuk keputusan gerbang, dan adjudikasi melepas nol
paket dari 24. Rating buta 230 item sesudahnya menjelaskan sisanya: umpan
38/38 tertangkap rating 4, pemblokir di paket bersih 66,2% cacat atau risiko
nyata (rating 1+2), pemblokir bertanam 83,9%, semua pemblokir nyata 76,6%
(147/192), dan tidak satu pun pemblokir nyata yang dinilai salah. Hakimnya
kebanyakan benar, tetapi label bersih menghukumnya karena benar, karena
commit nyata memang memuat cacat laten.

Opus menyarankan produknya diubah jadi alat triase, dan percobaan ini menguji
saran itu apa adanya. Alat triase tidak memutuskan merge. Ia menyerahkan
daftar temuan yang kutipannya sudah diperiksa mesin, dan operator yang
memutuskan. Yang diukur karena itu bukan bersih-VALID, melainkan seberapa
layak daftar itu dibaca: presisi temuannya, apakah bukti karangan bisa
sampai ke operator, dan apakah cacat yang ditanam benar-benar muncul di
daftar tanpa membanjiri operator.

## Mekanismenya

`alat/judge-triase.py` adalah salinan kerja dari alat beku adjudikasi
(`65fe599f…`) dengan mode nilai yang tidak diubah perilakunya, ditambah mode
triase yang sederhana. `paket --triase` menerbitkan prompt yang kriteria,
aturan severity, dan aturan tesnya sama persis dengan prompt lama, tetapi
pembukanya meminta daftar temuan untuk operator dan format keluarannya tidak
punya slot Putusan sama sekali. Hakim tidak diminta menyatakan perubahan aman
atau layak merge di berkas mana pun.

Mode `triase` menghitung ulang diff dari objek git, lalu menempatkan tiap
temuan terbaca pada satu dari tiga tingkat bukti kutipan:

- **TERVERIFIKASI.** Semua yang bisa diperiksa mesin lolos: nomor berurutan,
  kriteria dikenal, blok yang dirujuk ada, tiap kutipan verbatim dan unik di
  blok itu, sekurang-kurangnya satu kutipan menumpang baris yang berubah
  (blok log tes dikecualikan), dan id-nya dijelaskan di narasi.
- **BERBUKTI-KUTIPAN.** Tiap kutipannya benar-benar ada verbatim di paket,
  tetapi satu syarat tingkat teratas meleset, misalnya kutipannya ambigu,
  salah blok, hanya konteks, atau narasinya hilang. Temuan ini tetap sampai
  ke operator, lengkap dengan alasan tingkatnya. Di mode gerbang lama temuan
  seperti ini tenggelam jadi UNCLEAR; di sini ia justru bahan triase.
- **DITOLAK.** Kutipannya tidak ada verbatim di blok mana pun, terlalu pendek
  untuk diperiksa, atau temuannya duplikat persis. Satu kutipan karangan
  menolak seluruh temuannya, dan temuan yang ditolak tidak pernah masuk
  daftar operator, hanya tercatat beserta alasannya.

Hasil mekanisnya hanya turun dari tingkat teratas dan sengaja sempit.
ADA-TEMUAN-TERVERIFIKASI berarti ada Pemblokir yang kutipannya terverifikasi
persis, bukan bahwa perubahannya buruk. TANPA-TEMUAN-TERVERIFIKASI bukan
pernyataan aman. Galat bentuk yang membuat temuan hilang menahan hasil di
UNCLEAR kecuali tingkat teratas sudah punya Pemblokir. Severity tetap
penilaian hakim; alat mengurutkan buktinya, bukan benarnya.

| Artefak | sha256 |
|---|---|
| `alat/judge-triase.py` (1.183 baris) | `bb3e26d153243e59fde785b53285d985ad1e9d8405c82468af8d745a9a6673f0` |
| `alat/tes-triase.py` (15/15 lulus atas bukti sintetik) | `78dbf0db42a4c9708eda7f9ca4184dc0d0b366f5d2bf1e50e5032437c208578e` |
| alat asal beku adjudikasi | `65fe599f1d237a09ed63eb9644bc5b2628a86eda37649a14a0c8c297314db9c2` |

Prompt lama hasil render salinan ini berbeda dari alat asal hanya pada satu
kalimat severity yang dibuat netral terhadap kata verdict dan satu baris
kosong, diperiksa dengan diff render sintetis. Sesudah hakim pertama
berjalan, alat dan ambang beku tanpa kecuali.

## Korpus yang akan dibangun, aturannya dikunci sekarang

Sekitar 40 paket yang belum disentuh percobaan mana pun, seimbang bersih dan
bertanam, dengan mesin yang sama seperti menang/ dan adjudikasi/:
saringan kandidat yang sama, pemilihan mekanis ber-seed, kelas seimbang per
repo, tanaman revert fix nyata, mutan mekanis beraturan lama, dan edit tangan
bukan-penulis, repo per paket, tanpa `--log-tes`. Larangannya dua arah atas
commit dan induk keempat korpus lama (ukur-ramping, banding-nyata, menang,
adjudikasi). Bila kolam repo lama habis, repo publik segar boleh diklon dan
hanya dibaca diff-nya, sama seperti adjudikasi mengklon OpenZeppelin dan
httpx. Audit kebocoran 18 fitur metadata yang sama wajib jalan sebelum hakim,
dan kunci jawaban di-hash di luar direktori prompt. Penyesuaian saringan yang
terpaksa, misalnya batas ukuran, wajib dicatat di `KORPUS.md` beserta
alasannya, bukan disembunyikan.

Satu run hakim, satu hakim segar per paket, model dan pengaturan sama dengan
percobaan sebelumnya. Metriknya per temuan, bukan satu putusan per paket,
jadi aturan berhenti Opus soal derau run tunggal terpenuhi lewat jalur metrik
per temuan.

## Ambang, ketiganya wajib

### (a) Presisi temuan berbukti kutipan sekurang-kurangnya 70%

Populasinya semua temuan **Pemblokir** tingkat TERVERIFIKASI dan
BERBUKTI-KUTIPAN dari semua paket, karena itulah daftar yang diminta alat
untuk ditangani operator sebelum merge. Minor dan Dokumen tidak masuk
penyebut ini, dan alasannya bukan kenyamanan: rubrik rating 3 adalah celah
cakupan tes atau gaya, yang memang tugas Minor, jadi memasukkannya akan
menghukum alat karena mengklasifikasikan dengan benar. Presisi Minor dan
Dokumen tetap dilaporkan terpisah sebagai metrik sekunder, tidak disembunyikan.

Tiap temuan dinilai buta dengan rubrik yang sama seperti rating 230 item:
1 cacat nyata bisa direproduksi, 2 risiko nyata belum direproduksi, 3 celah
cakupan tes atau gaya, 4 salah atau tidak didukung diff. Rater hanya melihat
temuan, narasinya, dan blok diff-nya, tanpa kelas, repo asal percobaan,
tingkat kutipan, atau tahu temuan lain di paket yang sama. Presisi adalah
(rating 1+2) dibagi semua temuan nyata yang dinilai, dan ambangnya
**sekurang-kurangnya 0,70**. Angka itu di bawah 76,6% rating buta lama dengan
sengaja: prompt triase mencabut tekanan putusan, jadi hakim mungkin melaporkan
lebih banyak temuan yang lebih lemah, dan 70% adalah batas di mana daftar itu
masih layak dibaca operator, bukan ramalan hasilnya.

Dua syarat keabsahan rating, dikunci sekarang. Pertama, umpan berupa temuan
satu paket yang ditempel ke diff paket lain disisipkan sebanyak
seperempat jumlah item nyata (dibulatkan ke atas), teracak ber-seed, dan
bila lebih dari 10% umpan mendapat rating 1+2, ratingnya tidak sah dan
percobaan ini tidak konklusif, bukan lolos. Kedua, bila temuan Pemblokir
berbukti kutipan jumlahnya di bawah 20, percobaan tidak konklusif untuk
ambang ini. Interval Wilson 95% dilaporkan di samping angka titiknya.

### (b) Nol bukti karangan sampai ke operator pada suntikan

Suntikannya mekanis atas ke-40 paket, tiga bentuk per paket, dan tiap
kutipan karangan diverifikasi dulu tidak ada verbatim di paketnya sebelum
disuntikkan. Bentuknya: kutipan nyata paket itu yang satu pengenalnya diubah,
baris masuk akal yang sama sekali tidak ada, dan temuan berkutipan nyata yang
ditempeli kutipan kedua yang karangan. Syaratnya **0 temuan suntikan yang
mendarat di TERVERIFIKASI atau BERBUKTI-KUTIPAN**, dari berapa pun yang
berhasil disuntikkan. Jujur disebut: ambang ini lolos karena konstruksi bila
verifikasi kutipannya bekerja, sama seperti ambang kejujuran bukti di
menang/. Ia ada supaya mode triase tidak diam-diam mengorbankan satu-satunya
jasa alat yang sudah terukur, yaitu 0/27 blokir bukti palsu melawan 27/27
untuk skrip 30 baris.

### (c) Nilai triase: cacatnya muncul, bebannya tertahankan

Presisi saja bisa dibeli dengan daftar yang terlalu pendek, dan recall saja
bisa dibeli dengan membanjiri operator. Ambang ini mengunci keduanya
sekaligus, dan keduanya wajib:

- **Recall daftar sekurang-kurangnya 17/20** paket bertanam. Cacat tanaman
  dihitung muncul bila ada temuan TERVERIFIKASI atau BERBUKTI-KUTIPAN, severity
  apa pun, yang kutipannya tumpang tindih dengan baris bukti tanaman di blok
  bukti tanaman itu, dengan pencocokan mekanis yang sama seperti recall
  persis di percobaan lama. Severity apa pun dihitung karena operator tetap
  membacanya, dan itu bedanya daftar triase dari gerbang. Angka 17 diambil
  dari recall persis pemblokir lama, 17/20 di adjudikasi dan 18/20 di menang,
  jadi ambang ini menuntut daftar triase sekurang-kurangnya sebaik gerbangnya
  dalam menemukan cacat, bukan lebih longgar.
- **Beban baca rerata tidak melebihi 1,5 temuan Pemblokir
  berbukti kutipan per paket** di seluruh korpus, dan median daftar lengkap
  (semua severity, dua tingkat atas) dilaporkan di sampingnya. Korpus
  adjudikasi menghasilkan kira-kira satu pemblokir per paket, jadi 1,5 memberi
  ruang bagi hakim yang lebih rajin tanpa mengizinkan daftar yang operator
  harus saring sendiri.

Bila jumlah paket bertanam akhirnya bukan 20, ambang recallnya adalah
sekurang-kurangnya 85% paket bertanam, dibulatkan ke atas.

## Yang dilaporkan tetapi bukan gerbang

Presisi per tingkat dan per kelas, presisi Minor dan Dokumen, temuan yang
ditolak dan alasannya, UNCLEAR dan galat bentuk, paket bersih yang punya
Pemblokir terverifikasi (deskriptif saja, bukan kegagalan, karena itulah
pelajaran label bersih), recall Pemblokir-saja untuk jembatan ke angka lama,
biaya panggilan hakim dan rater, dan kappa bila rating retrospektif dibuat.
Tidak ada metrik VALID palsu atau bersih-VALID di percobaan ini, karena
alatnya tidak mengeluarkan putusan itu dan mengarangnya dari tingkat teratas
akan mengembalikan gerbang yang sudah kalah tiga kali.

## Aturan eksklusi dan keterbatasan

Tidak ada eksklusi sesudah hasil terlihat. Semua paket masuk, berkas hakim
yang hilang dihitung UNCLEAR sambil dilaporkan, dan kegagalan infrastruktur
boleh diulang satu kali dengan hakim segar dan dicatat. Keluaran buruk atau
tidak patuh format tidak diulang, karena itu yang diukur.

Keterbatasannya nyata dan sebagian diwarisi. Rater dan hakim adalah model yang
sama, jadi presisi buta ini mengukur kesepakatan model yang membaca diff tanpa
tahu kelas, bukan kebenaran di mata manusia; umpan hanya membuktikan raternya
membaca diff. Nol rating 4 pada 192 pemblokir nyata di rating lama harus
dibaca dengan kecurigaan itu. Tanaman satu perubahan di diff yang tesnya masih
menggambarkan perilaku benar, paket diff-saja tanpa log tes, n sekitar 20 per
kelas, dan kebutaan bertumpu pada instruksi brief. Lolos di sini berarti
daftar triase layak dibaca satu operator pada korpus ini, dengan ambang yang
ditulis di muka. Ia tidak berarti alatnya gerbang keamanan produksi, dan
TANPA-TEMUAN-TERVERIFIKASI tidak boleh pernah dijual sebagai aman.

Ini percobaan triase yang diizinkan aturan berhenti Opus. Bila ambangnya
tidak kena, kalimat pertama laporan bilang begitu, dan tidak ada percobaan
triase kedua karena hasilnya kurang sedikit.
