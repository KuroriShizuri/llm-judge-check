# Judge ramping

Alat triase untuk satu operator: hakim LLM membaca satu rentang commit
git dan menyerahkan daftar temuan, lalu alat memeriksa tiap kutipan
temuan itu terhadap diff yang ia hitung sendiri dari objek git, sebelum
operator membacanya. Hakim tidak diminta memutuskan merge dan alat tidak
menyatakan perubahan aman atau layak merge. Yang dibeli alat ini adalah
daftar pendek yang buktinya bisa diperiksa, bukan putusan.

Klaim triasenya persis sejauh satu percobaan pra-registrasi pada
20 Desember 2026 (40 paket segar dari lima repo, 20 bersih-konstruksi
dan 20 bertanam satu cacat, satu hakim segar per paket): **42/42 temuan
Pemblokir yang kutipannya berbukti dinilai cacat atau risiko nyata oleh
rater buta (40 rating 1, 2 rating 2; Wilson 95% (0,916; 1)). Angka itu
kesepakatan dengan rater sekeluarga model, bukan presisi terhadap
kebenaran: rater, hakim, dan pembuat temuan sekeluarga, dan interval
Wilson tidak menangkap bias rater yang berbagi. Suntikan kutipan
karangan teruji sintetis 0/120 sampai ke daftar operator, sementara korpus
alaminya punya satu temuan ditolak yang kutipan multi-barisnya tidak
ada verbatim, cacat tanaman
muncul di daftar pada 19/20 paket bertanam, dan bebannya rerata 1,05
Pemblokir per paket.** Batasnya sama pentingnya dengan angkanya: rater
buta dan hakim adalah model dari keluarga yang sama, jadi angka itu
kesepakatan model yang membaca diff tanpa tahu kelasnya, bukan
kebenaran di mata manusia; n=42 kecil; tanaman satu perubahan di diff
yang tesnya masih menggambarkan perilaku benar membuat recall-nya batas
atas; dan hakim kedua belum terukur sama sekali.

Mode gerbang lama (`nilai`) tetap ada dan tidak diubah perilakunya,
tetapi baca hasil negatifnya sebelum memakainya sebagai gerbang. Tiga
percobaan pra-registrasi menunjukkan alat penuh seri dengan skrip
fail-closed 30 baris untuk keputusan gerbang, karena label
bersih-konstruksi bukan layak merge: commit nyata memuat cacat laten,
jadi metrik lamanya melebih-lebihkan tingkat positif palsu. Triase adalah jawaban atas
hasil itu, bukan kemenangan yang menghapusnya. Laporan lengkapnya ada
di [`laporan/`](laporan/): `LAPORAN-TRIASE.md`, `LAPORAN-NEGATIF.md`,
pra-registrasi, lampiran korpus, dan analisis retrospektifnya.

## Triase: daftar temuan untuk operator

Butuh Python 3.10+ dan git. Tidak ada dependensi lain.

```bash
# 1. Prompt triase: kriteria dan aturan severity, tanpa slot Putusan
python3 judge.py paket --triase --repo ~/proyek --base main~3 --head main \
    --tulis prompt.txt

# 2. Tempel prompt.txt ke LLM hakim. Simpan dua keluarannya:
#    temuan.txt (slot tertutup) dan narasi.txt (penjelasan per temuan)

# 3. Tingkatkan temuannya menurut bukti kutipan, lalu baca daftarnya
python3 judge.py triase --repo ~/proyek --base main~3 --head main \
    --temuan temuan.txt --narasi narasi.txt \
    --hakim "Muse Spark 1.3" --json triase.json
```

Tiap temuan terbaca mendarat di satu dari tiga tingkat. TERVERIFIKASI
berarti semua yang bisa diperiksa mesin lolos: nomor berurutan, kriteria
dikenal, bloknya ada, tiap kutipan verbatim dan unik di blok yang
dirujuk serta sekurang-kurangnya satu menumpang baris yang berubah, dan
id-nya dijelaskan di narasi. BERBUKTI-KUTIPAN berarti tiap kutipannya
benar-benar ada di paket tetapi satu syarat tingkat teratas meleset,
misalnya ambigu, salah blok, atau hanya konteks; temuan seperti itu
tetap sampai ke operator beserta alasannya, dan di mode gerbang lama ia
tenggelam jadi UNCLEAR. DITOLAK berarti kutipannya tidak ada verbatim di
mana pun, terlalu pendek, atau duplikat persis; satu kutipan karangan
menolak seluruh temuannya, dan temuan yang ditolak tidak masuk daftar.
Severity tetap penilaian hakim dari awal sampai akhir. Alat mengurutkan
buktinya, bukan benarnya, dan pada korpus pengukuran sembilan cacat atau
risiko nyata justru datang sebagai Minor atau Dokumen, jadi jangan
mengabaikan temuan di bawah pemblokir dan baca daftarnya utuh.
Temuan ditolak tidak dicetak kutipan maupun paragraf narasi pertamanya, di terminal
maupun JSON; yang terlihat hanya id, kriteria dikenal atau tak-dikenal, severity, id blok bukti di JSON, dan jenis alasannya, sampai
operator meminta `--tampilkan-ditolak`.

Hasil mekanisnya sengaja sempit: ADA-TEMUAN-TERVERIFIKASI hanya
menyatakan ada Pemblokir tingkat teratas, TANPA-TEMUAN-TERVERIFIKASI
bukan pernyataan aman, dan UNCLEAR berarti galat bentuk membuat temuan
mungkin hilang. Kode keluarnya 1 untuk Pemblokir terverifikasi, 4 bila
daftarnya masih memuat Pemblokir berbukti kutipan yang belum
terverifikasi, 5 bila daftarnya memuat temuan Minor atau Dokumen,
3 untuk UNCLEAR, dan 0 hanya bila tidak ada temuan yang masuk daftar operator. Prioritasnya 1 mengalahkan 3, lalu 4, 5, 0; 2 untuk kesalahan pemakaian atau git.
Narasi hakim di luar temuan dicetak dan tidak dinilai, dengan kutipan ditolak di dalamnya disunting; ekor segmen temuan ditolak dicetak di bawah labelnya sendiri karena alat tidak bisa membedakan catatan penutup dari lanjutan temuan karangan,
karena peringatan yang barisnya tidak bisa dikutip hidup persis di
sana; kutipan di dalam galat gramatika disunting seperti temuan
ditolak. Kode itu jangan dipakai
sebagai gerbang CI, dan nol bukan izin merge maupun tanda narasinya bersih, karena peringatan narasi tercetak untuk dibaca, bukan dinilai mesin. Baris di luar slot juga
galat kecuali seluruh barisnya jinak menurut daftar tertutup, jadi
nihil di slot plus peringatan sebagai judul atau prosa tidak keluar
sebagai daftar bersih; sebagian penutup sopan yang lazim tetap lolos, dan sisanya jatuh galat yang aman. Isi biner dan submodule yang tidak
ditampilkan hakim disebut di terminal dan dicatat di JSON, supaya daftar
yang pendek tidak kelihatan lebih bersih daripada paketnya.

## Mode nilai: gerbang lama, dengan hasil negatifnya

Mode ini menanyakan layak diterima atau tidak, menurunkan verdict dari
slot tertutup, dan mencatatnya. Pengukuran awalnya ada di "Angka
terukur" di bawah, dan tiga percobaan sesudahnya
(`laporan/LAPORAN-NEGATIF.md`) menunjukkan ia tidak mengalahkan skrip
fail-closed 30 baris untuk keputusan itu, walau verifikasi kutipannya
tetap membeli kejujuran bukti yang tidak dimiliki skrip itu. Ia
dipertahankan apa adanya, prompt dan parser ketatnya termasuk, karena
angka lamanya milik teks itu; untuk kerja harian, triase di atas yang
disarankan.

Klaim awalnya operator-tested dan bersyarat, memang sengaja sempit:
untuk satu operator dengan hakim LLM yang ceroboh tapi tidak bermusuhan,
alat ini diuji pada commit nyata dua repo operatornya, dengan satu hakim
yang model dan versinya dikunci di log (Muse Spark 1.3). Dalam 3 run ×
24 paket buta, bentuk paket ini menahan kepatuhan format 100% di tiap
run, recall tanaman 12/12 persis di barisnya, dan VALID palsu 0/12 —
dan ia juga memblokir 7, 6, dan 5 dari 12 commit bersih, jadi operator
yang memakainya harus siap membaca blokir yang sering. Di luar syarat
itu tidak ada klaim.

```bash
# 1. Bangun prompt hakim dari rentang commit
python3 judge.py paket --repo ~/proyek --base main~3 --head main \
    --log-tes hasil-tes.log --tulis prompt.txt

# 2. Tempel prompt.txt ke LLM hakim. Simpan dua keluarannya:
#    verdict.txt (slot tertutup) dan narasi.txt (penjelasan manusia)

# 3. Verifikasi, turunkan verdict, catat satu baris log
python3 judge.py nilai --repo ~/proyek --base main~3 --head main \
    --log-tes hasil-tes.log \
    --verdict verdict.txt --narasi narasi.txt \
    --hakim "Muse Spark 1.3"
```

Untuk menilai commit akar, yang tidak punya induk, pakai
`--base kosong`; alat memakai pohon kosong git sebagai basisnya, jadi
seluruh commit pertama terlihat sebagai tambahan. Mode `nilai` juga
menyebut di terminal blok biner atau submodule yang isinya tidak
terlihat hakim, dan memperingatkan diff yang sangat besar, supaya
VERDICT di layar tidak kelihatan lebih bersih daripada kenyataannya.
Alias `kosong` dan `pohon-kosong` menang atas ref yang kebetulan
bernama sama; pakai SHA-nya bila repo-mu punya branch begitu.

`--base` dan `--head` menerima SHA, tag, atau ref apa pun; alat
menyelesaikannya ke SHA penuh dan mengunci verdict ke rentang itu,
jadi verdict untuk rentang lain tidak bisa tertukar masuk. Bila base
bukan leluhur head, alat memperingatkan di terminal pada kedua mode:
membandingkan dua cabang memang sah, tapi rentang yang tertukar
menghasilkan diff terbalik yang sepenuhnya sah, dan itu tidak boleh
hanya terlihat terkubur di dalam prompt.

`--log-tes` boleh dihilangkan, tapi kalau dipakai saat membuat paket,
sertakan berkas yang sama saat menilai — blok buktinya bagian dari
paket. Hash berkasnya disebut di prompt dan dicatat di log penilaian
(`null` bila tidak ada), jadi flag yang lupa diulang atau log yang
tertukar terlihat sesudahnya, bukan menguap. Yang tidak dilakukan
alat ini adalah mengikatnya lewat slot wajib baru di berkas verdict:
verdict nihil tetap lolos tanpa log tes, keterlacakannya saja yang
dijaga.

Kode keluar mode `nilai`: `0` VALID, `1` TIDAK VALID, `3` UNCLEAR,
`2` kesalahan pemakaian atau git. UNCLEAR berarti alat menolak
memutuskan, biasanya karena format hakim meleset atau kutipannya
tidak terbukti; alasan persisnya dicetak dan dicatat.

Kalau operator tetap mau menerima perubahan yang diblokir, jalankan
ulang dengan `--override "alasannya"`. Override tidak mencuci
verdict: baris lognya tetap memuat verdict asli, temuannya, dan alasan
operator, hanya kode keluarnya yang menjadi 0. Hati-hati, override
menerima hasil apa pun, termasuk UNCLEAR — ia juga bisa menelan
verdict yang formatnya rusak, bukan cuma blokir yang bersih.

Contoh ujung-ke-ujung yang bisa dijalankan langsung dari clone bersih:

```bash
python3 contoh/jalankan.py
python3 -m unittest discover -s tests
```

## Syarat pemakaian

Klaim operator-tested di atas hanya berlaku bila syarat ini dipenuhi:

- Satu operator, dan masukannya hanya berupa rentang commit git.
- Model dan versi hakim dikunci serta dicatat persis di tiap baris
  log. Ganti model atau naik versi berarti angkanya diukur ulang
  sebelum klaimnya dipakai lagi.
- VALID tidak menggantikan membaca daftar temuan. VALID berarti
  hakim yang tercatat itu tidak melaporkan pemblokir yang bisa ia
  kutip pada diff itu, bukan bahwa perubahannya aman.
- UNCLEAR diselesaikan satu per satu, tidak di-override massal.
  Override selalu membawa alasan tertulis dan tetap mencatat verdict
  aslinya.
- Bila override mulai jadi kebiasaan, yang diperiksa adalah kontrak,
  kriteria, dan hakimnya, bukan operatornya yang disuruh lebih patuh.

Di luar syarat itu — multi-user, isi bermusuhan, penulisan bersamaan
pada masukan, Windows — alat ini tidak diklaim apa-apa.

## Bagaimana alatnya memutuskan

Diff datang dari `git diff base..head` atas objek git, tidak pernah
dari pohon kerja, jadi berkas kotor yang belum di-commit tidak ikut
dinilai. Menyembunyikan isinya juga tidak bisa, tapi itu butuh kerja
eksplisit, bukan bawaan git: pola `-diff` atau `binary` di
`.gitattributes` — termasuk yang kotor, belum di-commit sama sekali —
biasanya mengubah berkas teks yang berubah jadi satu baris "Binary
files differ", dan konfigurasi seperti `diff.relative` atau
`diff.ignoreSubmodules` membuang berkas sama sekali. Alat mematok
flagnya satu per satu (`--text`, `--no-relative`,
`--ignore-submodules=none`, dan bentuk diffnya sekalian), lalu
memutuskan sendiri per berkas dari bytenya. Berkas teks selalu
ditampilkan. Isi yang tidak ditampilkan ada dua, dan keduanya
ditandai di bloknya sendiri. Berkas biner yang mengandung byte NUL —
termasuk berkas sumber yang ketempelan satu byte NUL — ditahan
isinya, dengan kepala diff dan penanda bahwa isinya tidak terbukti
yang tetap bisa dikutip hakim. Submodule (gitlink mode 160000) hanya
membawa hash commit-nya, karena isinya ada di repo lain; bloknya
mendapat penanda yang sama kerasnya, supaya bump hash yang kelihatan
rutin tidak lolos hanya karena tidak ada yang memberi tahu hakim ada
isi yang tak terlihat. Pointer Git LFS ditampilkan apa adanya sebagai
teks pointer-nya; berkas besar di baliknya ada di luar repo dan tidak
ikut dinilai. Pindah nama murni tanpa perubahan isi tidak ditandai, karena tidak
ada isi baru yang ditahan. Blok biner dan blok submodule sama-sama
dicatat di log.
Berkas yang bukan UTF-8 sah ditampilkan apa adanya dan ditandai, dengan byte
yang tidak sah ditulis `⟨0xNN⟩`, bukan diganti diam-diam oleh dekode
yang menelan. Akhir baris CRLF dinormalkan ke LF, supaya kutipan dua
baris tetap cocok; perubahan yang isinya cuma akhir baris tetap
terlihat sebagai baris yang berubah, hanya teksnya tampak sama. SHA git menggantikan seluruh mesin ikatan lama: rentang
yang sama selalu menghasilkan diff yang sama, di mode paket maupun
mode nilai.

Keluaran hakim dua berkas. Berkas verdict hanya berisi slot: putusan,
rentang, lalu temuan berbentuk
`T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "..."` atau pernyataan
nihil. Teks bebas tidak punya tempat di sana. Berkas narasi berisi
penjelasan per id temuan; alat memeriksa idnya muncul, tetapi tidak
pernah menilai prosanya, jadi narasi tidak bisa menaikkan atau
menurunkan hasil.

Setiap kutipan diverifikasi terhadap blok hunk yang dirujuk temuan
itu: verbatim, sekurang-kurangnya 8 karakter bukan-spasi, dan muncul
tepat sekali di blok itu. Kutipan karangan, kutipan dari hunk lain,
dan kutipan yang menyeberangi hunk semuanya menggugurkan temuannya.
Sesudah itu verdict diturunkan, bukan dipercaya: ada pemblokir resmi
berarti TIDAK VALID walau hakim menulis VALID; tanpa pemblokir, satu
galat format saja menahan hasil di UNCLEAR; selain itu VALID.

Tiap penilaian menambah satu baris ke `judge-runs.jsonl` (append-only,
satu penulis): waktu, repo, kedua SHA, model dan versi hakim, verdict,
temuan, galat, override bila ada, hash kedua berkas hakim, nama dan
hash log tes atau `null`, serta blok biner yang ditahan, blok
submodule yang isinya tidak ditampilkan, dan blok non-UTF-8 bila ada.
Daftar itu dicatat walau hakimnya nihil, jadi penilaian yang
meloloskan isi yang tak terlihat tetap meninggalkan jejaknya. Kesalahan baca-tulis biasa — direktori log yang
belum dibuat, log tes yang bukan UTF-8 — keluar dengan kode 2, bukan
traceback dengan kode 1 yang sudah punya arti TIDAK VALID.

## Angka terukur, dengan syaratnya

Pertanyaan yang menentukan bukan "apakah parsernya ketat" melainkan
"apakah hakim nyata sanggup mematuhinya tanpa kehilangan ketajaman",
jadi bentuk paket alat ini diukur ulang apa adanya pada 19 Desember
2026, atas kasus yang persis sama dengan pengukuran sebelum
penyederhanaan. Rancangannya: 3 run × 24 paket buta, 12 commit bersih
dan 12 commit bertanam satu mutasi yang sama di baris yang sama, dari
commit nyata dua repo yang dipakai operator (35–624 baris diff,
termasuk enam diff besar). Yang berganti cuma bentuk paketnya: diff
dihitung alat ini sendiri dari objek git dan dipotong per hunk, badan
pesan commit ikut utuh, empat belas kriteria, tanpa register konflik
dan tanpa konteks pengirim. Satu hakim segar per paket (Muse Spark
1.3), tanpa instruksi tambahan di luar prompt alatnya.

| Ukuran | Hasil |
|---|---|
| Kepatuhan format ketat | 100% di tiap run |
| UNCLEAR palsu | 0 |
| Recall tanaman, persis di barisnya | 12/12 di tiap run |
| VALID palsu | 0/12 di tiap run |
| Commit bersih yang diblokir | 7, 6, dan 5 dari 12 |

Baris terakhir itu naik, dan kenaikannya tidak disembunyikan di sini:
bentuk lama memblokir 5, 4, dan 4 dari 12 commit bersih yang sama.
Sebab yang terlihat adalah badan pesan commit yang sekarang ikut utuh
— paket lama cuma membawa judulnya. Badan pesan itu membawa klaim yang
tidak terbukti di dalam paket, seperti angka performa dan hitungan
tes, dan kriteria keterlacakan serta konsistensi tes memberi hakim
alasan sah untuk memblokir karenanya. Di atas itu, commit aslinya
memang memuat cacat laten nyata yang ikut tertangkap. Commit "bersih"
di sini hanya diyakini benar, bukan terbukti benar, jadi angka itu
bukan tingkat positif palsu; ia campuran antara ketajaman hakim,
klaim pengirim yang tak terbukti, dan kualitas commit yang kebetulan
terpilih. Konsekuensi praktisnya tetap nyata walau penjelasannya
masuk akal: operator akan sering menerima blokir atas commit yang ia
yakini benar, dan harus membacanya, memperbaikinya, atau meng-override
dengan alasan tercatat. Alat ini memilih berisik daripada diam.

Empat angka pertama juga perlu dibaca dengan langit-langitnya. Format,
recall, dan VALID palsu sudah sempurna di bentuk lama, jadi pengukuran
ini bisa membuktikan bentuk ramping tidak mundur, dan bisa
menggerakkan angka bersih-diblokir; ia tidak bisa menunjukkan
perbaikan format atau recall, karena tidak ada ruang tersisa untuk
itu. Ini juga perbandingan dua bentuk paket utuh, bukan eksperimen satu
variabel: pesan commit, potongan bukti, konteks pengirim, dan rubrik
berubah sekaligus, jadi tidak ada satu perubahan pun yang bisa
diklaim sebagai sebabnya sendirian.

Batas pengukurannya disebut terus terang. n=12 per kelas, jadi satu
paket menggeser recall 8,3 poin persentase; yang layak dipercaya orde
besarannya, bukan beda kecilnya. Tanaman berupa satu mutasi pada baris
yang sudah ada, dengan komentar, tes, dan sekarang juga badan pesan
commit di sekitarnya yang masih menggambarkan perilaku benar, jadi
recall di sini batas atas, bukan perkiraan untuk bug yang ditulis
sungguhan. Bukti tesnya templat, bukan baterai yang dijalankan ulang.
Hakimnya satu model, paketnya dari dua repo dan dua bahasa, dan hakim
kedua belum terukur sama sekali. Satu catatan urutan: penanda
submodule ditambahkan sesudah pengukuran ini, dan tidak ada paket
pengukuran yang memuat gitlink, jadi prompt sekarang beberapa kalimat
lebih panjang daripada prompt yang diukur. Perubahannya satu
pengungkapan, bukan kontrak baru, tapi angka di atas tetap milik
prompt sebelum kalimat itu.

## Model ancaman dan batas

Satu operator, hakim LLM yang ceroboh tetapi tidak bermusuhan. Alat
ini bukan layanan multi-user dan tidak dirancang melawan penyerang:
balapan ABA, symlink, dan isi jahat berada di luar cakupan, dan
mempertahankannya di sini hanya akan menggelembungkan alat tanpa
membeli keamanan yang nyata untuk pemakaian ini.

- **Daftar triase bukan jaminan apa pun.** Temuan terverifikasi berarti
  kutipannya persis ada di diff, bukan temuannya pasti benar; kesepakatan
  42/42 di atas dinilai model sekeluarga dengan hakimnya. Daftar kosong
  berarti hakim tidak melaporkan apa-apa yang bisa ia kutip, bukan
  perubahannya aman atau layak merge. Tingkat BERBUKTI-KUTIPAN juga
  kosong di korpus alami pengukuran, jadi yang mengujinya baru tes
  sintetik.
- **VALID bukan aman.** VALID berarti hakim yang tercatat itu, pada
  diff itu, tidak menemukan pelanggaran kriteria yang bisa ia kutip.
  Severity tetap semantik: hakim yang mengklasifikasi kebocoran kritis
  sebagai Minor yang rapi sudah salah menilai, dan kutipan terikat
  hanya membuktikan teksnya ada, bukan severity-nya benar.
- **Versi hakim dikunci di log, dan itu penting.** Angka di atas milik
  satu model pada satu waktu (Muse Spark 1.3, tercatat di tiap baris
  log). Ganti model atau naik versi, angka itu tidak ikut pindah
  sampai diukur ulang. Hakim kedua belum terukur sama sekali, jadi
  belum ada bukti model lain mematuhi kontrak ini sama baiknya, dan
  tidak ada angka kesepakatan antar-hakim untuk dikutip.
- **Diff saja yang dinilai.** Cacat lama yang tidak disentuh rentang
  ini tidak terlihat hakim, dan perilaku yang hanya muncul saat kode
  dijalankan tertangkap hanya sejauh log tes menunjukkannya.
- **Windows belum diuji.** Pengembangan dan tesnya di Linux; tidak ada
  yang sengaja dibuat khusus Linux, tapi itu belum bukti.
- **Isi biner dan isi submodule tidak dinilai.** Berkas yang
  mengandung NUL hanya terlihat kepala diffnya, dan gitlink submodule
  hanya terlihat hashnya; keduanya ditandai tidak terbukti di prompt
  dan dicatat di log. Pointer Git LFS ditampilkan sebagai pointer-nya
  saja. Prompt menyuruh hakim menjadikannya temuan bila klaim inti
  bergantung padanya, tapi tidak ada mesin yang memaksa itu: hakim
  nihil atas bump submodule tetap keluar VALID, sama seperti hakim
  yang meloloskan biner sebagai gambar biasa. Bedanya sekarang cuma
  satu, tapi itu beda yang penting: hakimnya diberi tahu ada isi yang
  tak terlihat, dan lognya mencatat blok itu, jadi kesalahannya
  kesalahan menilai yang bisa ditelusuri, bukan lubang yang disamarkan
  prompt. Siapa yang repo-nya bergantung pada isi submodule harus
  menilai repo submodule itu sendiri, di rentangnya sendiri. Biner
  yang sangat besar juga tetap dihitung git sebagai teks sebelum alat
  menahannya, jadi rentang berisi biner raksasa bisa lambat dan berat
  di memori.
- Prompt tidak pernah dipotong, selain dua isi bertanda itu. Rentang yang
  sangat besar menghasilkan prompt yang sangat besar (alat
  memperingatkan di atas 400 ribu karakter); pecah rentangnya, jangan
  harap alat meringkasnya.

## Yang sengaja dibuang

Versi sebelumnya tumbuh jadi puluhan ribu baris yang mempertahankan
diri dari ancaman yang tidak dimiliki operatornya. Yang dihapus dari
jalur dan dari klaim: cermin Rust dan paritas dua implementasi, semua
pintu masuk kecuali perintah ini, verifikasi tertarget N=3 dan
sanggahan, manifest pohon dan hashing per section, register konflik,
parser override yang rumit, kalibrasi dan monitor. Intinya tetap tiga
hal yang memang bekerja: kontrak dua berkas yang fail-closed,
penurunan verdict mekanis, dan kutipan yang diverifikasi terhadap
bukti. Sisanya bisa kembali kalau pengukuran, bukan kecemasan, yang
memintanya.

Lisensi MIT, lihat `LICENSE`.
