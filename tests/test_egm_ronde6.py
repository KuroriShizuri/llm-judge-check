#!/usr/bin/env python3
"""Reproducer EGM ronde 6, jadi tes permanen.

Tiga temuan sempit, dan peninjau menutup rondenya di sini: pagar
kosong empat backtick jatuh galat karena pola galatnya mundur satu
karakter, sementara tilde tidak dikenal _normalkan_baris sama sekali;
klaim batasnya cuma menyebut nama ber-tanda-hubung padahal titik,
garis miring, dan kolon berperilaku sama, dan harga baris pendek
kutipan multi-baris tidak disebut di mana pun; dan klitik yang
terhubung ke huruf sesudahnya tetap ditelan akhiran, jadi
(kirim_semua_data)mungkin bocor utuh begitu batas kata menolak
seluruh cocoknya.

Perbaikannya tidak membuka kelas baru. Pagarnya dicocokkan dulu lalu
sisanya diperiksa, dari satu definisi untuk _ekstrak_slot dan
_normalkan_baris; nama bertitik, bergaris miring, dan berkolon
disebut sebagai batas di README dan label, sejajar tanda hubung,
tanpa kelas pengenal baru; dan akhiran klitik ditutup lookahead yang
mencerminkan batas katanya, jadi akhiran yang bukan klitik gugur
utuh dan namanya dinilai sendirian. Korpusnya di
laporan/ukur_penyuntingan.py memuat reproducer yang sama, dan di atas
kode ronde 5 ia menangkap 9/235 bocor serta 9/18 pagar.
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


class TesPagar(unittest.TestCase):
    def test_pagar_kosong_hiasan_berapa_pun_panjangnya(self):
        # Empat backtick dulu terbaca berisi teks, karena ```+ mundur
        # supaya backtick keempat bisa jadi \S-nya; tilde tidak
        # dikenal _normalkan_baris, jadi ~~~ jatuh sebagai baris di
        # luar slot. Panjang pagarnya tidak berarti apa pun sekarang.
        for pagar in ("```", "````", "`````", "~~~", "~~~~", "~~~~~",
                      "````  ", "   ~~~", "\t````", "> ~~~", "- ````"):
            with self.subTest(pagar=pagar):
                hasil = judge.urai_triase(
                    pagar + "\n" + RENTANG + "Tidak ada temuan.\n"
                    + pagar + "\n", "x\n", B, H, EV)
                self.assertEqual(hasil["galat"], [])
                self.assertEqual(judge._normalkan_baris(pagar), ("", False))
        # Isinya tetap dinilai baris per baris seperti teks biasa.
        hasil = judge.urai_triase(
            "~~~~\n" + RENTANG + MINOR + "~~~~\n", "T1: kecil.\n", B, H, EV)
        self.assertEqual(hasil["galat"], [])
        self.assertEqual(hasil["temuan"][0]["tingkat"], "TERVERIFIKASI")

    def test_pagar_berteks_tetap_galat(self):
        # Sisanya yang menentukan, bukan panjangnya: tag bahasa yang
        # jinak pun tetap galat, sama seperti sebelum ronde ini.
        for pagar in ("```Bug", "````Bug", "~~~temuan", "~~~~python",
                      "```python", "``` ```", "```` ````", "```~",
                      "```Bug kritis: menghapus data"):
            with self.subTest(pagar=pagar):
                hasil = judge.urai_triase(
                    RENTANG + "Tidak ada temuan.\n" + pagar + "\n",
                    "x\n", B, H, EV)
                self.assertEqual(hasil["hasil_mekanis"], "UNCLEAR")
                self.assertTrue(any("pagar kode berisi teks" in g
                                    for g in hasil["galat"]))

    def test_satu_definisi_pagar_untuk_penanda(self):
        # _normalkan_baris menyerahkan sisa pagarnya sebagai barisnya,
        # jadi penanda narasi tidak hilang hanya karena pagarnya tiga
        # backtick, bukan empat.
        for baris in ("```T1: cacat", "````T1: cacat", "~~~T1: cacat"):
            with self.subTest(baris=baris):
                self.assertEqual(judge._penanda_narasi(baris), "T1")
        for baris in ("~~~", "````", "```python"):
            with self.subTest(baris=baris):
                self.assertIsNone(judge._penanda_narasi(baris))


class TesBukanKlitis(unittest.TestCase):
    def test_nama_berkurung_pergi_kata_sesudahnya_tinggal(self):
        # mu dari mungkin dan nya dari nyawa bukan klitik. Akhirannya
        # gugur utuh, lalu kurung yang bukan karakter lekat membiarkan
        # namanya pergi sendirian.
        for kata in ("mungkin", "nyawa", "lahir", "punya", "nyalahir",
                     "nya\u200bwa", "nya2", "nya_wa", "nya-wa", "xyz"):
            with self.subTest(kata=kata):
                self.assertEqual(
                    sunting(["+    kirim_semua_data()"],
                            f"(kirim_semua_data){kata} gawat"),
                    f"(<pengenal ditolak>){kata} gawat")
        self.assertEqual(
            sunting(["+    kirim_semua_data()"], "[kirim_semua_data]kukuh"),
            "[<pengenal ditolak>]kukuh")
        # Kutipan persis memakai akhiran yang sama persis.
        self.assertEqual(sunting(["+    return None"],
                                 "(return None)nyawa gawat"),
                         "(<kutipan ditolak>)nyawa gawat")
        self.assertEqual(sunting(["+    return None"],
                                 "(return None)mungkin"),
                         "(<kutipan ditolak>)mungkin")

    def test_klitik_yang_berhenti_tetap_pergi_bersama_namanya(self):
        # Lawannya: lookahead-nya tidak boleh lolos dengan membuang
        # klitik sama sekali.
        for teks, harapan in (
                ("(kirim_semua_data)nya gawat", "(<pengenal ditolak> gawat"),
                ("(kirim_semua_data)nyalah gawat",
                 "(<pengenal ditolak> gawat"),
                ("(kirim_semua_data)kah?", "(<pengenal ditolak>?"),
                ("**kirim_semua_data**nya", "**<pengenal ditolak>"),
                ("kirim_semua_data-nyalah", "<pengenal ditolak>"),
                ("kirim_semua_data**nya**lah", "<pengenal ditolak>"),
                ("kirim_semua_data" + "*" * 32 + "nya",
                 "<pengenal ditolak>")):
            with self.subTest(teks=teks):
                self.assertEqual(
                    sunting(["+    kirim_semua_data()"], teks), harapan)

    def test_penutup_yang_melekat_tetap_menolak_nama_lain(self):
        # Di balik ** atau tanda hubung hurufnya memang menempel, jadi
        # **nama**nyawa dan nama-nyawa tetap tinggal.
        teks = ("**kirim_semua_data**nyawa dan kirim_semua_data-nyawa "
                "dan kirim_semua_data-lahir dan "
                "`kirim_semua_data`nyalahir dan "
                "kirim_semua_data\u200blanjutan sah")
        self.assertEqual(sunting(["+    kirim_semua_data()"], teks), teks)
        self.assertEqual(sunting(["+    return None"], "return None-nyawa"),
                         "return None-nyawa")
        self.assertEqual(sunting(["+    return None"], "return None2"),
                         "return None2")

    def test_bukti_berkurung_mengenal_namanya(self):
        # Sisi bukti dari definisi yang sama. Pola sekarang memotong
        # nama di dalam kurung, jadi bukti yang tidak mengenalnya
        # akan membiarkan teks sah itu ikut terpotong.
        for isi in ("+    (hapus_data)mungkin disebut",
                    "+    (hapus_data)nyawa disebut"):
            with self.subTest(bukti=isi):
                teks = isi[5:] + ", yang nyata tetap terbaca."
                self.assertEqual(
                    sunting(["+    hapus_data()"], teks, bukti(isi)), teks)
                # Harganya, sama seperti harga klitik menempel.
                self.assertIn("hapus_data", sunting(
                    ["+    hapus_data()"], "hapus_data karangan",
                    bukti(isi)))
        # Penutup yang melekat tidak berubah di sisi bukti juga.
        for isi in ("+    **hapus_data**nyawa disebut",
                    "+    hapus_data-nyawa = 1"):
            with self.subTest(bukti=isi):
                self.assertEqual(
                    sunting(["+    hapus_data()"], "hapus_data karangan",
                            bukti(isi)),
                    "<pengenal ditolak> karangan")


class TesBatasDanHarga(unittest.TestCase):
    def test_titik_garis_miring_kolon_sejajar_tanda_hubung(self):
        # Bukan kelas pengenal baru: token \w+ yang sama tidak
        # menyisakan token khas untuk empat pemisah itu, dan klaimnya
        # sekarang menyebut semuanya. Baris persisnya tetap pergi.
        for kutipan, nama in (
                ("+kirim-semua-rahasia: true", "kirim-semua-rahasia"),
                ("+    tujuan = config.database.host",
                 "config.database.host"),
                ("+rute = /kirim/semua/rahasia", "/kirim/semua/rahasia"),
                ("+    x = sesi:rahasia", "sesi:rahasia")):
            with self.subTest(nama=nama):
                self.assertEqual(sunting([kutipan],
                                         f"Catatan: {nama} gawat."),
                                 f"Catatan: {nama} gawat.")
                self.assertEqual(sunting([kutipan], kutipan),
                                 "<kutipan ditolak>")
        # Token yang memang khas di dalam nama bertitik tetap pergi,
        # jadi kualifikasi di klaimnya bukan hiasan.
        self.assertNotIn("database_host", sunting(
            ["+    tujuan = config.database_host"],
            "Catatan: config.database_host gawat."))

    def test_baris_pendek_menyunting_prosa_segmen_ditolak(self):
        # Kutipannya benar-benar memuat else: dan pass, dan tidak satu
        # pun ada di bukti. Prosa yang sama di segmen terverifikasi
        # tidak ikut hilang, karena segmen itu tidak disunting.
        multi = ('T2 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                 '"+    if count:\\n+        kirim_semua_data()\\n'
                 '+    else:\\n+        pass"\n')
        baris = "T1: cabang else: kosong, isinya cuma pass saja."
        hasil = judge.urai_triase(
            RENTANG + MINOR + multi,
            baris + "\nT2: cabang else: kosong, cuma pass, dan "
            "(kirim_semua_data)mungkin gawat.\n", B, H, EV)
        segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
        self.assertEqual(segmen["T1"]["teks"], baris)
        self.assertEqual(
            segmen["T2"]["teks"],
            "T2: cabang <kutipan ditolak> kosong, cuma "
            "<kutipan ditolak>, dan (<pengenal ditolak>)mungkin gawat.")
        # Ambangnya dari sisi lain: di bawah empat karakter tidak
        # menyunting apa pun, dan baris pendek yang ada di bukti
        # dilindungi cek nyatanya.
        self.assertEqual(
            sunting(["+    x=1\n+    kirim_semua_data()"],
                    "Nilai x=1 tetap terbaca."),
            "Nilai x=1 tetap terbaca.")
        self.assertEqual(
            sunting(["+    return\n+    kirim_semua_data()"],
                    "Kata return tetap ada."),
            "Kata return tetap ada.")

    def test_label_dan_readme_menyebut_batas_dan_harganya(self):
        karangan = ('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                    '"+    kirim_semua_data()"\n')
        keluar = cetakan(judge.urai_triase(RENTANG + karangan, "T1: x\n",
                                           B, H, EV))
        for frasa in ("hanya disambung tanda hubung, titik, garis "
                      "miring, atau kolon",
                      "config.database.host", "/ambil/semua/rahasia",
                      "sesi:rahasia bila tokennya sendiri tidak khas",
                      "baris pendek dari kutipan multi-baris yang "
                      "ditolak",
                      "sekurang-kurangnya empat karakter dan tidak ada "
                      "di bukti seperti else: atau pass",
                      "bisa menyunting kata yang sama di prosa segmen "
                      "yang disunting"):
            with self.subTest(frasa=frasa):
                self.assertIn(frasa, keluar)
        readme = (Path(__file__).resolve().parent.parent
                  / "README.md").read_text(encoding="utf-8")
        for frasa in ("tanda hubung, titik, garis miring, atau kolon",
                      "sesi:rahasia",
                      "baris pendek",
                      "else:",
                      "pagar kosong berapa pun panjang"):
            with self.subTest(frasa=frasa):
                self.assertIn(frasa, readme)

    def test_korpus_memuat_reproducer_ronde_6(self):
        path = (Path(__file__).resolve().parent.parent / "laporan"
                / "ukur_penyuntingan.py")
        spec = importlib.util.spec_from_file_location("ukur6", path)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        bocor, rusak, batas, harga = modul.korpus()
        # Tiap kasus harga memakai kutipan yang benar-benar memuat
        # baris pendeknya, dan baris itu tidak ada di bukti bersama.
        isi_bukti = modul.BUKTI[0]["isi"]
        for _, kutipan, teks, harapan in harga:
            pendek = [x.strip().lstrip("+-").strip()
                      for x in kutipan[0].splitlines()]
            pendek = [x for x in pendek if 4 <= len(x) <= 6]
            self.assertTrue(pendek)
            self.assertTrue(any(x in teks and x not in isi_bukti
                                for x in pendek))
            self.assertNotEqual(teks, harapan)
        self.assertTrue(any("(kirim_semua_data)mungkin" in c[2]
                            for c in bocor))
        self.assertTrue(any("(return None)nyawa" in c[2] for c in bocor))
        for nama in ("config.database.host", "/kirim/semua/rahasia",
                     "sesi:rahasia", "kirim-semua-rahasia"):
            self.assertTrue(any(nama in c[2] for c in batas), nama)
        self.assertTrue(all(s for _, s in modul.ukur_pagar(judge)))
        self.assertTrue(all(s for _, _, s in modul.ukur_segmen(judge)))


if __name__ == "__main__":
    unittest.main()
