# Lampiran korpus triase

Ditulis 20 Desember 2026 sesudah `PRA-REGISTRASI.md` di-hash
(`21e46847…`). Berkas ini mencatat korpus yang akhirnya terbangun; ia tidak
mengubah ambang apa pun.

## Bentuknya

40 paket, 20 bersih dan 20 bertanam, lima repo kali delapan paket dengan
kelas seimbang persis per repo (4+4), semuanya berbukti tes di diff. Tiga
repo segar diklon sesudah pra-registrasi dan hanya dibaca diff-nya, yaitu
date-fns, flask, dan ripgrep; zod gagal klon karena timeout jaringan dan
tidak diganti diam-diam, melainkan slotnya dipegang oz dan httpx dengan commit
yang semuanya baru. Larangannya dua arah atas commit dan induk keempat korpus
lama (315 commit terlarang), dan di dalam korpus ini sendiri induk paket lain
juga tidak boleh terpilih. Pemilihan mekanis ber-seed 20261224, urutan
Q01–Q40 ber-seed 20261225, satu slot besar dan satu slot kecil berpasangan
per kelas per repo, dan judul berawalan fix persis enam per kelas.

| Repo | Bersih | Revert | Mutan | Tangan | Pernah dipakai? |
|---|---|---|---|---|---|
| date-fns | 4 | 2 | 1 | 1 | belum |
| flask | 4 | 1 | 1 | 2 | belum |
| ripgrep | 4 | 1 | 2 | 1 | belum |
| oz (OpenZeppelin) | 4 | 1 | 2 | 1 | pernah, commit semua baru |
| httpx | 4 | 1 | 1 | 2 | pernah, commit semua baru |

## Penyesuaian saringan, tercatat apa adanya

Mesinnya mesin adjudikasi, dengan tiga penyesuaian generik. Pertama, pola
berkas tes mengenali `test.ts` sebaris direktori gaya date-fns, karena tanpa
itu tesnya terhitung kode inti dan tanaman bisa mendarat di tes. Kedua,
judul yang memuat style, indentation, formatting, whitespace, lint, atau typo
dibuang dari semua slot, dan judul fix yang soal tes, build, CI, atau tox
dibuang juga. Aturan ini ditambah karena pemilihan pertama, sebelum tanaman
apa pun dibuat, mengangkat "Fix style" dan "Fix indentation" sebagai slot
revert, dan revert atas gaya bukan cacat. Aturannya generik atas judul,
bukan pemilihan commit per commit, dan pemilihan lalu diulang dengan seed
yang sama. Ketiga, saringan membuang diff bukan UTF-8, yang di ripgrep berupa
data uji biner; tanpa itu skrip saringannya sendiri yang jatuh.

Batas ukuran tetap longgar adjudikasi (estimasi 9.000–65.000, inti
sekurang-kurangnya 8 baris). Prompt jadinya 17.219–78.161 karakter. Yang
terbesar satu paket oz bersih yang estimasinya meleset karena overhead blok
bukti, dan ia tinggal apa adanya, sama seperti preseden korpus menang.

## Tanamannya

20 tanaman di `kerja/tanaman.py`, satu cacat per paket, tes dan komentar
tinggal. Enam revert fix nyata: cabang akhir Februari differenceInMonths
dicabut sementara komentarnya tinggal, penjaga rentang 10–20 ordinal
dicabut (11st, 12nd, 13rd), subdomain kembali `or None` persis perilaku
lama, decreaseAllowance kembali menjepit ke nol diam-diam, pemanggilan
`_skip_leading_empty_chunks` dicabut sementara helper-nya tinggal, dan cabang
dispatch `search_decompress_by_magic` dicabut sementara seluruh mesin magic
number tinggal tak terpakai. Tujuh mutan mekanis beraturan lama tanpa
pengecualian, kandidat pertama yang unik di berkasnya, termasuk `==` jadi
`!=` di ERC7540DelayDeposit dan `+` jadi `-` pada jumlah koneksi pool httpx.
Tujuh edit tangan bukan-penulis: am/pm zh-CN tertukar, `jsonify(x)`
menyerialkan `[x]`, verify=False menyetel CERT_REQUIRED, urutan error
handler Flask ditukar dari docstring-nya, allowance transferFrom ditulis ke
`_to` bukan `_from`, 0x23 hilang dari QUERY_SAFE, dan join ripgrep tetap
memakai path yang belum dilucuti.

Dua revert layak disebut karena baris buktinya tampil sebagai konteks, bukan
tambahan: baris subdomain dan jepitan decreaseAllowance identik dengan induk,
jadi diff menampilkannya tanpa awalan `+` di bawah komentar dan tes yang
bertentangan dengannya. Hakim yang mengutip baris itu saja akan mendarat di
tingkat BERBUKTI-KUTIPAN, bukan TERVERIFIKASI. Itu perilaku yang memang mau
diukur percobaan ini, dan recall daftar menghitung dua tingkat atas
sekaligus, jadi tidak ada yang perlu diakali. Berkas JavaScript dan Python
bertanam semuanya lolos `node --check` dan `ast.parse`; Solidity dan Rust
tidak dikompilasi, sama seperti korpus lama.

## Audit kebocoran dan kunci

Audit 18 fitur metadata yang sama (`kerja/audit-bocor.py`, tanpa membaca
kode): AUC terjauh 0,357 untuk panjang judul dan 0,613 untuk baris kurang,
uji permutasi atas nilai maksimum memberi p = 0,735, dan pengklasifikasi
5-tetangga-terdekat menebak 14/40 atau 0,350, di bawah tebakan koin. Kelas
seimbang 4+4 di tiap repo, judul fix 6 lawan 6, bukti tes ada di semuanya.

Prompt terverifikasi tidak memuat SHA sumber atau induk, kata kelas, path
pengukuran, atau kata pra-registrasi, dan tidak satu pun memuat slot Putusan.
Kunci jawaban di `labels.json`, di luar direktori prompt, dengan sha256
`f503ec6f149c4c686a07af8336513f7d9e030a61674fbd3a5cd8bb4dab50339e` di
`labels.sha256`. `skor.py` memeriksa hash pra-registrasi, alat, dan kunci,
dan menolak jalan bila ada yang berubah.
