#!/usr/bin/env python3
"""Reproducer EGM ronde 4, jadi tes permanen.

Ronde ini tidak menemukan konteks baru yang ketinggalan; ia menemukan
dua ketidakseimbangan di antara bagian-bagian suntingan itu sendiri.
Saringan awal lebih buta daripada polanya — ia membuang tag, komentar,
dan atribut HTML beserta nama di dalamnya, jadi nama di dalam
<kirim_semua_data>, List<...>, komentar, atau title= tidak pernah
sampai ke pola yang sebenarnya bisa menangkapnya — dan detektor
korpusnya meminjam regex yang sama, jadi angka bocornya ikut buta.
Sebaliknya, bukti dinormalkan lebih sempit daripada polanya, jadi
user.id, config.database.host, rute /kirim/semua/data, sesi:aktif,
dan data["pengguna"] yang sah ikut terpotong. nyata() juga membuang
tanda diff sebelum mencari substring, jadi kutipan yang tandanya
dibalik terbaca nyata.

Perbaikannya menyamakan lebarnya: saringan dan detektor memeriksa
teks dengan dan tanpa hiasan dibuang, bukti dibaca selebar pemisah
yang diterima pola dengan batas kata yang sama, dan tandanya
dipertahankan per bentuk sebutan. Tag multi-baris dan klitik bertumpuk
ditutup di polanya; escape dipersempit jadi daftar tertutup yang
disebut satu per satu, dan batas kata kutipan persis — yang selama ini
berlaku tanpa diungkap — masuk label dan README. Tes di sini mengunci
kedua arahnya, termasuk harga tiap perbaikan.
"""

import contextlib
import importlib.util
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
KARANGAN = ('T2 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
            '"+    kirim_semua_data()" kutipan: "+    return None"\n')


def bukti(*baris):
    return [{"id": "EV-01", "jenis": "diff",
             "isi": "\n".join(["diff --git a/x b/x", *baris])}]


def triase(temuan, narasi, **k):
    return judge.urai_triase(RENTANG + temuan, narasi, B, H, EV, **k)


def cetakan(hasil, **k):
    keluar = io.StringIO()
    with contextlib.redirect_stdout(keluar):
        judge.cetak_triase(hasil, B, H, **k)
    return keluar.getvalue()


def sunting(kutipan, teks, ev=EV):
    return judge._penyunting(kutipan, ev)(teks)


class TesMarkup(unittest.TestCase):
    def test_nama_di_dalam_markup_pergi(self):
        # Polanya selalu bisa menangkap bentuk ini; yang bocor dulu
        # saringan awalnya, yang membuang tag beserta namanya sebelum
        # memutuskan pola mana yang perlu dikompilasi.
        for v in ("<kirim_semua_data>", "<kirim_semua_data/>",
                  "List<kirim_semua_data>", "Map<str, kirim_semua_data>",
                  "<!-- kirim_semua_data -->",
                  '<a title="kirim_semua_data">x</a>',
                  "<div data-nama='kirim_semua_data'>",
                  "kirim<b>semua_data", "kirim<!--x-->semua_data",
                  # Hidup di satu kelas, dipotong kelas lain: dua
                  # bacaan pertama saringannya sama-sama buta di sini.
                  "<kirim<b>semua_data>", "<!-- kirim<b>semua_data -->",
                  "<!-- kirim<b>semua&#95;data -->",
                  "<kirim&#95;semua_data>",
                  '<a title="kirim<!--x-->semua_data">'):
            with self.subTest(bentuk=v):
                keluar = sunting(["+    kirim_semua_data()"],
                                 f"Catatan: {v} gawat.")
                self.assertNotIn("kirim", keluar)
                self.assertIn("<pengenal ditolak>", keluar)

    def test_tag_multi_baris_satu_satuan(self):
        for v in ("kirim<b\n>semua_data",
                  'kirim<a\n title="x"\n>semua_data',
                  "kirim<!--\n catatan \n-->semua_data",
                  "kirim<![CDATA[x]]>semua_data"):
            with self.subTest(bentuk=v):
                self.assertIn("<pengenal ditolak>", sunting(
                    ["+    kirim_semua_data()"], f"{v} gawat"))
        # Batas panjangnya tidak ikut hilang bersama newline-nya.
        s = lambda t: sunting(["+    kirim_semua_data()"], t)  # noqa: E731
        self.assertIn("<pengenal ditolak>",
                      s("kirim<b" + "\n " * 60 + ">semua_data"))
        self.assertIn("kirim", s("kirim<b" + "\n " * 61 + ">semua_data"))

    def test_segmen_terverifikasi_tetap_persis(self):
        baris = "T1: rujukan <kirim_semua_data> dan kirim_semua_data-nyalah."
        hasil = triase(MINOR + KARANGAN, baris + "\n"
                       "T2: <kirim_semua_data> dan "
                       "kirim_semua_data-nyalah gawat.\n")
        segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
        self.assertEqual(segmen["T1"]["teks"], baris)
        self.assertFalse(segmen["T1"]["disunting"])
        self.assertNotIn("kirim", segmen["T2"]["teks"])


class TesBuktiSelebarPola(unittest.TestCase):
    def test_bentuk_sah_ronde4_tidak_rusak(self):
        kasus = [
            ("+    x = user.id", "+    user_id()",
             "user.id yang sah tetap terbaca."),
            ("+    x = config.database.host", "+    config_database_host()",
             "config.database.host yang sah tetap terbaca."),
            # Potongan tengahnya juga: pola bisa memotong
            # database.host dari config.database.host, karena titik
            # bukan penghubung batas kata.
            ("+    x = config.database.host", "+    database_host()",
             "config.database.host yang sah tetap terbaca."),
            ("+rute = /kirim/semua/data", "+    kirim_semua_data()",
             "rute /kirim/semua/data yang sah tetap terbaca."),
            ("+rute = /kirim/semua/data", "+    semua_data()",
             "rute /kirim/semua/data yang sah tetap terbaca."),
            ("+sesi:aktif", "+    sesi_aktif()",
             "sesi:aktif yang sah tetap terbaca."),
            ('+    x = data["pengguna"]', "+    data_pengguna()",
             'data["pengguna"] yang sah tetap terbaca.'),
            ("+    x = sesi::pengguna", "+    sesi_pengguna()",
             "sesi::pengguna yang sah tetap terbaca."),
            ("+    x = data->pengguna", "+    data_pengguna()",
             "data->pengguna yang sah tetap terbaca."),
            ("+    x = <kirim_semua_data>", "+    kirim_semua_data()",
             "<kirim_semua_data> yang sah tetap terbaca."),
            ("+    x = kirim<b>semua_data", "+    kirim_semua_data()",
             "kirim<b>semua_data yang sah tetap terbaca."),
            ("+    kirim_semua_data-nyalah disebut",
             "+    kirim_semua_data()",
             "kirim_semua_data-nyalah yang sah tetap terbaca."),
        ]
        for isi, kutipan, teks in kasus:
            with self.subTest(bukti=isi, kutipan=kutipan):
                self.assertEqual(sunting([kutipan], teks, bukti(isi)), teks)

    def test_batas_kata_yang_sama_bukan_semua_potongan(self):
        # Garis bawah menghubungkan, jadi kirim_semua_data_x tidak
        # mengenal kirimsemuadata: yang sah tinggal karena batas
        # katanya, dan nama karangannya tetap pergi bila disebut
        # sendiri. Tanpa batas ini, normalisasi yang selebar pola akan
        # menelan justru nama yang harus disunting.
        keluar = sunting(["+    kirim_semua_data()"],
                         "kirim_semua_data_x sah, kirim_semua_data karangan",
                         bukti("+    kirim_semua_data_x = 1"))
        self.assertEqual(
            keluar, "kirim_semua_data_x sah, <pengenal ditolak> karangan")
        # Harganya, disebut apa adanya: nama karangan yang intinya
        # dikenal bukti lewat pemisah apa pun tinggal, sama seperti
        # user_id karangan di samping userid yang nyata.
        self.assertIn("user_id", sunting(["+    user_id()"],
                                         "Catatan: user_id gawat",
                                         bukti("+    x = user.id")))


class TesTandaDiff(unittest.TestCase):
    def test_tanda_dibalik_pergi_isi_asli_tinggal(self):
        kutipan = ["-    return total / count"]
        for v in ("-    return total / count", "- return total / count",
                  "-return total / count"):
            with self.subTest(bentuk=v):
                keluar = sunting(kutipan, f"Barisnya {v} persis.")
                self.assertIn("<kutipan ditolak>", keluar)
                self.assertNotIn("return total", keluar)
        # Indentasi sesudah tandanya bukan identitas barisnya, tetapi
        # isi tanpa tanda dan baris aslinya sendiri adalah hal yang
        # nyata dan tidak boleh ikut hilang.
        for teks in ("return total / count itu nyata.",
                     "+    return total / count itu nyata."):
            self.assertEqual(sunting(kutipan, teks), teks)
        # Konteks yang diklaim ditambah sama saja.
        keluar = sunting(["+ def bagi(total, count):"],
                         "+ def bagi(total, count): dan "
                         "def bagi(total, count):")
        self.assertEqual(keluar, "<kutipan ditolak> dan "
                                 "def bagi(total, count):")

    def test_baris_nyata_multi_baris_dan_yang_terbalik(self):
        # Baris asli di kutipan multi-baris tetap melindungi dirinya;
        # baris terbalik tidak, jadi kutipan utuhnya tetap dipakai.
        keluar = sunting(
            ["+    return total / count\n+    kirim_semua_data()"],
            "return total / count nyata, kirim_semua_data()")
        self.assertIn("return total / count nyata", keluar)
        self.assertNotIn("kirim", keluar)
        self.assertEqual(
            sunting(["-    return total / count\n+    kirim_semua_data()"],
                    "-    return total / count\n+    kirim_semua_data()"),
            "<kutipan ditolak>")


class TesKlitisDanEscape(unittest.TestCase):
    def test_klitik_bertumpuk_pergi(self):
        for v in ("kirim_semua_data-nyalah", "kirim_semua_data-nyakah",
                  "kirim_semua_data-nyapun", "kirim_semua_data-kulah",
                  "kirim_semua_data-mukah", "kirim_semua_datanyalah",
                  "`kirim_semua_data`-nyalah", "kirim_semua_data-nya-lah",
                  "KIRIM_SEMUA_DATA-NYALAH"):
            with self.subTest(bentuk=v):
                keluar = sunting(["+    kirim_semua_data()"],
                                 f"Catatan: {v} gawat.")
                self.assertNotIn("kirim", keluar.lower())
        # Kutipan persis memakai akhiran yang sama.
        self.assertEqual(sunting(["+    return None"],
                                 "return None-nyalah"), "<kutipan ditolak>")
        # Nama lain yang diawali klitik terpanjangnya tetap nama lain.
        teks = ("kirim_semua_data-nyawa dan kirim_semua_data-nyalahir "
                "dan kirim_semua_data-lanjutan sah")
        self.assertEqual(sunting(["+    kirim_semua_data()"], teks), teks)

    def test_escape_daftar_tertutup(self):
        for v in (r"kirim\u005fsemua_data", r"kirim\u{5f}semua_data",
                  r"kirim\U0000005fsemua_data", r"kirim\x5fsemua_data",
                  r"kirim\137semua_data", r"kirim\N{LOW LINE}semua_data",
                  "kirim&#95;semua_data", "kirim&#95semua_data",
                  "kirim&#x5f;semua_data", "kirim&lowbar;semua_data",
                  "kirim%5Fsemua_data"):
            with self.subTest(bentuk=v):
                self.assertIn("<pengenal ditolak>", sunting(
                    ["+    kirim_semua_data()"], f"{v} gawat"))
        # Di luar daftar itu tinggal, dan labelnya bilang begitu
        # alih-alih mengaku "escape" tanpa rincian: escape CSS yang
        # digitnya menyatu dengan huruf sesudahnya, dan entitas
        # bernama tanpa titik koma.
        for v in (r"kirim\5fsemua_data", "kirim&lowbarsemua_data"):
            with self.subTest(bentuk=v):
                self.assertIn(v, sunting(["+    kirim_semua_data()"],
                                         f"{v} gawat"))


class TesBatasDiungkap(unittest.TestCase):
    def test_kutipan_persis_yang_menempel_tinggal_dan_disebut(self):
        # Batas kata kutipan persis sudah berlaku sejak awal, tetapi
        # klaimnya dulu berbunyi tanpa syarat. Sekarang bentuknya dan
        # bunyinya dikunci bersama.
        for teks in ("return None2", "xreturn None", "return None-nyawa",
                     "pra-return None", "return None-lanjutan"):
            with self.subTest(teks=teks):
                self.assertEqual(sunting(["+    return None"], teks), teks)
        keluar = cetakan(triase(KARANGAN.replace("T2", "T1", 1), "T1: x\n"))
        for frasa in ("tanda diffnya dipertahankan",
                      "baris yang tandanya dibalik bukan baris nyata",
                      "klitik bertanda hubung dan yang bertumpuk",
                      "-nyalah dan -nyakah", "tag multi-baris",
                      "nama di dalam tag, komentar, atau atribut HTML",
                      "escape-nya daftar tertutup",
                      "bukan escape apa pun",
                      "bukti dibaca selebar pemisah yang sama",
                      "kutipan persis maupun nama yang menempel ke kata "
                      "yang lebih panjang",
                      "return None2 atau xreturn None",
                      "escape di luar daftar itu"):
            self.assertIn(frasa, keluar)

    def test_detektor_korpus_mandiri_dan_dua_bacaan(self):
        # Detektor yang meminjam regex implementasi hanya membuktikan
        # implementasinya konsisten dengan dirinya. Yang dikunci di
        # sini perilakunya, bukan teksnya: ia membaca nama di dalam
        # markup, di balik tag dan komentar yang lebih panjang dari
        # batas implementasi, dan di balik escape yang implementasi
        # tolak.
        path = (Path(__file__).resolve().parent.parent / "laporan"
                / "ukur_penyuntingan.py")
        spec = importlib.util.spec_from_file_location("ukur", path)
        ukur = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ukur)
        self.assertNotIn("judge._HIASAN", path.read_text())
        for teks in ("<kirim_semua_data>", "List<kirim_semua_data>",
                     '<a title="kirim_semua_data">',
                     "kirim<b" + " " * 121 + ">semua_data",
                     "kirim<!--" + "x" * 201 + "-->semua_data",
                     r"kirim\5fsemua_data", "kirim<b\n>semua_data",
                     "<!-- kirim<b>semua_data -->",
                     "<kirim&#95;semua_data>"):
            with self.subTest(teks=teks[:40]):
                self.assertTrue(ukur.terbaca(teks, "kirimsemuadata"))
        self.assertFalse(ukur.terbaca("<pengenal ditolak>",
                                      "kirimsemuadata"))


if __name__ == "__main__":
    unittest.main()
