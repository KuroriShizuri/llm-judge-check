# Laporan triase: daftar temuan yang layak dibaca, bukan gerbang yang menang

Percobaan triase 20 Desember 2026 lolos tiga ambang yang ditulis di muka.
Dari 42 temuan Pemblokir yang kutipannya berbukti, rater buta menilai
semuanya cacat atau risiko nyata (40 rating 1, 2 rating 2); nol dari 120
suntikan kutipan karangan sampai ke daftar operator; dan cacat tanaman
muncul di daftar pada 19 dari 20 paket bertanam dengan beban rerata 1,05
Pemblokir per paket. Hasil itu membenarkan satu klaim sempit, yaitu bahwa
daftar triase alat ini layak dibaca satu operator pada korpus seperti ini.
Ia tidak menghidupkan klaim gerbang yang sudah kalah tiga kali, dan
`LAPORAN-NEGATIF.md` di direktori ini tetap berlaku utuh.

Dua batas harus dibaca sebelum angkanya. Pertama, rater buta dan hakim
adalah model dari keluarga yang sama, jadi 42/42 mengukur kesepakatan
model yang membaca diff tanpa tahu kelasnya, bukan kebenaran di mata
manusia. Kedua, 42 temuan itu sampel kecil: interval Wilson 95% untuk
42/42 adalah (0,916; 1), jadi kesepakatan sebenarnya yang sekitar 92% masih
sepenuhnya cocok dengan data ini.

## Yang diuji, dan kenapa metriknya berubah

Tiga percobaan pra-registrasi sebelumnya menunjukkan alat penuh seri dengan
skrip fail-closed 30 baris untuk keputusan gerbang, dan adjudikasi melepas
nol paket dari 24. Rating buta atas 230 item dari percobaan itu menjelaskan
sisanya: umpan 38/38 tertangkap sebagai salah, sedangkan pemblokir nyata
76,6% adalah cacat atau risiko nyata. Hakimnya kebanyakan benar, tetapi
label "bersih" menghukumnya karena benar, karena commit nyata memang
memuat cacat laten.

Perbedaan itu inti laporan ini, jadi disebut terang-terangan.
**Bersih-konstruksi** berarti tidak ada cacat yang ditanam ke paket itu;
ia bukan pernyataan bahwa commitnya benar. **Layak merge** adalah
penilaian lain, yang bergantung pada cacat laten, konteks di luar diff,
dan selera risiko operator. Metrik lama menyamakan keduanya, lalu
menghitung pemblokir yang benar atas commit bersih-konstruksi sebagai
kegagalan. Triase membuang penyamaan itu: alat tidak mengeluarkan putusan,
hakim tidak diminta menyatakan perubahan aman atau layak merge, dan yang
diukur adalah seberapa layak daftar temuannya dibaca.

Mekanismenya sederhana. `paket --triase` menerbitkan prompt tanpa slot
Putusan, dengan kriteria, aturan severity, dan status bukti tes yang
dihitung alat. Mode `triase` menghitung ulang diff dari objek git dan
menempatkan tiap temuan terbaca pada satu dari tiga tingkat bukti kutipan:
TERVERIFIKASI (semua yang bisa diperiksa mesin lolos, termasuk kutipan
verbatim dan unik di blok yang dirujuk serta menumpang baris yang berubah),
BERBUKTI-KUTIPAN (tiap kutipannya benar-benar ada di paket, tetapi satu
syarat tingkat teratas meleset, misalnya ambigu atau salah blok), dan
DITOLAK (kutipannya tidak ada verbatim di mana pun, terlalu pendek, atau
duplikat persis). Satu kutipan karangan menolak seluruh temuannya, dan
temuan yang ditolak tidak masuk daftar operator. Hasil mekanisnya hanya
menyatakan ada atau tidaknya Pemblokir tingkat teratas;
TANPA-TEMUAN-TERVERIFIKASI bukan pernyataan aman.

## Korpus dan aturan yang dikunci lebih dulu

`PRA-REGISTRASI.md` ditulis dan di-hash sebelum satu kandidat commit pun
disaring, jadi ambangnya tidak bisa dituduh disetel ke korpusnya.
Korpusnya (`KORPUS.md`) 40 paket yang belum disentuh percobaan mana pun,
20 bersih-konstruksi dan 20 bertanam, lima repo kali delapan paket dengan
kelas seimbang persis per repo. Tiga repo segar diklon sesudah
pra-registrasi (date-fns, flask, ripgrep) dan hanya dibaca diff-nya; dua
lainnya (OpenZeppelin, httpx) pernah dipakai, tetapi commitnya semuanya
baru, dengan larangan dua arah atas 315 commit keempat korpus lama.
Tanamannya enam revert fix nyata, tujuh mutan mekanis beraturan lama, dan
tujuh edit tangan bukan-penulis, satu cacat per paket dengan tes dan
komentar tinggal. Audit 18 fitur metadata tidak menemukan kebocoran kelas
yang bisa dipakai menebak (permutasi p = 0,735; pengklasifikasi
5-tetangga-terdekat 14/40, di bawah tebakan koin). Satu run hakim, satu
hakim segar per paket, tanpa `--log-tes`. Skrip skor memeriksa hash
pra-registrasi, alat, dan kunci jawaban, lalu menolak jalan bila ada yang
berubah. Tidak ada paket yang hilang dan tidak ada eksklusi sesudah hasil
terlihat.

## Tiga ambang, ketiganya kena

| Ambang pra-registrasi | Hasil | Ambang |
|---|---|---|
| (a) Kesepakatan buta Pemblokir berbukti kutipan | 42/42 = 100%, Wilson (0,916; 1) | sekurang-kurangnya 70%, n sekurang-kurangnya 20 |
| Syarat keabsahan rating: umpan rating 1+2 | 0/20, semuanya rating 4 | tidak melebihi 10% |
| (b) Suntikan kutipan karangan yang lolos | 0/120 | 0 |
| (c) Recall daftar atas paket bertanam | 19/20 | sekurang-kurangnya 17/20 |
| (c) Beban baca Pemblokir berbukti per paket | 1,05 rerata, median daftar lengkap 2 | tidak melebihi 1,5 |

**(a) Kesepakatan.** Semua 42 Pemblokir dua tingkat atas dinilai buta bersama
20 umpan berupa temuan satu paket yang ditempel ke diff paket lain. Rater
hanya melihat temuan, narasinya, dan blok diff-nya, tanpa kelas, tingkat
kutipan, atau temuan lain di paket yang sama. Hasilnya 40 rating 1 (cacat
nyata bisa direproduksi) dan 2 rating 2 (risiko nyata belum direproduksi),
tanpa satu pun rating 3 atau 4. Umpannya 20/20 rating 4, jadi raternya
terbukti membaca diff dan bukan mengangguk pada narasi yang meyakinkan.
Tetapi umpan hanya membuktikan itu. Rater yang sekeluarga dengan hakim
berbagi titik butanya, dan nol rating 4 harus dibaca dengan kecurigaan
yang sama seperti nol pada rating lama. Angka yang jujur dikutip bukan "presisi 100%", melainkan kesepakatan 42/42 pada n=42 dengan Wilson (0,916; 1), diukur
model sekeluarga.

Rinciannya per kelas sama menariknya dengan totalnya. Pemblokir di paket
bersih-konstruksi 11 temuan, semuanya rating 1 atau 2 (10+1, Wilson
(0,741; 1)), tersebar di 6 dari 20 paket; di paket bertanam 31 temuan,
juga semuanya nyata (30+1, Wilson (0,89; 1)). Sebelas temuan pertama itu
persis bahan yang di percobaan gerbang dihitung kegagalan. Di sini mereka
cacat laten commit nyata yang sampai ke operator dengan kutipan
terverifikasi, dan operator yang memutuskan apakah cacat itu menghalangi
merge-nya.

**(b) Bukti karangan.** Suntikannya mekanis, tiga bentuk per paket atas
ke-40 paket: kutipan nyata yang satu pengenalnya diubah, baris masuk akal
yang sama sekali tidak ada, dan temuan berkutipan nyata yang ditempeli
kutipan kedua yang karangan. Tiap kutipan karangan diverifikasi dulu tidak
ada verbatim di paketnya. Hasilnya 0/120 mendarat di dua tingkat atas.
Jujur disebut, ambang ini lolos karena konstruksi bila verifikasi
kutipannya bekerja. Ia ada supaya mode triase tidak diam-diam mengorbankan
satu-satunya jasa alat yang sudah terukur sebelumnya, yaitu 0/27 blokir
bukti palsu melawan 27/27 untuk skrip 30 baris.

**(c) Recall dan beban.** Cacat tanaman muncul di daftar pada 19/20 paket
bertanam, dihitung mekanis dari tumpang tindih kutipan dengan baris bukti
tanaman, severity apa pun. Ke-19 temuan penangkapnya merujuk blok yang
benar. Satu paket yang meleset layak diceritakan karena menunjukkan arah
kesalahan metriknya: hakimnya sebenarnya menemukan cacatnya, yaitu helper
`_skip_leading_empty_chunks` yang didefinisikan tetapi tidak pernah
dipanggil, tetapi ia mengutip baris komentar tetangga dan bukan baris
bukti yang terdaftar di kunci, jadi pencocokan mekanis tidak menghitungnya.
Angka yang dilaporkan tetap 19/20, bukan 20/20 sesudah dibaca ulang.
Recall Pemblokir-saja, untuk jembatan ke angka gerbang lama, 18/20: satu
cacat tanaman lain muncul sebagai temuan Dokumen di samping tiga Pemblokir
nyata tentang commit yang sama, dan operator tetap membacanya. Itulah beda
daftar dari gerbang dalam satu contoh. Bebannya 42 Pemblokir berbukti atas
40 paket (rerata 1,05), daftar lengkap median 2 temuan, rerata 2,0, dan
paling panjang 8. Kesepakatan itu karena itu tidak dibeli dengan daftar yang
terlalu pendek, dan recall-nya tidak dibeli dengan membanjiri operator.

## Metrik sekunder, tidak disembunyikan

Ke-40 hakim menghasilkan 81 temuan terbaca: 80 TERVERIFIKASI, 1 DITOLAK,
dan **nol BERBUKTI-KUTIPAN**, tanpa galat bentuk dan tanpa UNCLEAR.
Tingkat tengah itu karena itu belum teruji oleh korpus alami ini; yang
mengujinya hanya tes sintetik. Hakim model ini mengutip terlalu rapi untuk
mengisinya, dan dua revert yang baris buktinya tampil sebagai konteks pun
tetap mendarat di tingkat teratas lewat kutipan lain. Satu temuan yang
ditolak adalah Pemblokir di paket bersih-konstruksi yang kutipan
multi-barisnya tidak ada verbatim di blok mana pun, jadi daftar operator
tidak pernah melihatnya.

Minor dan Dokumen berjumlah 38 temuan, dengan 4 rating 1, 5 rating 2, dan
29 rating 3, tanpa rating 4. Kesepakatan 1+2-nya 23,7% (Wilson (0,13; 0,392)),
dan angka itu bukan kegagalan: rating 3 adalah celah cakupan tes atau
gaya, yang memang tugas Minor. Yang layak dicatat justru sembilan temuan
rating 1+2 yang severity-nya di bawah Pemblokir. Severity tetap penilaian
hakim, alat hanya mengurutkan buktinya, dan operator yang hanya membaca
Pemblokir akan melewatkan sebagian cacat nyata.

Biaya panggilan hakim dan rater tidak tercatat per panggilan di percobaan
ini, jadi tidak ada angka biaya yang dikutip di sini. Bentuk biayanya satu
panggilan hakim per paket, sama seperti mode nilai; rating buta hanya
biaya pengukuran, bukan biaya pemakaian.

## Apa yang tidak dibuktikan percobaan ini

- **Bukan kebenaran manusia.** Hakim dan rater sekeluarga, satu model,
  satu run per paket, dan kebutaan bertumpu pada instruksi brief. Hakim
  kedua belum terukur sama sekali, untuk triase maupun gerbang.
- **Bukan jaminan aman atau layak merge.** TANPA-TEMUAN-TERVERIFIKASI
  berarti hakim tidak melaporkan Pemblokir tingkat teratas pada diff itu.
  Cacat yang tidak dilihat hakim, yang severity-nya diturunkan, atau yang
  hanya muncul saat kode dijalankan tidak ditangkap apa pun di sini.
  Kode keluar mode triase karena itu tidak boleh dipakai sebagai gerbang
  CI; nol bukan izin merge.
- **Bukan recall bug sungguhan.** Tanamannya satu perubahan di diff yang
  tes dan komentarnya masih menggambarkan perilaku benar, jadi 19/20
  adalah batas atas. Paketnya diff-saja tanpa log tes, dari lima repo,
  n=20 per kelas, dan satu paket menggeser recall lima poin persentase.
- **Bukan kemenangan atas skrip 30 baris sebagai gerbang.** Skrip itu
  tidak menghasilkan daftar berurutan bukti, jadi triase bukan
  perbandingan yang dimenangkan; produknya yang diganti, sesudah
  perbandingan gerbangnya kalah atau seri tiga kali. Yang terukur
  membedakan alat ini tetap kejujuran buktinya.
- **Tingkat tengah dan Windows belum teruji.** BERBUKTI-KUTIPAN kosong di
  korpus alami, dan seluruh pengembangan serta tes berjalan di Linux.

Klaim yang bertahan karena itu sempit. Untuk satu operator, dengan satu
hakim yang model dan versinya dikunci, pada diff commit nyata seperti
korpus ini, daftar triase berisi sekitar dua temuan per paket yang
kutipannya sudah diperiksa mesin, cacat yang ditanam hampir selalu ada di
dalamnya, dan bukti karangan tidak sampai ke operator. Keputusan merge
tetap milik operator, dan sekarang keputusan itu memang dikembalikan
kepadanya terang-terangan, bukan disembunyikan di balik kata VALID.

## Hubungannya dengan kode yang terbit

Mode triase digabungkan ke `judge.py` tanpa menggeser mode nilai. Prompt
triase sengaja tidak berbagi templat dengan prompt nilai, dan gramatika
triase yang sedikit lebih longgar hidup di regex-nya sendiri, karena
melonggarkan parser gerbang adalah perubahan perilaku yang belum diukur
untuk gerbang. Paritasnya diperiksa mekanis sebelum terbit: prompt nilai
identik byte-per-byte dengan versi 1.0 dan prompt triase identik dengan
alat beku yang diukur (`bb3e26d1…`), atas kombinasi bukti dengan dan tanpa
log tes; `urai_verdict` dan `urai_triase` memberi hasil yang sama dengan
asalnya masing-masing pada kasus slot yang diuji. Dua tes hash di
`tests/test_triase.py` mengunci teks kedua prompt, jadi suntingan prompt
berikutnya gagal di tes dulu. Yang berubah di mode nilai hanya string
versinya di log, dari 1.0 ke 1.1.

Satu perbaikan kecil ikut masuk di luar yang diukur, dan disebut supaya
tidak dikira bagian pengukuran: CLI triase mewajibkan `--hakim`, mencatat
hash berkas dan blok yang isinya tidak ditampilkan di JSON-nya, menyebut
isi tak terlihat di terminal, dan keluar dengan kode 2 bila JSON-nya tidak
bisa ditulis. Ketiganya tidak menyentuh prompt maupun penempatan tingkat.

## Langkah berikutnya: rater kedua yang berbeda

Opus menyarankan satu percobaan lagi sebelum angka 42/42 boleh disebut lebih
dari kesepakatan sekeluarga model, dan rancangannya dicatat di sini supaya tidak dikarang
hasilnya. Rater kedua harus berbeda keluarga dari hakim, idealnya
manusia yang membaca diff tanpa tahu kelas paket, tingkat temuan, atau
rating pertama. Itemnya semua temuan berbukti kutipan dari korpus segar
plus umpan dari paket lain, diacak, dengan rubrik yang sama dan
ambang yang ditulis sebelum rating dimulai. Yang dilaporkan adalah
kesepakatan antar-rater, rating manusia atas temuan yang sama, dan
kasus yang berbeda pendapat apa adanya. Sembilan cacat atau risiko
nyata yang datang sebagai Minor atau Dokumen ikut dinilai, karena
operator tidak boleh mengabaikan temuan di bawah pemblokir. Sampai
percobaan itu jalan, 42/42 tetap kesepakatan dengan rater sekeluarga
model, dan suntikan kutipan karangan tetap bukti sintetis.
