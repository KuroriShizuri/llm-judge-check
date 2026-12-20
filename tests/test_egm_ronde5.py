#!/usr/bin/env python3
"""Reproducer EGM ronde 5, jadi tes permanen.

Ronde ini menemukan satu penyebab di balik tiga gejala: akhiran
klitik, batas kata, dan pembacaan bukti masing-masing membawa
daftarnya sendiri. Akhiran menuntut tanda hubung sesudah penutup dan
tidak mengenal zero-width, batas kata melompati keduanya tanpa batas
jumlah, dan bukti tidak mengenal klitik menempel, jadi
**kirim_semua_data**nya bocor utuh sementara hapus_datanya yang nyata
ikut terpotong. Dua temuan lain ada di mesinnya: re.sub melanjutkan
sesudah cocok yang ditolak batas kata, sehingga cocok sah yang
tumpang tindih dengannya (mydata.data_data) tidak pernah dicoba, dan
detektor korpus masih buta terhadap &shy, sasaran tautan markdown di
tengah nama, dan OSC, sementara arah rusaknya hanya memeriksa
substring. Rincian klaim escape, batas tag, dan penutup juga lebih
lebar daripada regexnya.

Perbaikannya satu definisi klitik, penutup, dan zero-width yang
dipakai pola, batas kata, dan bukti sekaligus, dengan tanda hubung
opsional sesudah penutup; bukti menurunkan inti tanpa klitik
menempelnya sambil tetap menolak -nyawa dan -lahir; dan pemindaian
maju satu karakter sesudah penolakan. Korpusnya tumbuh lebih dulu —
di atas kode ronde 4 ia menangkap 21/225 bocor dan 4/85 rusak — dan
tes di sini mengunci kedua arahnya, batas rinciannya, dan harganya.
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


def sunting(kutipan, teks, ev=EV):
    return judge._penyunting(kutipan, ev)(teks)


def cetakan(hasil):
    keluar = io.StringIO()
    with contextlib.redirect_stdout(keluar):
        judge.cetak_triase(hasil, B, H)
    return keluar.getvalue()


def ukur():
    path = (Path(__file__).resolve().parent.parent / "laporan"
            / "ukur_penyuntingan.py")
    spec = importlib.util.spec_from_file_location("ukur", path)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


class TesKlitisSesudahPenutup(unittest.TestCase):
    def test_klitik_menempel_sesudah_penutup_pergi(self):
        # Tanda hubung opsional sesudah penutup, dan zero-width bagian
        # dari definisi yang sama, jadi tidak ada lagi bentuk yang
        # akhirannya menyerah sementara batas katanya masih melompat.
        for v in ("**kirim_semua_data**nya", "`kirim_semua_data`nya",
                  "kirim_semua_data\u200bnya", "kirim_semua_data\ufeffkah",
                  "kirim_semua_data\u200cnya", "kirim_semua_data\u2060lah",
                  "~~kirim_semua_data~~lah", "_kirim_semua_data_nya",
                  "kirim_semua_data_nya", "kirim_semua_data__nyalah",
                  "**`kirim_semua_data`**nyalah",
                  "**kirim_semua_data**\u200bnya",
                  "**kirim_semua_data**-nya", "`kirim_semua_data`ku",
                  "**kirim_semua_data**pun", "**KIRIM_SEMUA_DATA**NYA",
                  "kirim_semua_data**nya**lah",
                  "kirim_semua_data-\u200bnya",
                  "kirim_semua_data**ny\u200ba",
                  "kirim_semua_data-nya\u200b-lah",
                  "(kirim_semua_data)nya", "[kirim_semua_data]nyalah",
                  "(**[`kirim_semua_data`]**)nya"):
            with self.subTest(bentuk=v):
                keluar = sunting(["+    kirim_semua_data()"],
                                 f"Catatan: {v} gawat.")
                self.assertNotIn("kirim", keluar.lower())
                self.assertNotIn("nya", keluar.lower().split("gawat")[0]
                                 .replace("catatan", ""))
        # Kutipan persis memakai akhiran yang sama persis.
        self.assertEqual(sunting(["+    return None"],
                                 "**return None**nya"), "**<kutipan ditolak>")

    def test_nama_lain_dan_kurung_tetap_dibedakan(self):
        # Penutup tidak mengubah nama lain jadi klitik, dan kurung
        # bukan karakter lekat: nama di dalam kurung tetap pergi walau
        # ada huruf sesudah kurungnya, dan penutup di luar daftar
        # tidak perlu bentuk sendiri karena batas kata tidak
        # melompatinya.
        teks = ("**kirim_semua_data**nyawa dan `kirim_semua_data`lahir "
                "dan kirim_semua_data\u200blanjutan sah")
        self.assertEqual(sunting(["+    kirim_semua_data()"], teks), teks)
        self.assertEqual(
            sunting(["+    kirim_semua_data()"],
                    "f(kirim_semua_data) dan (kirim_semua_data)xyz "
                    "dan {kirim_semua_data}nya"),
            "f(<pengenal ditolak>) dan (<pengenal ditolak>)xyz "
            "dan {<pengenal ditolak>}nya")
        # Batas 32-nya satu: rentetan yang lebih panjang tidak membuat
        # namanya bocor, karena batas kata berhenti di tempat yang
        # sama dengan akhirannya.
        self.assertEqual(
            sunting(["+    kirim_semua_data()"],
                    "kirim_semua_data" + "*" * 32 + "nya"),
            "<pengenal ditolak>")
        self.assertEqual(
            sunting(["+    kirim_semua_data()"],
                    "kirim_semua_data" + "*" * 33 + "nya"),
            "<pengenal ditolak>" + "*" * 33 + "nya")

    def test_segmen_terverifikasi_tetap_persis(self):
        baris = "T1: rujukan **kirim_semua_data**nya belum terbukti."
        hasil = judge.urai_triase(
            RENTANG + MINOR + KARANGAN,
            baris + "\nT2: **kirim_semua_data**nya gawat.\n", B, H, EV)
        segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
        self.assertEqual(segmen["T1"]["teks"], baris)
        self.assertFalse(segmen["T1"]["disunting"])
        self.assertNotIn("kirim", segmen["T2"]["teks"])


class TesKlitisBukti(unittest.TestCase):
    def test_klitik_menempel_di_bukti_mengenal_namanya(self):
        for isi, kutipan, teks in (
                ("+    hapus_datanya hilang", "+    hapus_data()",
                 "hapus_datanya yang nyata tetap terbaca."),
                ("+    hapus_datanyalah hilang", "+    hapus_data()",
                 "hapus_datanyalah yang nyata tetap terbaca."),
                # Bacaan keduanya: -lah saja juga akhiran yang bisa
                # dicocokkan pola dari teks yang sama.
                ("+    hapus_datanyalah hilang", "+    hapus_datanya()",
                 "hapus_datanyalah yang nyata tetap terbaca."),
                ("+    **hapus_data**nya disebut", "+    hapus_data()",
                 "**hapus_data**nya yang nyata tetap terbaca."),
                ("+    `hapus_data`nya disebut", "+    hapus_data()",
                 "`hapus_data`nya yang nyata tetap terbaca."),
                ("+    hapus_data\u200bnya disebut", "+    hapus_data()",
                 "hapus_data\u200bnya yang nyata tetap terbaca."),
                ("+    penggunanya disebut", "+    peng_guna()",
                 "penggunanya yang nyata tetap terbaca."),
                # Kata nyata yang kebetulan berakhir seperti klitik:
                # pola tidak bisa membedakannya, jadi dasarnya dikenal.
                ("+    data_sekolah = 1", "+    data_seko()",
                 "data_sekolah yang nyata tetap terbaca.")):
            with self.subTest(bukti=isi, kutipan=kutipan):
                self.assertEqual(sunting([kutipan], teks, bukti(isi)), teks)
        # Inti 128 yang disebut bersama klitiknya tetap dikenal walau
        # bentuk berklitiknya sendiri kelewat panjang untuk ditanyakan.
        nama = "a_" + "x" * 127
        teks = f"{nama}nya nyata"
        self.assertEqual(sunting([f"+    {nama}()"], teks,
                                 bukti(f"+    {nama}nya disebut")), teks)

    def test_nyawa_dan_lahir_tidak_mengenal_nama_karangannya(self):
        # Lawan arahnya, dalam penutup apa pun. Ujung rentetan bukti
        # dinilai dengan akhiran polanya sendiri sebelum batas
        # katanya, jadi kurung tidak terbaca pemisah yang bersih.
        for isi in ("+    hapus_data-nyawa = 1", "+    hapus_datanyawa = 1",
                    "+    hapus_data-lahir = 1", "+    hapus_datalahir = 1",
                    "+    **hapus_data**nyawa disebut",
                    # (hapus_data)nyawa dulu ada di sini. Ronde 6
                    # mengeluarkannya: kurung bukan penghubung, jadi
                    # nama itu berdiri sendiri di bukti, dan
                    # test_egm_ronde6 mengunci dua arahnya.
                    "+    hapus_data-nyalahir = 1",
                    # Satu akhiran saja yang dilepas, bukan berulang.
                    "+    hapus_datanyanyalah disebut"):
            with self.subTest(bukti=isi):
                self.assertEqual(
                    sunting(["+    hapus_data()"],
                            "hapus_data karangan gawat", bukti(isi)),
                    "<pengenal ditolak> karangan gawat")
        # Harganya, disebut apa adanya: nama karangan yang intinya
        # dikenal lewat klitik menempel tinggal.
        self.assertIn("hapus_data", sunting(
            ["+    hapus_data()"], "Catatan: hapus_data gawat",
            bukti("+    hapus_datanya hilang")))


class TesTumpangTindih(unittest.TestCase):
    def test_cocok_ditolak_tidak_menelan_cocok_sah(self):
        self.assertEqual(
            sunting(["+    data_data()"], "mydata.data_data gawat"),
            "mydata.<pengenal ditolak> gawat")
        self.assertEqual(
            sunting(["+    data_data()"], "mydata.data_data**nya gawat"),
            "mydata.<pengenal ditolak> gawat")
        # Nama yang lebih panjang di sebelahnya tidak ikut berubah,
        # dan kasus ini tidak masuk korpus bocor justru karena
        # detektor inti tidak bisa membedakannya dari kebocoran.
        self.assertEqual(
            sunting(["+    data_data()"], "xdata_data.data_data"),
            "xdata_data.<pengenal ditolak>")
        self.assertEqual(
            sunting(["+    data_data()"], "data_data.data_data"),
            "<pengenal ditolak>.<pengenal ditolak>")
        # Kutipan persis memakai pemindaian yang sama.
        self.assertEqual(
            sunting(["+ data.data"], "mydata.data.data gawat"),
            "mydata.<kutipan ditolak> gawat")


class TesRincianDanDetektor(unittest.TestCase):
    def test_batas_rincian_daftar_tertutup(self):
        # Satu kasus di tiap tempat rincian itu berhenti, dan batas
        # tagnya dihitung dari huruf pertamanya, bukan dari namanya.
        s = lambda t: sunting(["+    kirim_semua_data()"], t)  # noqa: E731
        self.assertIn("<pengenal ditolak>",
                      s("kirim<bcdefghij" + " " * 112 + ">semua_data"))
        self.assertIn("kirim", s("kirim<bcdefghij" + " " * 113
                                 + ">semua_data"))
        self.assertIn("<pengenal ditolak>",
                      s("kirim<!" + "x" * 120 + ">semua_data"))
        for v in ("kirim&shysemua_data", "kirim&frac12;semua_data",
                  "kirim&#X5f;semua_data",
                  r"kirim\N{HYPHEN-MINUS}semua_data",
                  "kirim\x1b[2 qsemua_data", r"kirim\asemua_data",
                  "kirim<!" + "x" * 121 + ">semua_data",
                  "kirim<3>semua_data",
                  "kirim_[semua](https://x.example/a)_data",
                  "kirim_\x1b]8;;https://x.example\x07semua\x1b]8;;\x07_data"):
            with self.subTest(bentuk=v[:50]):
                self.assertIn(v, s(f"{v} gawat"))

    def test_detektor_lebih_lebar_dan_rusak_teks_utuh(self):
        modul = ukur()
        for teks in ("kirim&shysemua_data", "kirim&frac12;semua_data",
                     "kirim_[semua](https://x.example/a)_data",
                     "kirim_[semua][r1]_data",
                     "kirim_\x1b]8;;https://x.example\x07semua"
                     "\x1b]8;;\x07_data",
                     "kirim\x1b]0;judul\x07semua_data",
                     "kirim\x1b[2 qsemua_data",
                     r"kirim\N{HYPHEN-MINUS}semua_data",
                     "kirim<3>semua_data"):
            with self.subTest(teks=teks[:50]):
                self.assertTrue(modul.terbaca(teks, "kirimsemuadata"))
        # Arah rusaknya teks utuh: tiap kasus membawa keluaran utuh
        # yang diharapkan, dan kasus multi-baris yang memang berubah
        # di baris karangannya menyebut harapannya terang-terangan.
        _, rusak, batas, _ = modul.korpus()
        harapan = [c[3] for c in rusak]
        self.assertIn("+    return total / count\n<kutipan ditolak>", harapan)
        self.assertEqual(
            [c[2] for c in rusak if c[3] != c[2]],
            ["+    return total / count\n+    kirim_semua_data()"])
        teks_batas = " ".join(c[2] for c in batas)
        for bentuk in ("&shysemua", "](https://", "\x1b]8;;", "&frac12;"):
            self.assertIn(bentuk, teks_batas)

    def test_label_menyebut_rinciannya(self):
        hasil = judge.urai_triase(
            RENTANG + KARANGAN.replace("T2", "T1", 1), "T1: x\n", B, H, EV)
        keluar = cetakan(hasil)
        for frasa in ("klitik yang menempel sesudah rentetan penutup "
                      "sampai 32 karakter",
                      "zero-width U+200B/C/D, U+2060, U+FEFF",
                      "**nama**nya, dengan tanda hubung opsional",
                      "komentar HTML berisi sampai 200 karakter",
                      "sampai 120 karakter sesudah huruf pertamanya",
                      "sampai 120 karakter sesudah tandanya",
                      "urutan CSI ESC[ lalu [0-9;?] dan satu huruf",
                      "entitas bernama yang hanya huruf dan bertitik koma",
                      "&#x ber-x kecil",
                      "\\u{1-6 heks}", "\\N{huruf, digit, spasi}",
                      "oktal 1-3 digit",
                      "&shy tanpa titik koma", "&frac12;", "&#X5f;",
                      "OSC, dan sasaran tautan markdown di tengah nama "
                      "tinggal",
                      "klitik menempelnya termasuk",
                      "hapus_datanya yang nyata"):
            self.assertIn(frasa, keluar)


if __name__ == "__main__":
    unittest.main()
