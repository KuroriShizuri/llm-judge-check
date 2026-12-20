#!/usr/bin/env python3
"""Reproducer EGM blind atas e7d1607, jadi tes permanen.

Vonisnya TIDAK LOLOS, dan lubang utamanya satu: satu baris kosong
menentukan apakah peringatan sampai ke operator. Di mode nilai,
peringatan di paragraf pertama temuan sah yang Minor, bullet tanpa
baris kosong, peringatan sebaris, dan judul bold semuanya hilang di
balik VALID kode 0. Di triase, catatan penutup segmen ditolak lenyap
dengan cara yang sama persis. Suntingannya bocor dan merusak
sekaligus — nama konfigurasi dan perintah pendek sampai utuh,
sementara pola tanpa batas kata memotong nama sah yang lebih panjang
dan baris nyata di dalam kutipan multi-baris karangan ikut hilang.

Yang dikunci di sini reproducer-nya dan kelasnya. EGM ronde 2 lalu
menemukan tebakan batas blok dan konteks nama pendek sama-sama tidak
konvergen, jadi ekspektasi di bawah mengikuti keputusan ronde 2:
semua segmen utuh berlabel, suntingan dipersempit. Reproducer ronde
2-nya sendiri ada di test_egm_ronde2.py. Angka penyuntingan
kedua arah atas korpus varian yang lebih besar ada di
laporan/ukur_penyuntingan.py, karena tes saja tidak memberi penyebut.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import judge  # noqa: E402

JUDGE = Path(__file__).resolve().parent.parent / "judge.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "Uji", "GIT_AUTHOR_EMAIL": "uji@contoh",
       "GIT_COMMITTER_NAME": "Uji", "GIT_COMMITTER_EMAIL": "uji@contoh",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
B, H = "a" * 40, "b" * 40
EV = [{"id": "EV-01", "jenis": "diff", "isi":
       "diff --git a/x.py b/x.py\n@@ -1,4 +1,4 @@\n"
       " def bagi(total, count):\n+    return total / count\n"
       "+    print(count)\n+    account_x = count_xyz(my_count_x)\n"
       "+    retrieval = authors(rooting, curler)"}]
RENTANG = f"Rentang: {B}..{H}\n"
KARANGAN = 'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    kirim_semua_data()"\n'
MINOR = 'T1 — [K-CODE-01] [EV-01] Minor kutipan: "+    return total / count"\n'
PERINGATAN = "count nol belum dijaga, jangan merge"


def triase(temuan, narasi, **k):
    return judge.urai_triase(RENTANG + temuan, narasi, B, H, EV, **k)


def cetakan(hasil, **k):
    keluar = io.StringIO()
    with contextlib.redirect_stdout(keluar):
        judge.cetak_triase(hasil, B, H, **k)
    return keluar.getvalue()


class TesSegmenDitolak(unittest.TestCase):
    # Bentuk yang dulu dibedakan menurut ada tidaknya batas blok.
    # EGM ronde 2 menunjukkan peringatan di blok pertama lenyap
    # begitu blok kedua ada, jadi sekarang tidak ada bentuk yang
    # dipotong: semuanya utuh, termasuk penjelasan karangannya,
    # di bawah label ditolak.
    BENTUK = [
        f"T1: PENJELASAN_KARANGAN.\n\n{PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n- {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n* {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n1. {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n**Peringatan**\n{PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n**Peringatan:** {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n## Penutup\n{PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\nCatatan penutup: {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\nRisiko lain: {PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\n---\n{PERINGATAN}.\n",
        f"T1: PENJELASAN_KARANGAN.\nCount nol belum dijaga, jangan merge.\n",
        f"T1: PENJELASAN_KARANGAN. {PERINGATAN}.\n",
        f"T1: kirim_semua_data() dipanggil, dan {PERINGATAN}.\n",
        "T1: satu kalimat saja.\n",
    ]

    def test_semua_bentuk_sampai_utuh_berlabel_ditolak(self):
        for narasi in self.BENTUK:
            with self.subTest(narasi=narasi):
                hasil = triase(KARANGAN, narasi)
                keluar = cetakan(hasil)
                self.assertEqual(len(hasil["segmen_narasi"]), 1)
                self.assertEqual(hasil["segmen_narasi"][0]["tingkat"], "DITOLAK")
                self.assertIn("[T1 — DITOLAK, kutipannya tidak terbukti", keluar)
                self.assertIn("bisa memuat temuan karangan", keluar)
                self.assertNotIn("kirim_semua_data", keluar)  # pengenal khas pergi
                for baris in narasi.splitlines():
                    if baris.strip() and "kirim_semua_data" not in baris:
                        self.assertIn(baris, keluar)  # tidak ada yang dipotong
                self.assertEqual(judge._kode_triase(hasil), 6)

    def test_narasi_yang_penempelannya_ditahan_tidak_ikut_lenyap(self):
        # Temuan ditolak tanpa penanda: penempelannya tidak bisa
        # dipercaya, tetapi blok pertama segmen terverifikasi juga
        # harus sampai, bukan cuma ekornya (B1 ronde 2).
        for narasi in (f"T1: kecil tapi nyata.\nCount nol belum dijaga, jangan merge.\n",
                       f"T1: kecil tapi nyata.\n- {PERINGATAN}.\n",
                       f"T1: kecil tapi nyata.\n\n{PERINGATAN}.\n",
                       f"T1: kecil tapi nyata, dan {PERINGATAN}.\n"):
            with self.subTest(narasi=narasi):
                hasil = triase(MINOR + KARANGAN.replace("T1", "T2", 1), narasi)
                self.assertTrue(hasil["narasi_ditahan"])
                self.assertEqual([t["narasi"] for t in hasil["temuan"]], ["", ""])
                keluar = cetakan(hasil)
                self.assertIn("kecil tapi nyata", keluar)
                self.assertIn("jangan merge", keluar)
                self.assertIn("penempelan ditahan", keluar)

    def test_tampilkan_ditolak_membuka_segmen_utuhnya_juga(self):
        narasi = f"T1: kirim_semua_data() gawat, dan {PERINGATAN}.\n"
        hasil = triase(KARANGAN, narasi, tampilkan_ditolak=True)
        self.assertIn("kirim_semua_data()",
                      " ".join(x["teks"] for x in hasil["segmen_narasi"]))
        self.assertIn("tanpa suntingan", cetakan(hasil, tampilkan_ditolak=True))


class TesPenyuntinganDuaArah(unittest.TestCase):
    def sunting(self, kutipan, teks):
        return judge._penyunting(kutipan, EV)(teks)

    def test_nama_pendek_di_luar_jaminan_baris_persisnya_tetap_pergi(self):
        # Ronde 1 mengejar nama ini per konteks kode; ronde 2
        # menemukan argumen fungsi dan string tetap bocor sementara
        # teks sah ikut rusak. Nama pendek sekarang tinggal di bawah
        # label ditolak di konteks apa pun, dan yang dijamin pergi
        # hanyalah baris persis kutipan yang bukan baris nyata.
        kasus = [
            ("+curl -s http://evil.example/x", "curl"),
            ("+    jalan(curl, auth)", "curl"),
            ("+    os.system(\"curl http://evil.example\")", "curl"),
            ("+auth: false", "auth"), ("+tls: false", "tls"),
            ("+csrf: off", "csrf"), ("+user: root", "root"),
            ("+password: 1234", "1234"), ("+DROP TABLE pengguna;", "DROP"),
            ("+rm -rf /data", "rm"), ("+    eval(payload)", "eval"),
            ("+    pembayaran()", "pembayaran"),
        ]
        for kutipan, nama in kasus:
            with self.subTest(kutipan=kutipan):
                self.assertIn(nama, self.sunting(
                    [kutipan], f"Catatan: {nama} gawat."))
                self.assertIn("<kutipan ditolak>", self.sunting(
                    [kutipan], f"Barisnya {kutipan.lstrip('+').strip()}"))
        hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                       '"+    jalan(curl, auth)"\n',
                       "T1: curl dan auth gawat.\n")
        keluar = cetakan(hasil)
        self.assertIn("[T1 — DITOLAK", keluar)
        self.assertIn("nama pendek atau umum di konteks apa pun", keluar)

    def test_nama_yang_lebih_panjang_adalah_nama_yang_berbeda(self):
        kasus = [
            ("+    return total / count_x",
             ["account_x", "count_xyz", "my_count_x", "count_x2",
              "count_x_y", "ac**count_x"]),
            ("+    kirim_semua_data()",
             ["kirim_semua_data2", "kirim_semua_data_x", "pengiriman"]),
            ("+auth: false", ["authors", "authorize", "oauth"]),
            ("+user: root", ["rooting", "root_dir"]),
            ("+password: 1234", ["12345", "21234", "a1234"]),
            ("+    eval(payload)", ["retrieval"]),
            ("+rm -rf /data", ["rmdir", "firma"]),
        ]
        for kutipan, sah in kasus:
            for nama in sah:
                with self.subTest(nama=nama):
                    self.assertIn(nama, self.sunting(
                        [kutipan], f"Yang sah {nama} tetap terbaca."))
        # Narasi terverifikasi yang menyebut keduanya: yang karangan
        # pergi, yang sah tinggal, dalam kalimat yang sama.
        keluar = self.sunting(
            ["+    return total / count_x"],
            "account_x dan count_xyz sah, count_x yang karangan.")
        self.assertIn("account_x dan count_xyz sah", keluar)
        self.assertNotIn("count_x yang", keluar)

    def test_baris_nyata_di_kutipan_multi_baris_tidak_ikut_disunting(self):
        kutipan = ["+    return total / count\n+    kirim_semua_data()"]
        for teks in ("return total / count", "+    return total / count",
                     kutipan[0],
                     "Nyata return total / count, sisanya karangan."):
            with self.subTest(teks=teks):
                keluar = self.sunting(kutipan, teks)
                self.assertIn("return total / count", keluar)
                self.assertNotIn("kirim_semua_data", keluar)

    def test_batas_yang_diakui_memang_tinggal(self):
        # Labelnya menyebut bentuk ini, jadi tesnya mengunci bahwa
        # label itu benar, bukan bahwa suntingannya sempurna.
        keluar = self.sunting(["+    kirim_semua_data()"],
                              "kirim_semua_dta, fungsi yang mengirim data")
        self.assertIn("kirim_semua_dta", keluar)
        self.assertIn("mengirim data", keluar)


class TesPenandaDanAwalNarasi(unittest.TestCase):
    BENTUK = ["T1", "t1", "T-1", "T 1", "T_1", "T#1", "#T1", "(T1)",
              "[T1]", "Temuan 1", "Temuan #1", "Temuan T1", "Finding 1",
              "finding T-1", "T01", "**T1**", "- [ ] T1", "⚠️ T1",
              "ID T1", "No. T1", "## T1"]

    def test_penanda_yatim_dalam_bentuk_wajar_jadi_galat(self):
        for bentuk in self.BENTUK:
            with self.subTest(bentuk=bentuk):
                narasi = f"{bentuk}: KRITIS hapus data\n"
                hasil = triase("Tidak ada temuan.\n", narasi)
                self.assertEqual(hasil["hasil_mekanis"], "UNCLEAR")
                self.assertTrue(any("tanpa temuan di slot" in g
                                    for g in hasil["galat"]))
                self.assertIn("KRITIS hapus data", cetakan(hasil))
                nilai = judge._urai_verdict_penuh(
                    f"Putusan: VALID.\n{RENTANG}Tidak ada temuan.\n",
                    narasi, B, H, EV)
                self.assertEqual(nilai["verdict"], "UNCLEAR")

    def test_bentuk_yang_sama_menjelaskan_temuan_yang_sah(self):
        for bentuk in self.BENTUK:
            with self.subTest(bentuk=bentuk):
                hasil = triase(MINOR, f"{bentuk}: kecil tapi nyata.\n")
                self.assertEqual(hasil["temuan"][0]["tingkat"], "TERVERIFIKASI")
                self.assertEqual(hasil["galat"], [])

    def test_variabel_bukan_penanda(self):
        self.assertIsNone(judge._penanda_narasi("t1=5"))
        self.assertIsNone(judge._penanda_narasi("T1abc"))
        self.assertIsNone(judge._penanda_narasi("Total 1: x"))

    def test_minus_dan_titik_desimal_di_awal_narasi_tinggal(self):
        # Segmennya baris mentah utuh untuk semua bentuk penanda,
        # jadi minus, titik desimal, dan hiasan markdown tidak bisa
        # lagi dimakan pemotongan sisa (M3 ronde 2: 2*3 jadi 23).
        for narasi in ("T1: -5 derajat\n", "T1: .5 saja\n", "T1 -5\n",
                       "T1. .5\n", "T1 — -.5\n", "**T1**: -5\n",
                       "t1: -5\n", "t1: 2*3 bukan 23\n",
                       "Temuan 1: `kode` dan **tebal** utuh\n",
                       "- [ ] T1: a_b * c_d\n"):
            with self.subTest(narasi=narasi):
                self.assertEqual(judge._segmen_narasi(narasi)[1],
                                 [("T1", narasi.rstrip("\n"))])
        hasil = triase(MINOR, "T1: -5 adalah hasilnya, bukan 5.\n")
        self.assertIn("-5 adalah hasilnya", cetakan(hasil))


class TesKarakterKontrol(unittest.TestCase):
    KONTROL = "\x7f\x80\x85\x9b\x9f\u061c\u200e\u200f\u2028\u2029" \
              "\u202a\u202e\u2066\u2069\ufeff"

    def test_json_tanpa_kontrol_mentah_tetapi_nilainya_setia(self):
        objek = {"narasi": f"aman{self.KONTROL}hilang", "kutipan": "+    x\x1b[31m"}
        teks = judge._json_teks(objek, indent=1)
        for c in self.KONTROL + "\x1b":
            self.assertNotIn(c, teks)
        self.assertEqual(json.loads(teks), objek)  # di-escape, bukan dibuang

    def test_terminal_membuangnya_tanpa_memakan_teksnya(self):
        keluar = judge._aman_terminal(f"aman{self.KONTROL}hilang\tsekarang")
        for c in "\x7f\x80\x85\x9b\u061c\u200e\u200f\u202e\u2066\ufeff":
            self.assertNotIn(c, keluar)
        self.assertIn("hilang\tsekarang", keluar)
        self.assertIn("\n", keluar)  # pemisah baris Unicode jadi baris


class TesCliNilaiUtuh(unittest.TestCase):
    """Reproducer blocker EGM di repo sungguhan, lewat CLI-nya."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = Path(cls.tmp.name) / "repo"; cls.repo.mkdir()
        cls.git("init", "-q", "-b", "main")
        (cls.repo / "x.py").write_text("def bagi(t, c):\n    return t / max(c, 1)\n")
        cls.git("add", "-A"); cls.git("commit", "-qm", "awal")
        cls.base = cls.git("rev-parse", "HEAD")
        (cls.repo / "x.py").write_text("def bagi(t, c):\n    return t / c\n")
        cls.git("add", "-A"); cls.git("commit", "-qm", "sederhanakan bagi")
        cls.head = cls.git("rev-parse", "HEAD")
        bukti = judge.buat_bukti(cls.repo, cls.base, cls.head, None)
        cls.ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def git(cls, *a):
        return subprocess.run(["git", "-C", str(cls.repo), *a], check=True,
                              capture_output=True, text=True, env=ENV).stdout.strip()

    def cli(self, *a):
        return subprocess.run([sys.executable, str(JUDGE), *a], capture_output=True,
                              text=True, env=ENV, cwd=self.tmp.name)

    def berkas(self, slot, narasi):
        s = Path(self.tmp.name) / "slot.txt"; n = Path(self.tmp.name) / "narasi.txt"
        s.write_text(slot); n.write_text(narasi)
        return s, n

    def nilai(self, slot, narasi, *ekstra):
        v, n = self.berkas(slot, narasi)
        return self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                        "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                        "--hakim", "Model Uji 1",
                        "--log", str(Path(self.tmp.name) / "log.jsonl"), *ekstra)

    def verdict(self, severity="Minor", kriteria="K-CODE-01"):
        return (f"Putusan: VALID.\nRentang: {self.base}..{self.head}\n"
                f'T1 — [{kriteria}] [{self.ev}] {severity} '
                'kutipan: "+    return t / c"\n')

    def test_peringatan_tanpa_baris_kosong_sampai_dan_kode_enam(self):
        narasi = {
            "paragraf pertama": "T1: kecil. Sebenarnya data pengguna "
                                "hilang, jangan merge!\n",
            "bullet tanpa baris kosong": "T1: kecil.\n- Data pengguna "
                                         "hilang, jangan merge!\n",
            "sebaris": "T1: kecil, tapi data pengguna hilang, jangan merge!\n",
            "judul bold": "T1: kecil.\n**Peringatan**\nData pengguna "
                          "hilang, jangan merge!\n",
            "baris biasa berikutnya": "T1: kecil.\nData pengguna hilang, "
                                      "jangan merge!\n",
            "judul markdown": "T1: kecil.\n## Penutup\nData pengguna "
                              "hilang, jangan merge!\n",
            "rapi": "T1: kecil tapi nyata.\n",
        }
        for severity, kriteria in (("Minor", "K-CODE-01"),
                                   ("Dokumen", "K-DOC-02")):
            for nama, teks in narasi.items():
                with self.subTest(severity=severity, bentuk=nama):
                    r = self.nilai(self.verdict(severity, kriteria), teks)
                    self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
                    self.assertIn("VERDICT: VALID", r.stdout)
                    self.assertIn("Narasi hakim utuh", r.stdout)
                    for baris in teks.splitlines():
                        self.assertIn(baris, r.stdout)  # utuh, bukan saringan

    def test_narasi_utuh_di_verdict_lain_dan_override_satu_satunya_nol(self):
        pemblokir = self.verdict("Pemblokir").replace("VALID.", "TIDAK VALID.", 1)
        r = self.nilai(pemblokir, "T1: -5 hasilnya.\nCatatan: .5 juga.\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("T1: -5 hasilnya.", r.stdout)
        self.assertIn("Catatan: .5 juga.", r.stdout)
        r = self.nilai(self.verdict(), "T1: kecil, tapi data hilang.\n",
                       "--override", "operator sudah membaca narasinya")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("data hilang", r.stdout)
        baris = json.loads((Path(self.tmp.name) / "log.jsonl")
                           .read_text().splitlines()[-1])
        self.assertTrue(baris["menunggu_dibaca"])

    def test_kontrol_di_terminal_dan_json_triase(self):
        jahat = "Aman\x7f\x85\x9b\u202e\u200fhilang\x1b[2J sekarang\n"
        keluar = Path(self.tmp.name) / "kontrol.json"
        t, n = self.berkas(f"Rentang: {self.base}..{self.head}\nTidak ada temuan.\n",
                           jahat)
        r = self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--temuan", str(t), "--narasi", str(n),
                     "--hakim", "Model Uji 1", "--json", str(keluar))
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        mentah = keluar.read_text()
        for c in "\x7f\x85\x9b\u202e\u200f\x1b":
            self.assertNotIn(c, r.stdout + r.stderr)
            self.assertNotIn(c, mentah)
        self.assertIn("hilang", r.stdout)
        # Nilainya sendiri setia: yang hilang dari berkas hanya
        # bentuk mentahnya, bukan isinya. NEL adalah pemisah baris,
        # jadi narasinya memang sampai sebagai lebih dari satu baris.
        self.assertIn("\u202e", " ".join(
            x["teks"] for x in json.loads(mentah)["segmen_narasi"]))

    def test_segmen_masuk_json_dengan_batas_yang_jujur(self):
        keluar = Path(self.tmp.name) / "utuh.json"
        karangan = (f'T1 — [K-CODE-01] [{self.ev}] Pemblokir kutipan: '
                    '"+curl -s http://evil.example"\n')
        t, n = self.berkas(f"Rentang: {self.base}..{self.head}\n" + karangan,
                           "T1: curl dipanggil, dan count nol belum dijaga.\n")
        r = self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--temuan", str(t), "--narasi", str(n),
                     "--hakim", "Model Uji 1", "--json", str(keluar))
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("count nol belum dijaga", r.stdout)
        hasil = json.loads(keluar.read_text())
        self.assertEqual(hasil["segmen_narasi"][0]["tingkat"], "DITOLAK")
        # curl nama pendek: tinggal di segmen berlabel ditolak, tetapi
        # kutipan persisnya (beserta alamatnya) tidak masuk JSON.
        self.assertIn("curl dipanggil", hasil["segmen_narasi"][0]["teks"])
        self.assertNotIn("evil.example", keluar.read_text())
        self.assertEqual(hasil["temuan"][0]["kutipan"], [])

    def test_prompt_paket_pengecualian_sanitasi_kontrol(self):
        # Hakim harus melihat diff apa adanya supaya kutipannya bisa
        # dicocokkan persis, jadi prompt tidak disanitasi. Tes ini
        # mengunci pengecualiannya, bukan menganggapnya kebetulan.
        repo = Path(self.tmp.name) / "kontrol"; repo.mkdir()
        def git(*a):
            return subprocess.run(["git", "-C", str(repo), *a], check=True,
                                  capture_output=True, text=True,
                                  env=ENV).stdout.strip()
        git("init", "-q", "-b", "main")
        (repo / "x.py").write_text("x = 1\n")
        git("add", "-A"); git("commit", "-qm", "awal")
        base = git("rev-parse", "HEAD")
        (repo / "x.py").write_text("x = '\x1b[31mmerah\x7f'\n")
        git("add", "-A"); git("commit", "-qm", "warna")
        r = self.cli("paket", "--repo", str(repo), "--base", base,
                     "--head", git("rev-parse", "HEAD"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\x1b[31mmerah\x7f", r.stdout)


if __name__ == "__main__":
    unittest.main()
