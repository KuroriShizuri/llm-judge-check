#!/usr/bin/env python3
"""Reproducer EGM ronde 3, jadi tes permanen.

Ronde ini menemukan suntingan bocor dan merusak sekaligus lagi, dan
perbaikannya kali ini bukan bentuk baru melainkan cakupan yang lebih
kecil. Klitik bertanda hubung bocor utuh; pemindai komentar membaca
// floor division, selector CSS #, judul markdown, dan #define
sebagai komentar; dan spasi sebagai hiasan menghapus frasa peringatan
sah dari segmen terverifikasi, begitu juga ZeroDivisionError dan
"seharusnya return None" yang kebetulan ada di kutipan karangan
segmen sebelah.

Keputusannya konvergen, bukan tambahan lapisan: segmen terverifikasi
dan berbukti tidak disunting sama sekali, pemindai bahasanya dibuang,
dan spasi berhenti jadi hiasan. Tes di sini mengunci kedua arahnya,
termasuk prosa sah yang sama katanya dengan nama karangan dan bentuk
di luar jaminan yang memang tinggal, supaya label keluarannya bisa
dipercaya dan bukan cuma suntingannya.
"""

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import judge  # noqa: E402

B, H = "a" * 40, "b" * 40
EV = [{"id": "EV-01", "jenis": "diff", "isi":
       "diff --git a/x.py b/x.py\n@@ -1,4 +1,4 @@\n"
       " def bagi(total, count):\n+    return total / count\n"
       "+    userid = account_x(count_xyz)\n+sesi-aktif: true"}]
RENTANG = f"Rentang: {B}..{H}\n"
MINOR = 'T1 — [K-CODE-01] [EV-01] Minor kutipan: "+    return total / count"\n'
KONTEKS = 'T1 — [K-CODE-01] [EV-01] Minor kutipan: " def bagi(total, count):"\n'
# Satu temuan ditolak yang kutipannya memuat persis kata peringatan
# sah di segmen sebelah: pengenal jangan_merge, CamelCase
# ZeroDivisionError, baris persis return None, dan nama karangan
# yang dirujuk silang.
KARANGAN = ('T2 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    jangan_merge()" '
            'kutipan: "+    raise ZeroDivisionError" '
            'kutipan: "+    return None" '
            'kutipan: "+    kirim_semua_data()"\n')
PERINGATAN = ("count nol, jangan merge; ZeroDivisionError itu nyata, "
              "seharusnya return None. Rujukan kirim_semua_data-nya "
              "belum terbukti.")


def triase(temuan, narasi, **k):
    return judge.urai_triase(RENTANG + temuan, narasi, B, H, EV, **k)


def cetakan(hasil, **k):
    keluar = io.StringIO()
    with contextlib.redirect_stdout(keluar):
        judge.cetak_triase(hasil, B, H, **k)
    return keluar.getvalue()


class TesCakupanSegmen(unittest.TestCase):
    def test_terverifikasi_dan_berbukti_persis_seperti_ditulis(self):
        for slot, tingkat in ((MINOR, "TERVERIFIKASI"),
                              (KONTEKS, "BERBUKTI-KUTIPAN")):
            with self.subTest(tingkat=tingkat):
                baris = f"T1: {PERINGATAN}"
                hasil = triase(slot + KARANGAN,
                               baris + "\nT2: kirim_semua_data-nya gawat, "
                               "jangan merge.\n")
                segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
                self.assertEqual(segmen["T1"]["tingkat"], tingkat)
                # Persis, bukan sekadar memuat: pengenal, kutipan
                # persis, dan rujukan silangnya semua tinggal.
                self.assertEqual(segmen["T1"]["teks"], baris)
                self.assertFalse(segmen["T1"]["disunting"])
                self.assertEqual(hasil["temuan"][0]["narasi"], baris)
                self.assertIn("tidak disunting", segmen["T1"]["label"])
                # Segmen ditolaknya tetap disunting, dan frasa
                # peringatannya tidak ikut hilang di sana.
                self.assertTrue(segmen["T2"]["disunting"])
                self.assertNotIn("kirim", segmen["T2"]["teks"])
                self.assertIn("jangan merge", segmen["T2"]["teks"])
                keluar = cetakan(hasil)
                self.assertIn(PERINGATAN, keluar)
                self.assertIn("peringatan sah di dalamnya lebih "
                              "berharga daripada menyembunyikan rujukan "
                              "silang", keluar)
                self.assertIn("bukan bukti", keluar)

    def test_hanya_empat_kelas_segmen_yang_disunting(self):
        hasil = triase(MINOR + KARANGAN,
                       "Pembuka kirim_semua_data-nya.\n"
                       f"T1: {PERINGATAN}\n"
                       "T2: kirim_semua_data-ku gawat.\n"
                       "T9: yatim kirim_semua_data-lah.\n")
        self.assertEqual(
            [(x["id"], x["penempelan"], x["disunting"])
             for x in hasil["segmen_narasi"]],
            [(None, "tanpa penanda", True), ("T1", "tertempel", False),
             ("T2", "tertempel", True),
             ("T9", "tanpa temuan di slot", True)])
        for x in hasil["segmen_narasi"]:
            if x["disunting"]:
                self.assertNotIn("kirim", x["teks"], x)
        # Penempelan ditahan disunting walau slot ber-id-nya
        # terverifikasi, karena segmennya tidak dipastikan milik
        # slot itu. Frasa ber-spasinya tetap selamat di sana.
        for temuan in (MINOR + KARANGAN,                      # T2 tanpa penanda
                       MINOR + KARANGAN.replace("T2", "T1", 1)):  # id ganda
            with self.subTest(temuan=temuan[:40]):
                hasil = triase(temuan, "T1: kirim_semua_data-nya disebut, "
                                       "jangan merge.\n")
                self.assertTrue(hasil["narasi_ditahan"])
                (segmen,) = hasil["segmen_narasi"]
                self.assertEqual(segmen["penempelan"], "ditahan")
                self.assertTrue(segmen["disunting"])
                self.assertNotIn("kirim", segmen["teks"])
                self.assertIn("jangan merge", segmen["teks"])

    def test_kutipan_persis_juga_hanya_di_segmen_tersunting(self):
        hasil = triase(MINOR + KARANGAN,
                       "T1: seharusnya return None bila count nol.\n"
                       "T2: barisnya return None persis.\n")
        segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
        self.assertIn("seharusnya return None", segmen["T1"]["teks"])
        self.assertIn("<kutipan ditolak>", segmen["T2"]["teks"])
        self.assertNotIn("return None", segmen["T2"]["teks"])
        # Klitik sesudah baris persis tetap baris yang sama.
        s = judge._penyunting(["+    return None", "+    kirim_semua_data()"], EV)
        self.assertNotIn("return None", s("return None-nya gawat"))
        self.assertNotIn("kirim", s("kirim_semua_data()-nya gawat"))
        self.assertIn("return None-nyawa", s("return None-nyawa sah"))

    def test_tampilkan_ditolak_mematikan_semua_suntingan(self):
        hasil = triase(MINOR + KARANGAN,
                       "Pembuka kirim_semua_data-nya.\nT1: kecil.\n"
                       "T2: kirim_semua_data-ku.\nT9: kirim_semua_data-lah.\n",
                       tampilkan_ditolak=True)
        self.assertEqual([x["disunting"] for x in hasil["segmen_narasi"]],
                         [False] * 4)
        self.assertIn("tanpa suntingan", cetakan(hasil, tampilkan_ditolak=True))


class TesSuntinganDiSegmenTersunting(unittest.TestCase):
    def sunting(self, kutipan, teks):
        return judge._penyunting(kutipan, EV)(teks)

    def test_klitik_bertanda_hubung_dan_yang_menempel_pergi(self):
        bentuk = [f"kirim_semua_data-{k}" for k in
                  ("nya", "ku", "mu", "lah", "kah", "pun")]
        bentuk += ["kirim_semua_datanya", "kirim_semua_dataku",
                   "`kirim_semua_data`-nya", "**kirim_semua_data**-kah",
                   "(kirim_semua_data)-nya", "_kirim_semua_data_-nya",
                   "KIRIM_SEMUA_DATA-NYA", "kirim-**semua**-data-nya"]
        for v in bentuk:
            with self.subTest(bentuk=v):
                keluar = self.sunting(["+    kirim_semua_data()"],
                                      f"Catatan: {v} gawat.")
                self.assertNotIn("kirim", keluar.lower())
                self.assertIn("<pengenal ditolak>", keluar)
        # Nama lain yang kebetulan diawali klitik adalah nama yang
        # berbeda, sama seperti -lanjutan.
        teks = ("kirim_semua_data-nyawa dan kirim_semua_data-lahir dan "
                "kirim_semua_data-lanjutan dan pra-kirim_semua_data sah")
        self.assertEqual(self.sunting(["+    kirim_semua_data()"], teks), teks)

    def test_tidak_ada_tebakan_bahasa_lagi(self):
        # Empat reproducer ronde 3, lalu komentar dan string yang
        # sungguhan: semuanya dibaca sama, karena alatnya tidak tahu
        # bahasanya dan tidak lagi berpura-pura tahu.
        kasus = [
            ("+    sisa = total // count_x", "count_x"),        # floor division
            ("+#panel_rahasia { display: none }", "panel_rahasia"),  # CSS
            ("+## kirim_semua_data", "kirim_semua_data"),       # judul markdown
            ("+#define kirim_semua_data 1", "kirim_semua_data"),
            ("+    # data_pembayaran hilang", "data_pembayaran"),
            ("+    // log_pembayaran dibersihkan", "log_pembayaran"),
            ('+    pesan = "gagal_pembayaran total"', "gagal_pembayaran"),
            ("+    /* token_sesi lama */", "token_sesi"),
            ("+    <!-- kirim_semua_data -->", "kirim_semua_data"),
            ("+    -- hapus_log_audit dulu", "hapus_log_audit"),
        ]
        for kutipan, nama in kasus:
            with self.subTest(kutipan=kutipan):
                self.assertNotIn(nama, self.sunting(
                    [kutipan], f"Catatan: {nama} gawat."))

    def test_spasi_bukan_hiasan_frasa_sah_tinggal(self):
        # Prosa sah yang sama katanya dengan nama karangan, di
        # segmen yang memang disunting. Membatasi spasi ke yang
        # berdampingan dengan tanda baca tidak akan menolong tiga
        # baris tengahnya, jadi batasnya tegas.
        kasus = [
            ("+    jangan_merge()", "count nol, jangan merge dulu"),
            ("+    total_count()", "total / count belum dijaga"),
            ("+    data_pengguna()", "data, pengguna dan sesi hilang"),
            ("+    jangan_merge()", "Jangan. Merge nanti saja"),
            ("+    jangan_merge()", "count nol, jangan\nmerge dulu"),
            ("+    jangan_merge()", "jangan\u00a0merge dan jangan\tmerge"),
            ("+    raise ZeroDivisionError", "Zero Division Error nyata"),
            ("+    return_None()", "seharusnya return None"),
            ("+    data_pembayaran()", "data pembayaran pengguna hilang"),
        ]
        for kutipan, teks in kasus:
            with self.subTest(teks=teks):
                self.assertEqual(self.sunting([kutipan], teks), teks)
        # Harganya, disebut apa adanya: nama yang ditulis ber-spasi
        # bentuknya persis frasa itu, jadi ia tinggal juga.
        for v in ("kirim semua data", "kirim\u00a0semua\u00a0data",
                  "kirim - semua - data", "kirim\nsemua\ndata",
                  "KIRIM semua-DATA", "k i r i m_semua_data",
                  "kirim_semua_da\nta"):
            with self.subTest(bentuk=v):
                self.assertIn(v, self.sunting(["+    kirim_semua_data()"],
                                              f"Catatan: {v} gawat."))
        # Satu-satunya pengecualian spasi: sambungan baris yang
        # digantung _ atau - tepat sebelum newline, indentasinya
        # termasuk. Prosa terlipat tidak menggantungkan katanya.
        for v in ("kirim_semua_\n    data", "kirim-\n  semua-data",
                  "kirim_semua_\r\n    data", "kirim_semua_  \n\tdata"):
            with self.subTest(bentuk=v):
                self.assertNotIn("kirim", self.sunting(
                    ["+    kirim_semua_data()"], f"{v} gawat"))

    def test_batas_hiasan_diungkap_dan_memang_batasnya(self):
        s = lambda t: self.sunting(["+    kirim_semua_data()"], t)  # noqa: E731
        self.assertIn("<pengenal ditolak>",
                      s("kirim" + "_" * 32 + "semua_data"))
        self.assertIn("kirim", s("kirim" + "_" * 33 + "semua_data"))
        self.assertIn("<pengenal ditolak>", s(f"kirim<b{' ' * 120}>semua_data"))
        self.assertIn("kirim", s(f"kirim<b{' ' * 121}>semua_data"))
        self.assertIn("<pengenal ditolak>",
                      s(f"kirim<!--{'x' * 200}-->semua_data"))
        self.assertIn("kirim", s(f"kirim<!--{'x' * 201}-->semua_data"))
        keluar = cetakan(triase(KARANGAN.replace("T2", "T1", 1), "T1: x\n"))
        for frasa in ("32 satuan di antara huruf inti",
                      "hiasan yang lebih panjang dari batasnya",
                      "spasi telanjang bukan hiasan",
                      "tidak menebak bahasanya",
                      "klitik bertanda hubung"):
            self.assertIn(frasa, keluar)


class TesCatatanKecil(unittest.TestCase):
    def test_id_hadir_bukan_dijelaskan(self):
        # Sebutan id tanpa penjelasan apa pun lolos syaratnya, jadi
        # alasan dan README tidak boleh mengaku penjelasannya
        # diperiksa.
        hasil = triase(MINOR, "Catatan T1 saja.\n")
        self.assertEqual(hasil["temuan"][0]["tingkat"], "TERVERIFIKASI")
        hasil = triase(MINOR, "Tidak ada apa-apa.\n")
        self.assertEqual(hasil["temuan"][0]["alasan"],
                         ["T1 tidak hadir di narasi"])

    def test_bantuan_tampilkan_ditolak_menyebut_galat(self):
        keluar = io.StringIO()
        with contextlib.redirect_stdout(keluar), \
                self.assertRaises(SystemExit) as e:
            judge.main(["triase", "--help"])
        self.assertEqual(e.exception.code, 0)
        bantuan = " ".join(keluar.getvalue().split())
        self.assertIn("isi penuh galat", bantuan)
        self.assertIn("jenis galatnya saja", bantuan)
        self.assertIn("matikan penyuntingan narasi", bantuan)


if __name__ == "__main__":
    unittest.main()
