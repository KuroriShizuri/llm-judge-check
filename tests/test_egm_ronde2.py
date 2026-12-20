#!/usr/bin/env python3
"""Reproducer EGM ronde 2, jadi tes permanen.

Dua blocker-nya satu kelas: alat menebak di mana penjelasan berhenti,
jadi penempelan ambigu membuang blok pertama segmen terverifikasi dan
peringatan di blok pertama segmen ditolak lenyap begitu blok kedua
ada. Perbaikannya membuang tebakannya — semua segmen utuh berlabel —
bukan mengenali satu bentuk batas lagi. Mayornya juga satu arah:
penyuntingan nama pendek per konteks bocor di argumen fungsi dan
string sambil merusak userid, kata komentar/string, dan nama
ber-tanda-hubung, jadi jaminannya dipersempit dan labelnya
diturunkan persis ke jaminan itu. Tes batas di sini mengunci bahwa
label itu benar, bukan bahwa suntingannya sempurna.

Ronde 3 membalik satu keputusan di berkas ini, dengan alasannya di
tesnya sendiri: pemindai komentar dan string dibuang karena ia
membaca // floor division, selector CSS #, judul markdown, dan
#define sebagai komentar, dan cakupan suntingannya dipindah ke
segmen supaya peringatan sah tidak ikut hilang. Reproducer ronde 3
ada di test_egm_ronde3.py.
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
KARANGAN = 'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    kirim_semua_data()"\n'
MINOR = 'T1 — [K-CODE-01] [EV-01] Minor kutipan: "+    return total / count"\n'


def triase(temuan, narasi, **k):
    return judge.urai_triase(RENTANG + temuan, narasi, B, H, EV, **k)


def cetakan(hasil, **k):
    keluar = io.StringIO()
    with contextlib.redirect_stdout(keluar):
        judge.cetak_triase(hasil, B, H, **k)
    return keluar.getvalue()


class TesBlockerSegmenUtuh(unittest.TestCase):
    def test_b2_peringatan_blok_pertama_tidak_lenyap_karena_blok_kedua(self):
        for narasi in (
                "T1: count nol belum dijaga, jangan merge!\n\nCatatan lain.\n",
                "T1: count nol belum dijaga, jangan merge!\n- catatan lain\n",
                "T1: count nol belum dijaga, jangan merge!\n**Penutup**\nselesai\n",
                "T1: count nol belum dijaga, jangan merge!\nCatatan: selesai\n"):
            with self.subTest(narasi=narasi):
                hasil = triase(KARANGAN, narasi)
                keluar = cetakan(hasil)
                self.assertIn("count nol belum dijaga, jangan merge!", keluar)
                self.assertIn("[T1 — DITOLAK", keluar)
                self.assertEqual(hasil["segmen_narasi"][0]["teks"],
                                 narasi.rstrip("\n"))

    def test_b1_penempelan_ambigu_tidak_membuang_blok_pertama(self):
        # Id ganda dan temuan ditolak tanpa penanda, dua-duanya pernah
        # membuang blok pertama segmen yang slotnya terverifikasi.
        narasi = "T1: kecil tapi count nol belum dijaga.\n\nCatatan penutup.\n"
        for temuan in (MINOR + KARANGAN,  # T1 ganda
                       MINOR + KARANGAN.replace("T1", "T2", 1)):
            with self.subTest(temuan=temuan):
                hasil = triase(temuan, narasi)
                self.assertTrue(hasil["narasi_ditahan"])
                self.assertEqual([t["narasi"] for t in hasil["temuan"]], ["", ""])
                keluar = cetakan(hasil)
                self.assertIn("kecil tapi count nol belum dijaga", keluar)
                self.assertIn("Catatan penutup", keluar)
                self.assertIn("penempelan ditahan", keluar)
                self.assertIn("TERVERIFIKASI", keluar)

    def test_semua_segmen_berurutan_dengan_labelnya(self):
        hasil = triase(MINOR + KARANGAN.replace("T1", "T2", 1),
                       "Pembuka hakim.\n"
                       "T2: karangan, tapi count nol nyata.\n"
                       "T1: kecil.\n"
                       "T1: catatan kedua penanda sama.\n"
                       "T9: KRITIS yang lupa ditulis di slot.\n")
        self.assertEqual(
            [(x["id"], x["tingkat"], x["penempelan"])
             for x in hasil["segmen_narasi"]],
            [(None, None, "tanpa penanda"), ("T2", "DITOLAK", "tertempel"),
             ("T1", "TERVERIFIKASI", "tertempel"),
             ("T1", "TERVERIFIKASI", "tertempel"),
             ("T9", None, "tanpa temuan di slot")])
        keluar = cetakan(hasil)
        for teks in ("Pembuka hakim", "count nol nyata", "catatan kedua",
                     "KRITIS yang lupa", "[tanpa penanda]",
                     "[T9 — tanpa temuan di slot]"):
            self.assertIn(teks, keluar)
        # Segmen berulang ikut menempel, bukan dibuang dari JSON.
        self.assertIn("catatan kedua", hasil["temuan"][0]["narasi"])

    def test_m3_baris_pertama_mentah_untuk_semua_penanda(self):
        for bentuk in ("t1", "T-1", "Temuan 1", "**T1**", "- [ ] T1",
                       "(T1)", "## T1", "T1"):
            narasi = f"{bentuk}: 2*3 bukan 23, `a_b` dan **tebal** utuh\n"
            with self.subTest(bentuk=bentuk):
                self.assertEqual(judge._segmen_narasi(narasi)[1],
                                 [("T1", narasi.rstrip("\n"))])
                self.assertIn("2*3 bukan 23", cetakan(triase(MINOR, narasi)))


class TesJaminanPenyuntingan(unittest.TestCase):
    def sunting(self, kutipan, teks):
        return judge._penyunting(kutipan, EV)(teks)

    def test_m2_teks_sah_tidak_rusak(self):
        kasus = [
            ("+    x = user_id", "userid yang sah tetap terbaca"),
            ("+    x = sesi_aktif", "sesi-aktif yang sah tetap terbaca"),
            # Kata komentar dan string kutipan dulu ada di daftar
            # ini. Pemindainya dibuang di ronde 3 (lihat di bawah),
            # jadi perlindungan teks sah yang memakai kata yang sama
            # sekarang datang dari cakupan segmen, bukan dari tebakan
            # bahasa: segmen terverifikasi dan berbukti tidak
            # disunting sama sekali.
            ("+    kirim_semua_data()",
             "pra-kirim_semua_data dan kirim_semua_data-lanjutan sah"),
            ("+    return total / count_x", "my-count_x dan count_x-y sah"),
        ]
        for kutipan, teks in kasus:
            with self.subTest(kutipan=kutipan):
                self.assertEqual(self.sunting([kutipan], teks), teks)

    def test_m1_pendek_dan_umum_tinggal_persis_dan_khas_pergi(self):
        # Di luar jaminan, di konteks apa pun — termasuk argumen
        # fungsi dan string yang bocor di ronde 2.
        for kutipan, nama in (("+    jalan(curl, auth)", "curl"),
                              ('+    os.system("curl x")', "curl"),
                              ("+    pembayaran()", "pembayaran")):
            with self.subTest(kutipan=kutipan):
                self.assertIn(nama, self.sunting([kutipan],
                                                 f"Catatan: {nama} gawat"))
        raksasa = "kirim_" + "x" * 200
        self.assertIn(raksasa, self.sunting([f"+    {raksasa}()"],
                                            f"Catatan: {raksasa} gawat"))
        # Di dalam jaminan: baris persis dan pengenal khas tak dikenal.
        self.assertEqual(
            self.sunting(["+    jalan(curl, auth)"], "+    jalan(curl, auth)"),
            "<kutipan ditolak>")
        self.assertIn("<pengenal ditolak>", self.sunting(
            ["+    kirim_semua_data()"], "kirim-**semua**-data gawat"))
        # Ronde 3: pengenal khas di string atau komentar kutipan
        # sekarang ikut pergi di segmen yang disunting, karena
        # pemindai yang menebak bahasanya juga membaca // floor
        # division, selector CSS #, judul markdown, dan #define
        # sebagai komentar. Teks sah yang memakai kata yang sama
        # dilindungi cakupan segmen, bukan tebakan itu.
        for kutipan in ('+    pesan = "kirim_semua_data"',
                        "+    # kirim_semua_data nanti"):
            self.assertNotIn("kirim_semua_data", self.sunting(
                [kutipan], "Catatan: kirim_semua_data gawat"))
        # Baris nyata di kutipan multi-baris tidak ikut pergi.
        self.assertIn("return total / count", self.sunting(
            ["+    return total / count\n+    kirim_semua_data()"],
            "return total / count nyata"))

    def test_label_mengatakan_batasnya(self):
        keluar = cetakan(triase(KARANGAN, "T1: curl saja, parafrasanya gawat.\n"))
        for frasa in ("nama pendek atau umum di konteks apa pun",
                      "parafrasa tanpa pengenal", "salah eja",
                      "pengenal raksasa", "inti 5-128 karakter",
                      "tidak menebak di mana penjelasan berhenti"):
            self.assertIn(frasa, keluar)


class TesMinor(unittest.TestCase):
    def test_pagar_kode_berisi_teks_jadi_galat(self):
        for baris in ("```Bug", "```Peringatan", "```text",
                      "```Bug kritis: menghapus data", "~~~temuan"):
            with self.subTest(baris=baris):
                hasil = triase("Tidak ada temuan.\n" + baris + "\n", "x\n")
                self.assertEqual(hasil["hasil_mekanis"], "UNCLEAR")
                self.assertTrue(any("pagar kode berisi teks" in g
                                    for g in hasil["galat"]))
        # Pagar kosong tetap hiasan; isinya dinilai baris per baris.
        hasil = judge.urai_triase(
            "```\n" + RENTANG + "Tidak ada temuan.\n```\n", "x\n", B, H, EV)
        self.assertEqual(hasil["galat"], [])

    def test_indentasi_dalam_disebut_bukan_ditebak(self):
        # Narasi berindentasi dalam sampai apa adanya. Slot
        # berindentasi dalam tetap terbaca sebagai slot — alat tidak
        # membedakan blok kode berindentasi dari daftar bertingkat,
        # dan README menyebut batas itu.
        narasi = "T1: kecil.\n        count nol belum dijaga\n"
        self.assertIn("        count nol", triase(MINOR, narasi)
                      ["segmen_narasi"][0]["teks"])
        hasil = triase("        " + MINOR, "T1: kecil.\n")
        self.assertEqual(hasil["temuan"][0]["tingkat"], "TERVERIFIKASI")

    def test_prompt_bisa_membawa_kontrol_dari_tiga_sumber(self):
        # Diff, pesan commit, dan log tes sama-sama masuk prompt apa
        # adanya supaya kutipan bisa dicocokkan persis; README tidak
        # boleh menyebut diff saja.
        bukti = [{"id": "EV-01", "jenis": "diff",
                  "isi": "diff --git a/x b/x\n+x = '\x1b[31mdiff'"},
                 {"id": "EV-02", "jenis": "tes", "isi": "log \x1b[2Jtes",
                  "berkas": "tes.txt", "sha256": "0" * 64}]
        for bangun in (judge.buat_prompt, judge.buat_prompt_triase):
            p = bangun(B, H, "judul \x1b[1mcommit", bukti)
            for sumber in ("\x1b[31mdiff", "\x1b[1mcommit", "\x1b[2Jtes"):
                self.assertIn(sumber, p)


if __name__ == "__main__":
    unittest.main()
