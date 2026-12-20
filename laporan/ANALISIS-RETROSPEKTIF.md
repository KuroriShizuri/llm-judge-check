# Analisis retrospektif pemblokir bersih: masalahnya label, lalu standar tes

## Vonis

Label konstruksi adalah masalah utamanya, dan standar hakim masalah
keduanya. Dari 80 pemblokir bersih pada run primer tiga percobaan, mayoritas
menunjuk cacat atau risiko nyata di commit yang memang tidak ditanami apa
pun, jadi bersih-VALID menghukum hakim karena benar. Sisa terbesarnya adalah
celah cakupan tes, dan di sanalah standar hakim ikut menyumbang, terutama
pada korpus pertama yang sengaja tanpa log tes.

## Cakupan dan cara

Run primer tiap percobaan: banding-nyata run-a (30 bersih), menang baru-a
(20 bersih), adjudikasi hakim-a (20 bersih). Run ulangan tidak digabung ke
hitung temuan supaya paket yang sama tidak terhitung dua kali; run ulangan
dipakai hanya untuk derau. Tiap pemblokir dibaca narasi dan blok buktinya,
lalu diberi rubrik Opus: 1 cacat nyata bisa direproduksi dari diff, 2 risiko
nyata belum direproduksi (bergantung keadaan luar paket, misalnya upgrade
proxy atau semantik feed), 3 celah cakupan tes atau gaya, 4 salah. Rincian
per temuan di `klasifikasi-bersih.csv`. Ini bacaan retrospektif model yang
sama dengan hakimnya, bukan rating buta, dan nol di kelas 4 harus dibaca
dengan kecurigaan itu: penulis yang sepakat dengan hakimnya sendiri bukan
bukti hakimnya tidak pernah salah. Paket rating buta disiapkan persis untuk
menguji angka ini.

## Distribusi

| Percobaan | Pemblokir bersih | 1 cacat | 2 risiko | 3 tes/gaya | 4 salah |
|---|---|---|---|---|---|
| banding-nyata | 58 | 27 | 5 | 26 | 0 |
| menang | 11 | 7 | 2 | 2 | 0 |
| adjudikasi | 11 | 7 | 4 | 0 | 0 |
| **Total** | **80** | **41 (51%)** | **11 (14%)** | **28 (35%)** | **0** |

Di level paket: 38 paket bersih terblokir, 24 di antaranya punya sekurang-
kurangnya satu cacat kelas 1, 29 punya kelas 1 atau 2, dan hanya 9 yang
terblokir semata-mata karena cakupan tes. Dengan kata lain, andaikan standar
tes dilonggarkan sampai nol pun, mayoritas blokir bersih tetap tegak karena
kode commitnya sendiri. Contoh kelas 1 yang tidak bergantung tafsir:
jalur supply-nol xorca yang mengembalikan keuntungan penyerang inflasi
vault dengan aritmetika dari tesnya sendiri, `renounceRole` yang tidak
menyinkronkan enumerasi peran, backup gagal yang ditelan catch kosong tepat
sebelum DELETE permanen, indeks bunga aToken yang tidak diperbarui di jalur
transfer, dan tes `getEModeCategory` yang asersinya saling bertentangan.

Pergeseran antarpercobaan juga bercerita. Korpus pertama 26 dari 58 adalah
celah tes, karena kriterianya menuntut tes terlihat dan paketnya tanpa log.
Sesudah prompt tes diperbaiki, celah tes turun jadi 2 dari 11 lalu 0 dari 11,
tetapi ketersediaan tidak naik, karena blokir kode nyata mengambil tempatnya.
Itu tanda hambatan label, bukan hambatan satu kriteria.

## Klaim "tidak ada tes": seberapa sering keliru?

Klaim ini tidak bisa diberi angka keliru dari pekerjaan yang sudah jalan.
Yang terbaca dari narasi dan blok buktinya: hakimnya biasanya menunjuk jalur
spesifik yang tes terlihatnya memang tidak sentuh, misalnya spawnSync
berurutan untuk klaim konkurensi, nilai 0 untuk semantik nominal lawan
terskala, dan referralCode nol di semua tes flashloan. Itu pola yang
konsisten, bukan verifikasi mekanis atas 28 klaim satu per satu. Cek teks
pada pohon repo saat ini hanya spot-check, dan ia menemukan tes untuk
sebagian jalur itu sekarang (misalnya `bridge-logic.spec.ts` untuk
backUnbacked, `mockStopResult` di tes konoha), tetapi pohon saat ini tidak
bisa membuktikan tes itu sudah ada pada commit sumbernya. Jadi berapa persen
klaim cakupan yang keliru terhadap repo pada commit itu belum terukur, dan
mengutip angka dari spot-check ini akan mengarang ketelitian yang tidak ada.

Riwayat perbaikan sesudahnya lewat git log pada baris yang ditunjuk tidak
kujalankan, jadi bagian itu belum terkerjakan dan tidak kuklaim. Cek yang
sudah jalan hanya membaca teks pohon saat ini, dan itu tidak cukup untuk
menanggalkan tes atau perbaikan.

## Derau hakim: uji khusus tidak perlu, angkanya sudah ada

Run ulangan yang sudah terekam cukup untuk memutuskan aturan ketiga. Pada
paket bersih, putusan terblokir diskordan antar-run 4/30 di banding-nyata
dan 2/20 di menang, sedangkan paket bertanam 0/30 dan 0/20. Efek yang
dicari selama ini adalah 3 paket dari 20, jadi derau run tunggal (2-4 paket)
seukuran efeknya, bukan jauh di bawahnya. Aturan berhenti Opus karena itu
sudah terpicu untuk perbandingan run tunggal: percobaan berikutnya wajib
run berulang per paket atau metrik per temuan. Uji derau khusus dengan
panggilan hakim baru tidak perlu untuk keputusan itu; ia hanya perlu bila
triase ingin interval derau yang lebih sempit daripada 50 paket bersih
berpasangan ini.

## Paket rating buta

`rating/` berisi 230 item teracak: 192 pemblokir run primer (80 bersih, 112
bertanam) plus 38 umpan berupa pemblokir satu paket yang ditempel ke blok
diff paket lain. Nama berkas hanya nomor urut acak, tanpa asal, repo, atau
percobaan, dan urutannya diacak dengan seed tetap. Kunci jawaban di
`kunci-rating.json` di luar direktori rating, hash sha256-nya di
`kunci-rating.sha256`. Rater yang memberi umpan skor 1-2 ketahuan tidak
membaca diff, dan laju itu bagian dari hasilnya, bukan alasan membuang item.
