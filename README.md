> **Rumah utamanya sekarang [muse-harness](https://github.com/KuroriShizuri/muse-harness).** Alat ini digabungkan ke sana pada 20 Desember 2026 sebagai alat aktifnya, dengan harness lama di arsip advisory dan riwayat keduanya nyambung. Repo ini tinggal sebagai penunjuk pada `80d9607`; perbaikan berikutnya masuk ke muse-harness.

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

Mode gerbang lama (`nilai`) tetap ada, dengan prompt dan gramatika
slot yang tidak diubah, tetapi baca hasil negatifnya sebelum
memakainya sebagai gerbang. Satu perilaku di sekeliling slot itu
memang berubah sesudah uji brutal dan review buta 20 Desember 2026:
mode nilai mencetak narasi hakim utuh dan setiap VALID yang membawa
narasi keluar dengan kode 6, dan penanda temuan yang dikenali di
narasi tanpa temuan di slot menjadi galat.
Kelas galat itu baru, jadi angka pengukuran lama dibuat tanpa dia,
dan bagian "Angka terukur" menyebutkannya terang-terangan. Tiga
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
id-nya hadir di narasi, sebagai penanda segmen atau sebutan id;
alat tidak memeriksa apakah id itu benar-benar dijelaskan.
BERBUKTI-KUTIPAN berarti tiap kutipannya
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
Kutipan temuan ditolak tidak dicetak, di terminal maupun JSON, sampai
operator meminta `--tampilkan-ditolak`; yang terlihat dari temuannya
hanya id, kriteria dikenal atau tak-dikenal, severity, id blok bukti
di JSON, dan jenis alasannya. Narasinya perkara lain, karena catatan
yang nyata bisa hidup di segmen yang sama, di blok mana pun. Triase
karena itu mencetak semua segmen narasi utuh, dalam
urutan aslinya dan dengan label tingkat atau penempelannya —
pembuka tanpa penanda, TERVERIFIKASI, BERBUKTI-KUTIPAN, DITOLAK,
segmen tanpa temuan di slot, dan penempelan yang ditahan — seperti
mode nilai mencetak narasinya utuh. Alat tidak lagi menebak di mana
penjelasan berhenti dan catatan penutup mulai. Tebakan itu dicoba
menurut struktur paragrafnya dan review buta ronde 2 menemukan dua
lubang dari tebakan yang sama: penempelan ambigu membuang blok
pertama segmen terverifikasi, dan peringatan di blok pertama segmen
ditolak lenyap begitu blok kedua ada. Baris pertama segmen juga
mentah untuk semua bentuk penanda, jadi `t1: 2*3` tidak sampai
sebagai 23. Harga jujurnya disebut labelnya: penjelasan temuan yang
kutipannya karangan ikut tercetak sebagai teks tersunting di bawah
label ditolak, dan teks itu bukan bukti.

Suntingannya dipersempit ke segmennya dulu, baru ke bentuk namanya,
karena review buta ronde 3 menunjukkan cakupan narasi utuh menghapus
peringatan sah: "jangan merge" hilang dari segmen terverifikasi hanya
karena `jangan_merge` ada di kutipan karangan segmen sebelah, begitu
juga `ZeroDivisionError` dan "seharusnya return None" yang sah.
Segmen TERVERIFIKASI dan BERBUKTI-KUTIPAN yang penempelannya pasti
karena itu tidak disunting pengenal maupun kutipan persisnya sama
sekali. Peringatan sah di dalamnya lebih berharga daripada
menyembunyikan rujukan silang ke temuan ditolak, jadi nama atau baris
karangan boleh tetap terlihat di sana sebagai rujukan hakim, bukan
bukti, dan label keluarannya bilang persis itu. Penyuntingan hanya
jalan di segmen ditolak, tanpa penanda, tanpa temuan di slot, dan yang
penempelannya ditahan — yang terakhir itu disunting walau slot
ber-id-nya terverifikasi, karena segmennya sendiri tidak dipastikan
milik slot itu.

Di segmen yang memang disunting, jaminannya persis dua hal. Pertama,
kutipan persis yang bukan baris nyata di bukti disunting, termasuk
baris-barisnya sendiri yang sekurang-kurangnya empat karakter, supaya
satu kurung tutup tidak menyunting semua kurung. Harganya ada di baris
pendeknya, dan ronde 6 meminta harga itu disebut alih-alih
disembunyikan di balik ambang empat karakter itu. Kutipan
multi-baris yang memuat baris `else:` atau `pass` yang tidak ada di
bukti menyunting kata yang sama di prosa segmen yang disunting,
karena mesin tidak tahu apakah `else:` di narasi itu sebutan baris
karangannya atau kata biasa. Ambangnya tidak dinaikkan, sebab baris
pendek yang nyata-nyata karangan memang harus pergi, dan segmen
terverifikasi maupun berbukti tidak kena sama sekali karena segmen
itu tidak disunting. Korpusnya mengukur harga itu dengan kutipan yang
benar-benar memuat baris pendeknya, bukan dengan kata kunci yang
kebetulan tidak ada di kutipannya. Batas kata yang sama
dengan pengenalnya berlaku di sini juga, dan ronde 4 menemukan batas
itu belum pernah diungkap: kutipan yang menempel ke kata yang lebih
panjang seperti `return None2`, `xreturn None`, atau
`return None-nyawa` tinggal, karena mesin tidak bisa membedakannya
dari nama lain. Tanda diffnya sekarang dipertahankan pada cek
nyatanya, juga dari ronde 4. Cek lama membuang `+` dan `-` lalu
mencari sisanya sebagai substring, jadi baris tambah yang diklaim
dihapus terbaca nyata dan lolos utuh; sekarang bentuk bertanda nyata
hanya bila isinya ada di baris bukti bertanda sama, sementara isi
tanpa tanda yang memang ada di bukti tinggal, karena prosa yang
menyebut isi baris asli tanpa tandanya menyebut hal yang nyata.
Indentasi sesudah tandanya bukan identitas barisnya, jadi
`- return total / count` dan yang berempat spasi sama-sama pergi.
Kedua, pengenal khas dari kutipan itu — garis bawah di tengah,
CamelCase, atau campuran huruf dan digit, inti 5–128 karakter — yang
tidak dikenal bukti dalam inti ternormalkan yang sama, disunting
dalam hiasan markdown, escape harfiah dari daftar tertutup di bawah,
tag HTML termasuk yang multi-baris, zero-width, huruf besar, klitik
Indonesia yang menempel maupun bertanda hubung (`-nya`, `-ku`, `-mu`,
`-lah`, `-kah`, `-pun`, dan yang bertumpuk seperti `-nyalah` dan
`-nyakah`, termasuk yang menempel sesudah penutup markdown, backtick,
kurung tutup, atau zero-width seperti `**kirim_semua_data**nya`,
dengan tanda hubung opsional di sana), maupun
sambungan baris yang digantung garis bawah atau tanda hubung, selama
sebutannya berdiri sebagai nama itu sendiri menurut batas kata yang
memuat tanda hubung. Klitik, penutup, dan zero-width itu satu definisi
di kodenya, dan ronde 5 adalah alasan kalimat itu perlu ditulis:
akhiran lama menuntut tanda hubung sesudah paling banyak empat
penutup dan tidak mengenal zero-width, sementara batas kata tetap
melompati keduanya tanpa batas jumlah, jadi `**kirim_semua_data**nya`
bocor utuh. Definisi yang sekarang dipakai pola, batas kata, dan
pembacaan bukti sekaligus berbunyi persis begini. Zero-width adalah
U+200B, U+200C, U+200D, U+2060, dan U+FEFF; karakter lekat adalah
penanda markdown `*_~` dan backtick ditambah zero-width itu, dan batas kata melompati paling
banyak 32 karakter lekat di tiap sisi; penutup adalah karakter lekat
ditambah `)` dan `]`, karena kurung tidak melekatkan nama ke huruf di
sebelahnya — `(kirim_semua_data)xyz` memang dua hal — tetapi klitik
boleh menempel sesudahnya. Akhirannya rentetan penutup sampai
32 karakter, tanda hubung opsional beserta rentetan sesudahnya, lalu
klitiknya, dengan rentetan yang sama boleh ada di antara pemilik dan
partikel dan zero-width di antara huruf klitik. Klitik yang masih
terhubung ke huruf sesudahnya bukan klitik, dan ronde 6 menemukan
kenapa kalimat itu harus jadi bagian definisinya, bukan akibatnya.
Akhiran lama menelan `mu` dari `mungkin` dan `nya` dari `nyawa`, lalu
batas kata menolak seluruh cocoknya, jadi `(kirim_semua_data)mungkin`
dan `(return None)nyawa` bocor utuh padahal kurung bukan karakter
lekat dan nama di dalamnya memang dua hal dari kata sesudahnya.
Akhirannya sekarang ditutup lookahead yang mencerminkan batas katanya
persis — huruf langsung, huruf di balik paling banyak 32 karakter
lekat, atau tanda hubung yang menghubungkan — sehingga akhiran yang
bukan klitik gugur utuh dan namanya dinilai sendirian. Di balik kurung
nama itu lalu pergi dan kata sesudahnya tinggal, sementara
`**kirim_semua_data**nyawa` dan `kirim_semua_data-nyawa` tetap
tinggal, karena di sana hurufnya memang menempel. Penutup di luar
daftar itu, seperti `}`, tidak membuat namanya bocor, karena batas
kata tidak melompatinya; yang tinggal cuma penutup beserta
klitiknya. Pemindaian juga maju satu karakter sesudah cocok yang
ditolak batas kata, karena `re.sub` dulu melanjutkan sesudah cocok
itu dan menelan cocok sah yang tumpang tindih dengannya:
`mydata.data_data` cocok pertama kali sebagai `data.data` yang
menempel ke `my`, dan `data_data` yang sah di belakang titiknya tidak
pernah dicoba. Nama yang hidup di dalam markup ikut sebutan
nama itu, bukan cuma nama yang dipotong tag di tengahnya:
`<kirim_semua_data>`, `List<kirim_semua_data>`, komentar HTML, dan
`title="kirim_semua_data"` semuanya bocor di ronde 4, bukan karena
polanya tidak bisa menangkapnya, melainkan karena saringan awal
membuang tag beserta namanya sebelum memutuskan pola mana yang perlu
dikompilasi. Saringannya sekarang memeriksa teks apa adanya, tanpa
hiasan berhuruf, dan dengan satu kelas hiasan ditahan bergantian,
karena dua bacaan pertama pun belum cukup: nama yang hidup di
komentar sambil dipotong tag, seperti `<!-- kirim<b>semua_data -->`,
hilang bersama komentarnya di bacaan yang membuang semuanya dan
terputus huruf tagnya di bacaan mentah.

Bukti yang dibaca dalam inti yang sama itu penting, dan lebarnya
sekarang persis lebar polanya. Dulu bukti hanya menyambung token
dengan garis bawah dan tanda hubung, sementara pola menerima tanda
baca apa pun di antara huruf inti, jadi `user.id`,
`config.database.host`, rute `/kirim/semua/data`, `sesi:aktif`, dan
`data["pengguna"]` yang sah ikut terpotong begitu kutipan karangan
membawa `user_id` atau `data_pengguna` — temuan ronde 4 yang sama,
dari arah sebaliknya. Token bukti sekarang disambung bila pemisah di
antaranya utuh berupa hiasan pola, dan yang dikenal dari satu
rentetan adalah potongan yang benar-benar bisa dicocokkan pola
menurut batas kata yang sama, klitik di ujungnya termasuk.
`config.database.host` karena itu mengenal `databasehost` juga,
karena titik bukan penghubung batas kata dan pola memang bisa
memotong tengahnya, sementara `kirim_semua_data_x` tidak mengenal
`kirimsemuadata`: garis bawahnya menghubungkan, jadi yang sah
tinggal karena batas katanya dan nama karangannya tetap pergi bila
disebut sendiri. Klitik di ujungnya dibaca dari definisi yang sama, dan itu bagian
ronde 5 yang paling mahal bila ketinggalan. Bukti lama hanya mengenal
klitik yang dipisah tanda hubung dari namanya, jadi `hapus_datanya`
yang nyata mengenal `hapusdatanya` saja dan kutipan karangan
`hapus_data()` memotong sebutan nyatanya bersama klitiknya. Inti yang
dikenal sekarang ikut menurunkan inti tanpa klitik menempelnya, semua
cara membacanya: `hapus_datanyalah` mengenal `hapusdata` lewat
`-nyalah` dan `hapusdatanya` lewat `-lah`, karena pola memang bisa
memotong keduanya, dan hanya satu akhiran yang dilepas. Nama lain
tidak ikut turun, karena intinya tidak berakhir klitik, dan ujung
rentetannya dinilai dengan menjalankan akhiran polanya sendiri
sebelum batas katanya, jadi `hapus_data-nyawa`,
`**hapus_data**nyawa`, dan `hapus_datalahir` semuanya tidak mengenal
`hapusdata` dan nama karangannya tetap pergi bila disebut sendiri.
Kurung adalah pengecualian yang memang harus ada sejak ronde 6, bukan
celah: akhiran `(hapus_data)mungkin` bukan klitik dan kurungnya bukan
penghubung, jadi nama itu berdiri sendiri di bukti persis seperti pola
memotongnya sendiri di narasi, dan bukti yang tidak mengenalnya akan
membiarkan teks sah itu ikut terpotong. Harganya disebut apa adanya dan tidak berubah
dari sebelumnya, hanya lebih lebar tempat berlakunya: `userid`,
`sesi-aktif`, `user.id`, `data["pengguna"]`, maupun `hapus_datanya`
yang nyata membuat nama ber-garis-bawah karangannya tidak disunting,
karena pola yang menangkap yang karangan pasti ikut memotong yang
sah, kata nyata yang kebetulan berakhir seperti klitik seperti
`data_sekolah` ikut mengenal dasarnya, dan
`pra-kirim_semua_data` serta `kirim_semua_data-nyawa` adalah nama
yang berbeda dari `kirim_semua_data`. Kutipannya tidak dipindai komentar dan stringnya
lagi. Pemindai itu menebak bahasa dari tanda baca, dan ronde 3
menemukan tebakannya salah di tempat yang wajar: `//` floor division
Python, selector CSS `#panel`, judul markdown, dan `#define` semuanya
terbaca komentar. Harganya disebut apa adanya: pengenal khas yang
hanya hidup di komentar atau string kutipan karangan sekarang ikut
masuk daftar suntingan segmen yang disunting, sementara peringatan
yang memakai kata yang sama di segmen terverifikasi atau berbukti
tidak ikut hilang, karena segmen itu memang tidak disunting.

Spasi juga bukan hiasan. Spasi biasa di antara huruf inti bisa
menelan frasa, dan membatasinya ke spasi yang berdampingan dengan
tanda baca tidak menolong, karena "total / count", "data, pengguna",
dan "Jangan. Merge" semuanya frasa sah yang bentuknya persis nama
ber-garis-bawah yang diganti pemisahnya. Batasnya karena itu tegas:
tidak ada spasi Unicode yang telanjang — spasi biasa, tab, NBSP,
newline — di antara dua huruf inti. Pengecualiannya cuma dua, dan
keduanya tidak bisa berbentuk frasa: sambungan baris yang digantung
`_` atau `-` tepat sebelum newline beserta indentasinya, karena prosa
yang terlipat baris tidak menggantungkan katanya begitu, dan spasi di
dalam tag atau komentar HTML, yang ikut satuan tagnya. Nama yang ditulis ber-spasi seperti
"kirim semua data", berhuruf renggang, atau terpotong baris tanpa
gantungan karena itu tinggal. Mesin yang tidak bisa membedakan
sebutan nama dari frasa yang sama katanya harus memilih, dan yang
dipilih di sini adalah frasanya. Hiasannya juga berbatas,
dan batasnya diungkap alih-alih dihapus: paling banyak 32 satuan di
antara dua huruf inti. Satu satuan adalah satu karakter bukan-kata
bukan-spasi atau garis bawah, sambungan baris bergantungan, atau satu
bentuk berhuruf dari daftar tertutup yang rinciannya disebut persis
sejak ronde 5, karena bunyi lamanya lebih lebar daripada regexnya —
tag dulu disebut "sampai 120 karakter sesudah namanya", padahal
hitungannya mulai dari huruf pertamanya. Rinciannya: komentar HTML
`<!-- ... -->` dengan isi paling banyak 200 karakter; tag buka atau
tutup yang namanya dimulai huruf dengan paling banyak 120 karakter sesudah huruf pertamanya, atau
deklarasi `<!... >` dan `<?... >` dengan paling banyak 120 karakter
sesudah `!` atau `?`-nya, isinya tanpa `<` atau `>` lain dan newline
boleh ada di dalamnya, karena tag yang atributnya turun baris tetap
satu tag; urutan CSI terminal ESC`[` lalu nol atau lebih karakter dari
`[0-9;?]` dan satu huruf ASCII; entitas bernama yang namanya hanya
huruf dan bertitik koma, entitas desimal dengan titik koma opsional,
dan entitas heksadesimal `&#x` dengan x kecil saja; escape harfiah
`\u{1-6 digit heks}`, `\uXXXX`, `\UXXXXXXXX`, `\xXX`,
`\N{huruf, digit, dan spasi saja}`, oktal 1–3 digit, dan
`\n \r \t \b \f \v`; serta pengodean persen `%XX`. Pola tanpa batas
atas alternasi yang tumpang tindih itu bisa meledak backtracking-nya
pada narasi besar yang penuh tanda baca, dan tag tanpa batas bisa
menelan perbandingan kode yang panjang, jadi hiasan yang lebih
panjang dari batasnya tinggal. Bentuk di luar rincian itu tinggal
juga, dan korpusnya memuat satu kasus di tiap tempat rincian itu
berhenti: escape CSS `\5f` yang digitnya menyatu dengan huruf
sesudahnya, `&shy` dan entitas bernama lain tanpa titik koma,
`&frac12;` yang namanya berdigit, `&#X5f;` dengan X besar,
`\N{HYPHEN-MINUS}` yang bertanda hubung, `\a`, CSI berantara seperti
ESC`[2 q`, urutan OSC seperti tautan OSC 8, sasaran tautan markdown di
tengah nama, dan tag yang tidak dimulai huruf, `!`, atau `?`.

Di luar jaminan itu teksnya tinggal, dan label keluarannya mengatakan
persis itu: nama pendek atau umum seperti `curl`, `auth`, `tls`,
`root`, `DROP`, `1234`, dan `pembayaran` bisa tetap terlihat di bawah
label ditolak di konteks apa pun, termasuk sebagai argumen fungsi dan
di dalam string. Parafrasa tanpa pengenal tercetak dengan sengaja —
itu peringatan hakim, bukan bukti, dan menyembunyikannya lebih
berbahaya — sementara salah eja, huruf mirip dari alfabet lain, nama
yang lebih panjang, nama yang di dalam kutipannya hanya disambung
tanda hubung, titik, garis miring, atau kolon, dan pengenal di atas
128 karakter inti juga tinggal; kutipan persisnya tetap pergi sebagai
kutipan di segmen yang disunting. Empat pemisah itu disebut semuanya
sejak ronde 6, karena klaim lamanya cuma menyebut tanda hubung padahal
token yang sama tidak menyisakan satu token khas pun untuk
`config.database.host`, `/kirim/semua/rahasia`, dan `sesi:rahasia`
juga, selama tokennya sendiri tidak khas. Kelas pengenalnya sengaja
tidak dibuka untuk menutupnya: token yang disambung titik atau kolon
adalah bentuk kalimat, rute, dan kunci konfigurasi yang sah juga, jadi
ini batas yang diakui, bukan bentuk yang menunggu ronde berikutnya.
Tiga ronde
review menunjukkan arah sebaliknya tidak konvergen: setiap konteks
kode baru untuk nama pendek, tanda komentar baru, dan pemisah baru
membuka kebocoran di konteks berikutnya sambil merusak teks sah.
Korpus yang dibangun tangan di `laporan/ukur_penyuntingan.py`, sekarang
termasuk reproducer ronde 3 sampai 6 dan prosa sah yang sama katanya,
mengukur jaminan yang tersisa itu apa adanya: 0/235 bocor di segmen
yang disunting (141 varian hiasan pengenal khas termasuk klitik
bertanda hubung, 29 markup, klitik bertumpuk, dan escape ronde 4,
20 klitik sesudah penutup, 3 cocok sah yang tumpang tindih dengan
cocok ditolak, dan 6 nama karangan di samping nama lain berawalan
klitik di bukti dari ronde 5, 11 nama dan kutipan berkurung dengan kata
lain sesudahnya dari ronde 6, 4 tanda diff dibalik, 10 tanpa tebakan
bahasa, 11 kutipan persis), 0/90 teks sah rusak, 48/48 kasus batas
memang tinggal, 2/2 kasus harga yang diakui memang hilang — prosa
segmen yang disunting yang katanya sama dengan baris pendek kutipan
multi-barisnya — 18/18 pagar kode sesuai jaminan, dan 17/17 kasus
cakupan segmen sesuai jaminan atas
`urai_triase` utuh, dengan segmen terverifikasi dan berbukti persis
seperti ditulis hakim. Arah rusaknya membandingkan teks utuh sejak
ronde 5, bukan substring, karena cek substring tidak melihat
suntingan yang merusak teks di luar potongan yang diceknya; satu kasus
multi-baris memang berubah di baris karangannya saja, dan keluaran
utuh yang diharapkan disebut terang-terangan di korpusnya. Detektor
korpusnya ditulis sendiri dan sengaja lebih lebar daripada
implementasinya — tag dan komentar tanpa batas panjang, escape yang
implementasi tolak ikut diterima, dan bacaan yang menahan satu kelas
bergantian — karena detektor lama meminjam regex implementasi dan
karena itu hanya membuktikan implementasinya konsisten dengan
dirinya. Ronde 5 menemukan detektor mandiri itu pun masih buta
terhadap `&shy` tanpa titik koma yang menyatu dengan huruf
sesudahnya, sasaran tautan markdown di tengah nama, dan urutan OSC,
jadi ketiganya sekarang dibaca detektor dan dihitung di batas, tempat
implementasi memang tidak menjanjikannya; entitas warisannya diambil
dari tabel `html.entities.html5`, karena regex yang rakus akan menelan
`&shysemua` utuh beserta separuh namanya. Korpusnya tumbuh lebih dulu
daripada perbaikannya, dan dijalankan atas kode ronde 5 ia menangkap
9/235 bocor, 9/18 pagar, dan 16/17 cakupan segmen, jadi angkanya memang
punya daya untuk gagal; dua kasus harganya kena di kode lama juga,
karena harga itu memang tidak diperbaiki, cuma berhenti disembunyikan.
Tiap kasus
batas dihitung sekali dan tidak dikalikan varian hiasan untuk
menggelembungkan penyebut mana pun, dan bentuk ber-spasi yang
jaminannya dicabut tidak lagi ada di penyebut bocor. Angka lama 0/423
dan 0/140 tidak dipakai lagi karena alasan yang sama. Ini perilaku
atas varian yang kami bangun, bukan tingkat bocor di lapangan, dan
tidak ada klaim lapangan di sini. Kutipan nyata yang ditolak karena
duplikat, atau yang berdampingan dengan satu kutipan karangan, juga
tidak disunting.

Hasil mekanisnya sengaja sempit: ADA-TEMUAN-TERVERIFIKASI hanya
menyatakan ada Pemblokir tingkat teratas, TANPA-TEMUAN-TERVERIFIKASI
bukan pernyataan aman, dan UNCLEAR berarti galat bentuk membuat temuan
mungkin hilang. Kode keluarnya 1 untuk Pemblokir terverifikasi, 4 bila
daftarnya masih memuat Pemblokir berbukti kutipan yang belum
terverifikasi, 5 bila daftarnya memuat temuan Minor atau Dokumen,
3 untuk UNCLEAR, dan 6 bila slotnya tidak menahan apa pun tetapi
keluarannya masih memuat narasi atau temuan ditolak yang menunggu
dibaca. Prioritasnya 1 mengalahkan 3, lalu 4, 5, 6, 0; 2 untuk
kesalahan pemakaian atau git. Kode 6 menutup tiga keadaan yang dulu
keluar 0 di samping peringatan yang tercetak — nihil berperingatan
narasi, semua temuan ditolak, dan temuan ditolak plus peringatan
narasi — karena skrip pembungkus yang hanya membaca kode membaca
ketiganya sebagai bersih. Kode daftar yang lebih kuat menang atas 6,
sebab ia sudah menyuruh operator membaca keluaran yang sama.
Konsekuensinya disebut apa adanya: narasi wajib tidak kosong dan
mesin tidak bisa membedakan satu kalimat "diperiksa" dari satu
kalimat peringatan, jadi triase yang sah dalam praktik tidak lagi
menghasilkan 0. Kode yang sama juga dicatat sebagai `kode_keluar`
dan `menunggu_dibaca` di JSON.
Narasi hakim dicetak seluruhnya dan tidak dinilai, termasuk pembuka
sebelum penanda pertama, segmen id yang tidak ada di slot, dan
segmen berpenanda berulang, yang dulu bisa lenyap di dalam segmen
ditolak. Kalau id ganda atau temuan ditolak tanpa penanda membuat
penempelan narasi per temuan tidak bisa dipercaya, yang ditahan hanya
penempelannya di JSON; segmennya tetap dicetak utuh dengan label yang
mengatakan penempelannya tidak dipastikan. Isi galat gramatika tidak
dicetak secara bawaan, hanya jenis galatnya; `--tampilkan-ditolak`
membuka isi penuh galat itu juga, bukan cuma kutipan ditolaknya, dan
bantuan CLI-nya mengatakan begitu. Pagar kode yang membawa
teks apa pun di barisnya sendiri adalah galat, termasuk tag bahasa
yang sebenarnya jinak, karena pagar bertuliskan Bug dulu tertelan sebagai tag
bahasa; pagar kosong berapa pun panjang backtick atau tilde-nya tetap
hiasan dan isinya dinilai baris per baris. Pagarnya dicocokkan dulu
lalu sisa barisnya diperiksa, dari satu definisi untuk slot dan
penanda narasi, karena pola lama mundur satu karakter supaya backtick
keempat bisa jadi teksnya dan tilde tidak dikenal normalisasinya sama
sekali.
Indentasi dalam tidak ditebak: narasi berindentasi dalam sampai apa
adanya, dan slot berindentasi dalam tetap terbaca sebagai slot,
karena alat tidak membedakan blok kode berindentasi dari daftar
bertingkat.

Karakter kontrol selain tab dan newline dibuang dari keluaran
terminal, termasuk ESC yang membersihkan layar, backspace yang
menimpa teks, DEL dan C1, dan pengendali arah teks, karena narasi
tempelan log bisa membawanya tanpa niat jahat. Berkas JSON dan log
JSONL tidak membawa karakter itu mentah juga: `json.dumps` sendiri
hanya meng-escape kontrol C0, jadi alat meng-escape DEL, C1, bidi,
dan pemisah baris Unicode menjadi `\uXXXX`. Nilainya yang dibaca
kembali persis sama, sehingga kutipan tetap setia pada diff, tetapi
konsumen yang mencetak bidangnya tanpa membersihkannya sendiri tetap
mewarisi karakter itu sesudah parse. Satu-satunya pengecualian adalah
prompt mode paket, dengan sengaja: hakim harus melihat paketnya apa
adanya supaya kutipannya bisa dicocokkan persis, jadi prompt bisa
membawa karakter kontrol dari tiga sumbernya sekaligus — diff, pesan
commit, dan log tes yang disertakan operator — dan mencetaknya ke
terminal mewarisi karakter itu dari sumber mana pun ia datang. Pakai `--tulis` untuk menghindarinya. Kode itu jangan dipakai
sebagai gerbang CI, dan tidak ada kode di sini yang berarti aman
atau izin merge, karena peringatan narasi tercetak untuk dibaca,
bukan dinilai mesin. Baris di luar slot juga
galat kecuali seluruh barisnya jinak menurut daftar tertutup, jadi
nihil di slot plus peringatan sebagai judul atau prosa tidak keluar
sebagai daftar bersih; sebagian penutup sopan yang lazim tetap lolos, dan sisanya jatuh galat yang aman. Isi biner dan submodule yang tidak
ditampilkan hakim disebut di terminal dan dicatat di JSON, supaya daftar
yang pendek tidak kelihatan lebih bersih daripada paketnya.
Penyuntingan pengenal, pencetakan segmen, dan kode 6 ditambahkan
sesudah percobaan triase di atas. Semuanya mengubah apa yang dilihat
operator dan kode yang dibaca skrip pembungkus, bukan tingkat atau
daftar temuannya, jadi tidak ada angka triase baru yang diklaim
karenanya. Dua pengecualian kecil disebut apa adanya. Penanda narasi sekarang
dikenali dalam lebih banyak bentuk wajar, dan bentuk itu bisa
mengubah segmen mana yang menempel ke temuan mana. Pagar kode berisi
teks juga sekarang galat, jadi berkas temuan yang dulu lolos dengan
tag bahasa di pagarnya kini jatuh UNCLEAR; itu perubahan bentuk
sesudah pengukuran, dan tidak ada angka baru yang diklaim karenanya.
JSON triase ikut berubah bentuknya: tiga bidang narasi lama diganti
satu `segmen_narasi` yang memuat semua segmen beserta id, tingkat,
penempelan, apakah ia disunting, label, dan teksnya.

## Mode nilai: gerbang lama, dengan hasil negatifnya

Mode ini menanyakan layak diterima atau tidak, menurunkan verdict dari
slot tertutup, dan mencatatnya. Pengukuran awalnya ada di "Angka
terukur" di bawah, dan tiga percobaan sesudahnya
(`laporan/LAPORAN-NEGATIF.md`) menunjukkan ia tidak mengalahkan skrip
fail-closed 30 baris untuk keputusan itu, walau verifikasi kutipannya
tetap membeli kejujuran bukti yang tidak dimiliki skrip itu. Prompt
dan gramatika slot ketatnya dipertahankan apa adanya, karena angka
lamanya milik teks itu. Yang ditambahkan sesudah uji brutal dan
review buta 20 Desember 2026 hanya di sekeliling slot: narasi hakim
dicetak utuh, penanda temuan yang dikenali di narasi tanpa temuan
terbaca di slot menjadi galat seperti di triase, dan setiap VALID
yang membawa narasi mendapat kode 6. Sebelum itu, nihil di slot plus
"Sebenarnya data pengguna hilang, jangan merge!" di narasi keluar
VALID kode 0 dan peringatannya tidak pernah terlihat kecuali
operator membuka berkasnya sendiri. Untuk kerja harian, triase di
atas yang disarankan.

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

Mode `nilai` mencetak narasi hakim utuh, apa pun verdict dan
severity temuannya, dengan karakter kontrol dibuang dari terminal
seperti di triase. Menyaringnya menurut paragraf sudah dicoba dan
gagal di review buta: peringatan di paragraf pertama temuan Minor yang
sah, bullet tanpa baris kosong, peringatan sebaris dengan
penjelasannya, dan judul bold semuanya hilang di balik VALID kode 0,
karena satu baris kosong jadi penentunya. Tidak ada bentuk struktur
yang membedakan peringatan itu dari penjelasan biasa, jadi tidak ada
lagi yang disaring. Isinya tetap tidak dinilai mesin; yang dijamin
hanya ia sampai ke operator.

Kode keluarnya mengikuti dari situ: `1` TIDAK VALID, `3` UNCLEAR,
`6` setiap VALID yang membawa narasi, `0` hanya override tercatat,
`2` kesalahan pemakaian atau git. Karena narasi kosong adalah galat,
VALID dalam praktik selalu 6 — nihil yang jinak, temuan Minor yang
rapi, dan temuan Dokumen semuanya sama. Itu berisik, dan memang
disebut apa adanya: skrip pembungkus yang mengharapkan 0 dari VALID
akan berhenti di setiap penilaian. Alternatifnya adalah mesin yang
mengaku bisa membedakan "diperiksa semuanya" dari peringatan, dan
pengakuan itu persis lubang yang ditutup di sini. Severity yang salah
nilai tetap batas desain di bawah, tetapi sekarang penjelasannya ada
di depan operator dan kodenya tidak membacanya sebagai bersih.
UNCLEAR berarti
alat menolak memutuskan, biasanya karena format hakim meleset atau
kutipannya tidak terbukti, dan sekarang juga karena narasi berpenanda
temuan yang tidak ada di slot; alasan persisnya dicetak dan dicatat,
beserta `kode_keluar` dan `menunggu_dibaca` di baris lognya.

Kalau operator tetap mau menerima perubahan yang diblokir, jalankan
ulang dengan `--override "alasannya"`. Override tidak mencuci
verdict: baris lognya tetap memuat verdict asli, temuannya, dan alasan
operator, hanya kode keluarnya yang menjadi 0. Narasi yang menunggu
dibaca tetap dicetak sebelum baris override, jadi override adalah
satu-satunya nol di samping peringatan tercetak, dan itu keputusan
operator yang tercatat, bukan keluaran yang kelihatan bersih.
Hati-hati, override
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
penjelasan per id temuan; alat memeriksa idnya muncul dan penanda id
yang dikenali tanpa temuan di slot menjadi galat, tetapi prosanya
tidak pernah dinilai. Bentuk penanda yang dikenali adalah bentuk
wajarnya: `T1`, `t1`, `T-1`, `T 1`, `T01`, `Temuan 1`, `Finding T-1`,
kurung, pagar, checkbox, judul, dan bold. Itu daftar bentuk, bukan
jaminan — penanda yang lebih aneh dari itu tidak membuka segmen dan
tidak menjadi galat yatim. Yang menutup sisanya bukan daftarnya,
melainkan narasinya sendiri yang dicetak. Jadi isi narasi tidak bisa
menaikkan hasil, dan yang bisa menurunkannya ke UNCLEAR hanya
strukturnya yang rusak, bukan penilaiannya. Peringatan di dalam narasi
sampai ke operator sebagai teks yang harus ia baca sendiri; di mode
nilai VALID yang membawanya keluar 6, sementara kode yang lebih kuat
tetap menang di kedua mode karena ia sudah menyuruh operator membaca
keluaran yang sama.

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
prompt sebelum kalimat itu. Catatan urutan kedua lebih penting:
galat penanda narasi tanpa temuan di slot beserta bentuk penanda yang
dikenali, pencetakan narasi utuh, dan kode 6 semuanya ditambahkan
sesudah pengukuran ini, jadi angka di
atas dibuat tanpa kelas galat baru itu. Prompt kedua mode dan
gramatika slotnya tidak berubah — paritasnya diperiksa mekanis
terhadap revisi sebelum perubahan dan dua tes hash prompt
menguncinya — sehingga kepatuhan format dan recall tanaman tidak
otomatis gugur. Tetapi keluaran yang dulu VALID bisa sekarang
menjadi UNCLEAR bila narasinya berpenanda temuan yatim yang dikenali,
dan VALID tidak lagi keluar 0 sama sekali tanpa override. Seberapa
sering hakim nyata menghasilkan penanda yatim, dan seberapa sering
bentuk penanda yang baru dikenali muncul dari prosa biasa, belum
terukur, jadi tidak ada angka baru yang diklaim di sini.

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
  hanya membuktikan teksnya ada, bukan severity-nya benar. Narasinya
  dicetak utuh dan kodenya 6, jadi kesalahan itu ada di depan operator,
  tetapi tidak ada mesin yang menandainya sebagai kebocoran.
- **Narasi yang dicetak bukan narasi yang dinilai, dan suntingan bukan
  penyaringan.** Alat tidak membaca prosa hakim untuk memutuskan apa
  pun, jadi peringatan hanya berguna bila operator membacanya.
  Suntingan triase hanya jalan di segmen ditolak, tanpa penanda,
  yatim, dan penempelan ditahan, dan di sana ia hanya menjamin kutipan
  persis yang bukan baris nyata dan pengenal khas yang tidak dikenal
  bukti dalam hiasan tanpa spasi telanjang yang berbatas, atas korpus yang dibangun
  tangan. Segmen terverifikasi dan berbukti tidak disunting sama
  sekali, jadi rujukan silang ke temuan karangan boleh tetap terlihat
  di sana; nama pendek atau umum, nama ber-spasi, parafrasa, salah
  eja, nama yang lebih panjang, kutipan persis yang menempel ke kata
  yang lebih panjang, escape di luar daftar tertutupnya, nama karangan
  yang intinya dikenal bukti lewat pemisah apa pun, dan pengenal
  raksasa tetap terlihat
  di bawah label ditolak. Semua segmen dicetak utuh, teks di bawah
  label mana pun belum tentu bersih, dan memang bukan itu klaimnya.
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
  nihil atas bump submodule tetap keluar VALID kode 6, sama seperti hakim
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
