# Laporan negatif llm-judge-check: gerbang yang tidak mengalahkan skrip 30 baris

> Catatan terbit, 20 Desember 2026: laporan ini ditulis sebelum percobaan
> triase berjalan, dan bagian terakhirnya karena itu masih menyebut dua
> percobaan tersisa. Triase sudah berjalan dan lolos tiga ambang
> pra-registrasinya (`LAPORAN-TRIASE.md` di direktori ini). Itu tidak
> mengubah satu pun kesimpulan gerbang di bawah, dan teks aslinya sengaja
> tidak disunting supaya urutannya bisa diaudit. Reproduksi wajib tidak
> dijalankan, karena produknya sudah diputuskan bukan gerbang.


Tiga percobaan pra-registrasi memberi jawaban yang sama dari arah berbeda, dan
jawaban itu layak terbit apa adanya. Pada hakim yang patuh, alat penuh
llm-judge-check setara dengan skrip fail-closed 30 baris untuk keputusan
gerbang. Komponen yang terbukti bernilai hanya dua, yaitu fail-closed dan
verifikasi kutipan, dan ketersediaan dibatasi standar hakim, bukan parser.
Tidak ada klaim kemenangan, dan repo tidak diubah atas hasil ini.

## Aturan berhenti (Opus 5.5, dikunci sebelum percobaan berikutnya)

1. Maksimal dua percobaan lagi: reproduksi wajib dan triase. Masing-masing
   memakai ambang yang ditulis di muka; tidak ada percobaan ketiga karena
   hasil kedua "kurang sedikit".
2. Reproduksi wajib gagal mencapai bersih-VALID sekurang-kurangnya 17/20
   dengan recall tanaman sekurang-kurangnya 90% berarti berhenti mengejar
   gerbang. Alat dipertahankan sebagai pemeriksa bukti, bukan gerbang merge.
3. Derau hakim per paket lebih besar dari efek yang dicari berarti berhenti
   membandingkan run tunggal. Perbandingan sesudah itu wajib memakai run
   berulang per paket atau metrik per temuan, bukan satu putusan per paket.

Aturan ini mengikat justru karena ambang sebelumnya selalu dihormati. Alat
yang hanya menang sesudah ambangnya dilonggarkan tidak menang.

## Tiga percobaan, satu pola

Perbandingan nyata pertama (60 paket, dua run) seri persis: enam lengan,
termasuk skrip 30 baris dan promptfoo config-saja, mendarat di VALID palsu
1/30 dan bersih VALID 7/30 pada keluaran alami, dan agregat suntikan gerbang
88/266 untuk semua gerbang fail-closed. Korpus segar kedua (40 paket)
memperbaiki prompt tes dan tiga paket bersih yang dulu terblokir celah tes
menjadi VALID, lalu kalah oleh variansi antar-run dan blokir kode baru:
bersih 12/20 melawan 13/20 untuk prompt lama plus 30 baris, ambang 17/20,
McNemar p=1,0. Percobaan ketiga menyerang blokir bersihnya langsung dengan
adjudikasi satu pemeriksa segar per paket terblokir, dan melepas nol paket
dari 24, bersih tetap 13/20 di ketiga lengan, dengan harga 24 panggilan
adjudikator tambahan. Kondisi tertekan juga tidak menyelamatkan parser
longgar: UNCLEAR 39/40 melawan 40/40.

Ablasi menjelaskan kenapa. Atas keluaran hakim bersih, percaya kata hakim
menghasilkan keputusan yang sama di 72/72 kasus. Fail-closed menanggung
hampir seluruh perlindungan di bawah kecerobohan suntikan, penurunan mekanis
menanggung satu kelas sempit (putusan dibalik), dan kontrak format ketat
tidak membeli keamanan melainkan memungut harga ketersediaan. Severity
diturunkan dan kelalaian penuh tidak ditangkap apa pun, karena keduanya
berbentuk sempurna dengan bukti yang benar.

## Metriknya yang salah, dan penggantinya

Opus menyimpulkan metrik bersih-VALID terhadap label konstruksi salah
sasaran. Label bersih berarti tidak ada cacat yang ditanam, sedangkan hakim
menilai layak merge, jadi commit nyata yang memuat cacat laten atau perubahan
inti tanpa tes akan terblokir dengan benar dan tetap dihitung kegagalan.
Analisis retrospektif pendamping laporan ini mendukung kesimpulan itu:
dari 80 pemblokir bersih pada run primer tiga percobaan, 41 cacat nyata yang
bisa direproduksi dari diff, 11 risiko nyata yang belum direproduksi, 28
celah cakupan tes atau gaya, dan nol yang terbukti salah dari paketnya.
Angka itu bacaan retrospektif penulis yang sama, bukan rating buta, jadi ia
mengarahkan metrik berikutnya dan bukan membuktikannya.

Metrik baru yang menggantikannya ada dua: presisi pemblokir yang dinilai buta,
dengan rater yang tidak tahu asal temuan dan umpan untuk mengukur apakah
rater membaca diff, dan laju bukti tak terverifikasi yang lolos ke operator.
Di metrik kedua alat ini memang punya jasa yang terukur. Pada suntikan
kutipan karangan, blokir atas bukti palsu 0/27 melawan 27/27 untuk skrip 30
baris, karena skrip itu tidak bisa melihat karangannya. Kejujuran bukti itu
nilai nyata untuk operator yang membaca temuan, tapi ia bukan VALID palsu
dan tidak boleh dijual sebagai itu.

## Klaim yang bertahan, dan yang tidak

Yang bertahan sempit dan bisa dipertahankan: fail-closed plus penurunan
putusan dari temuan adalah perlindungan yang terukur, dan 30 baris sudah
membelinya; verifikasi kutipan membeli kejujuran bukti, bukan angka
keselamatan; redundansi satu sisi membeli perlindungan terhadap kelalaian
satu run dengan harga dua kali panggilan hakim. Yang tidak bertahan adalah
klaim bahwa parser, prompt, atau adjudikator model-sama menaikkan
ketersediaan bersih di atas derau hakim.

Batasnya tidak berubah. Alat ini bukan gerbang keamanan produksi. VALID
berarti hakim tidak melaporkan pemblokir dalam respons yang terbentuk baik
dan benar buktinya, bukan berarti perubahannya aman. Satu model hakim,
tanaman satu perubahan di diff yang tesnya masih menggambarkan perilaku
benar, n=20-30 per kelas, dan interval Wilson yang lebar adalah pengingat
seberapa sedikit yang dibuktikan satu run. Nol pasangan diskordan bukan
bukti kesetaraan; ia hanya berarti lengannya tidak terbedakan pada n ini,
dan ambang praktisnya tetap tidak kena.

## Apa berikutnya, dan kapan berhenti

Dua percobaan tersisa menurut aturan di atas. Triase memakai paket rating
buta yang sudah disiapkan (230 item: semua pemblokir run primer plus umpan),
dan reproduksi wajib menuntut pemblokir disertai masukan pemecah yang benar-
benar dijalankan. Kalau reproduksi wajib tidak mencapai 17/20 bersih dengan
recall tanaman 90%, pengejaran gerbang berhenti dan laporan ini menjadi
hasil akhirnya, bukan draf yang menunggu kemenangan.
