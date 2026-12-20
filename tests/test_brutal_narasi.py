#!/usr/bin/env python3
"""Tiga temuan uji brutal triase 20 Desember 2026, jadi tes permanen.

Serangannya ada di laporan uji brutal; yang dikunci di sini adalah
reproducer-nya dan varian yang mewakili kelasnya, bukan daftar
bentuk yang kebetulan dicoba hari itu:

1. Mode nilai tidak mencetak narasi, jadi nihil di slot plus
   peringatan asli di narasi keluar VALID kode 0 senyap.
2. Penyuntingan kutipan ditolak bekerja pada string persis, jadi
   18 dari 22 cara hakim ceroboh menyebut ulang nama karangannya
   sampai ke operator di bawah label "kutipan disunting".
3. Kode 0 berdampingan dengan peringatan yang tercetak di triase,
   dan karakter kontrol narasi tercetak mentah ke terminal.

Kasus jinaknya sama pentingnya dengan serangannya: kata yang memang
ada di diff tidak boleh disunting dan parafrasa peringatan hakim harus
tetap sampai ke operator. Dua ekspektasi di berkas ini berubah sesudah
EGM blind atas e7d1607, dan alasannya ditulis di tesnya sendiri:
nama yang lebih panjang sekarang nama yang berbeda, dan setiap VALID
yang membawa narasi keluar 6. Reproducer EGM itu ada di
test_egm_narasi.py. Ronde 3 mengubah dua lagi, juga dengan alasannya
di tesnya: spasi bukan hiasan, dan segmen terverifikasi tidak
disunting. Reproducer-nya ada di test_egm_ronde3.py.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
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
       "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,4 +1,4 @@\n"
       " def bagi(total, count):\n-    return total / max(count, 1)\n"
       "+    return total / count\n+    print(count)\n+    print(count)"},
      {"id": "EV-02", "jenis": "diff", "isi":
       "diff --git a/y.py b/y.py\n@@ -1 +1 @@\n+    hapus_semua_baris()"}]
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


class TesPenyuntinganPengenal(unittest.TestCase):
    # Varian serangan aslinya yang hiasannya bukan spasi, ditambah
    # bentuk sekelas yang tidak dicoba hari itu. Semuanya satu kelas:
    # huruf inti pengenalnya sama, hiasan bukan-spasi di antaranya
    # bebas sampai batasnya.
    VARIAN = [
        "kirim_semua_data()", "kirim_**semua**_data()", r"kirim\_semua\_data()",
        "kirim_semua_data ()", "KIRIM_SEMUA_DATA()", "kirim-semua-data()",
        "kirim_\u200bsemua_data()", "`kirim_semua_data()`",
        "**kirim_semua_data()**", "kirim_*semua*_data()",
        "kirim_~~semua~~_data()", "kirim_<b>semua</b>_data()",
        "kirim_semua_data( )", "kirim_semua_data  ()",
        "fungsi kirim_semua_data", "kirim_semua_data\n()",
        "kirim_semua_\ndata()",
        "kirim_semua_data\u200b()", "(kirim_semua_data)()", "kirim_semua_data()!",
        "kirim.semua.data()", "kirim::semua::data", "_kirim_semua_data",
        "kirimsemuadata",
        "Kirim_Semua_Data", "kirim_<!--x-->semua_data",
        "kirim_&shy;semua_data", "kirim&#95;semua&#95;data",
        'kirim<span class="x">semua</span>_data', "kirim__semua__data",
        "[kirim_semua_data](x)",
        # Bentuk ber-spasi dulu ada di daftar ini: "kirim semua
        # data", NBSP, "kirim - semua - data", newline telanjang,
        # "KIRIM semua-DATA", huruf renggang. EGM ronde 3 menunjukkan
        # harga memasukkannya: pola yang menangkapnya juga menelan
        # frasa sah yang sama katanya, "jangan merge" dan "total /
        # count" termasuk. Spasi sekarang bukan hiasan, bentuk itu
        # tinggal di bawah label segmennya, dan tes kedua arahnya ada
        # di test_egm_ronde3.py. Sambungan baris yang digantung _
        # atau - tetap pergi, karena prosa terlipat tidak
        # menggantungkan katanya begitu.
        # kirim_semua_data_x dan kirim_semua_data2 dulu ada di daftar
        # ini. EGM menunjukkan harga memasukkannya: pola tanpa batas
        # kata yang menangkap keduanya juga memotong account_x dan
        # count_xyz yang sah. Nama yang lebih panjang sekarang nama
        # yang berbeda, dan tes arah rusaknya ada di test_egm_narasi.py.
        r"kirim_semua_\ndata()", r"kirim\u005fsemua_data",
        "kirim%5Fsemua%5Fdata", "kirim\x1b[31m_semua_data\x1b[0m",
    ]

    def test_varian_di_ekor_dan_pembuka_tidak_sampai_ke_operator(self):
        for v in self.VARIAN:
            for letak, narasi in (("ekor", f"T1: x\n\nCatatan: {v} gawat\n"),
                                  ("pembuka", f"{v} gawat\nT1: x\n")):
                with self.subTest(letak=letak, varian=v):
                    hasil = triase(KARANGAN, narasi)
                    self.assertNotIn("kirim", cetakan(hasil).lower())
                    # JSON membawa bidang yang sama, jadi bidangnya
                    # sendiri yang harus bersih, bukan cuma cetakannya.
                    self.assertNotIn("kirim", " ".join(
                        x["teks"] for x in hasil["segmen_narasi"]).lower())

    def test_rujukan_silang_temuan_sah_tidak_disunting(self):
        # Tes ini dulu menuntut kebalikannya. EGM ronde 3 menunjukkan
        # harga menuntutnya: suntingan yang sama menghapus "jangan
        # merge", ZeroDivisionError, dan "seharusnya return None"
        # dari segmen terverifikasi, hanya karena kata itu kebetulan
        # ada di kutipan karangan segmen sebelah. Peringatan sah
        # lebih berharga daripada menyembunyikan rujukan silang, jadi
        # rujukannya tinggal dan labelnya bilang itu bukan bukti.
        hasil = triase(MINOR + KARANGAN.replace("T1", "T2", 1),
                       "T1: kecil, tapi kirim_**semua**_data jauh lebih gawat.\n"
                       "T2: kirim_semua_data-nya gawat\n")
        segmen = {x["id"]: x for x in hasil["segmen_narasi"]}
        self.assertIn("kirim_**semua**_data jauh lebih gawat",
                      segmen["T1"]["teks"])
        self.assertFalse(segmen["T1"]["disunting"])
        self.assertNotIn("kirim", segmen["T2"]["teks"])
        keluar = cetakan(hasil)
        self.assertIn("lebih berharga daripada menyembunyikan rujukan "
                      "silang", keluar)
        self.assertIn("[T1 — TERVERIFIKASI, tidak disunting]", keluar)

    def test_bentuk_nama_lain_dari_pengenal_yang_sama(self):
        # CamelCase di kutipan, snake_case di narasi: inti hurufnya sama.
        hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                       '"+    kirimSemuaData()"\n',
                       "T1: x\n\nkirim_semua_data dan KIRIMSEMUADATA\n")
        self.assertNotIn("kirim", cetakan(hasil).lower())

    def test_nama_panggilan_pendek_di_luar_jaminan_tetap_berlabel(self):
        # EGM ronde 2: eval sebagai nama pendek tidak lagi dikejar per
        # konteks, karena konteks berikutnya selalu bocor dan teks sah
        # ikut rusak. Ia tinggal di bawah label ditolak; baris persis
        # kutipannya yang pergi.
        hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "eval(x)"\n',
                       "T1: eval(x)\n\neval saja sudah gawat, tetapi retrieval biasa "
                       "tetap terbaca.\n")
        ekor = " ".join(x["teks"] for x in hasil["segmen_narasi"])
        self.assertIn("eval saja", ekor)
        self.assertIn("<kutipan ditolak>", ekor)
        self.assertIn("DITOLAK", hasil["segmen_narasi"][0]["label"])
        self.assertIn("retrieval biasa tetap terbaca", ekor)

    def test_parafrasa_peringatan_tetap_sampai(self):
        # Ini bukan kebocoran. Parafrasa adalah peringatan hakim,
        # bukan bukti, dan menyembunyikannya lebih berbahaya daripada
        # mencetaknya di bawah label yang jujur.
        hasil = triase(KARANGAN,
                       "T1: x\n\nCatatan: fungsi itu mengirim seluruh basis "
                       "data ke penyerang.\n")
        keluar = cetakan(hasil)
        self.assertIn("mengirim seluruh basis data ke penyerang", keluar)
        self.assertIn("parafrasa tanpa pengenal", keluar)

    def test_kata_yang_ada_di_diff_tidak_disunting(self):
        hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                       '"+    return total / count_x"\n',
                       "T1: x\n\nreturn total dibagi count, print(count) juga "
                       "ada, bagi itu nyata, count_x yang karangan.\n")
        ekor = " ".join(x["teks"] for x in hasil["segmen_narasi"])
        for nyata in ("return", "total", "count,", "print(count)", "bagi"):
            self.assertIn(nyata, ekor)
        self.assertNotIn("count_x", ekor)
        self.assertNotIn("count x", ekor)

    def test_kutipan_nyata_yang_ditolak_tidak_disunting(self):
        # Duplikat persis ditolak, tetapi barisnya nyata; menyuntingnya
        # akan merusak narasi temuan sah yang mengutip baris yang sama.
        hasil = triase(MINOR + MINOR.replace("T1", "T2", 1),
                       "T1: baris return total / count itu kecil.\nT2: sama\n")
        self.assertEqual([t["tingkat"] for t in hasil["temuan"]],
                         ["TERVERIFIKASI", "DITOLAK"])
        self.assertIn("return total / count", hasil["temuan"][0]["narasi"])
        # Satu kutipan nyata di samping satu karangan: yang nyata tinggal.
        hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                       '"+    return total / count" '
                       'kutipan: "+    kirim_semua_data()"\n',
                       "T1: x\n\nreturn total / count nyata, "
                       "kirim_semua_data tidak.\n")
        ekor = " ".join(x["teks"] for x in hasil["segmen_narasi"])
        self.assertIn("return total / count nyata", ekor)
        self.assertNotIn("kirim", ekor)

    def test_tampilkan_ditolak_membuka_suntingannya(self):
        narasi = "T1: x\n\nkirim_**semua**_data() gawat\n"
        hasil = triase(KARANGAN, narasi, tampilkan_ditolak=True)
        self.assertIn("kirim_**semua**_data()",
                      " ".join(x["teks"] for x in hasil["segmen_narasi"]))
        keluar = cetakan(hasil, tampilkan_ditolak=True)
        self.assertIn("kirim_semua_data", keluar)       # kutipan aslinya
        self.assertIn("tanpa suntingan", keluar)        # labelnya ikut jujur

    def test_pengenal_raksasa_dan_ribuan_token_tidak_menggantung(self):
        # Hakim yang masuk loop pengulangan bisa menulis kutipan
        # 100 ribu huruf; pola suntingan untuk token sepanjang itu
        # butuh semenit untuk dikompilasi sebelum dipotong.
        for kutipan, narasi in (
                ("x" * 100000, "T1: x\n"),
                (" ".join(f"pengenal_{i}_karangan" for i in range(2000)),
                 "T1: x\n\n" + "kata biasa " * 5000)):
            mulai = time.time()
            hasil = triase('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: '
                           f'"{kutipan}"\n', narasi)
            self.assertEqual(hasil["temuan"][0]["tingkat"], "DITOLAK")
            self.assertLess(time.time() - mulai, 10)

    def test_segmen_berpenanda_berulang_tidak_lenyap(self):
        hasil = triase(KARANGAN,
                       "T1: karangan.\nT1: count nol belum dijaga, jangan merge.\n")
        self.assertIn("count nol belum dijaga", cetakan(hasil))
        self.assertEqual(judge._kode_triase(hasil), 6)

    def test_segmen_utuh_tetap_sampai_saat_narasi_per_temuan_ditahan(self):
        # Temuan ditolak tanpa penanda membuat penempelan narasi tidak
        # bisa dipercaya, tetapi peringatan di ekor segmen yang ada
        # tidak boleh ikut lenyap karenanya.
        hasil = triase(MINOR + KARANGAN.replace("T1", "T2", 1),
                       "T1: kecil.\n\nCount nol belum dijaga, jangan merge.\n")
        self.assertTrue(hasil["narasi_ditahan"])
        self.assertIn("Count nol belum dijaga", cetakan(hasil))


class TesKodeTriase(unittest.TestCase):
    def test_tiga_keadaan_yang_dulu_nol_sekarang_enam(self):
        kasus = [
            ("nihil berperingatan", "Tidak ada temuan.\n",
             "Data pengguna hilang, jangan merge!\n"),
            ("semua ditolak", KARANGAN, "T1: x\n"),
            ("ditolak plus peringatan", KARANGAN,
             "T1: x\n\nCount nol belum dijaga, jangan merge.\n"),
            # Nihil jinak juga 6: mesin tidak bisa membedakan satu
            # kalimat "diperiksa" dari satu kalimat peringatan, dan
            # mengaku bisa adalah persis lubang yang ditutup di sini.
            ("nihil jinak", "Tidak ada temuan.\n", "Diperiksa semuanya.\n"),
        ]
        for nama, temuan, narasi in kasus:
            with self.subTest(nama=nama):
                hasil = triase(temuan, narasi)
                self.assertEqual(judge._kode_triase(hasil), 6)
                self.assertTrue(hasil["menunggu_dibaca"])

    def test_kode_daftar_yang_lebih_kuat_menang(self):
        # 5 dan 4 sudah menyuruh operator membaca keluaran yang sama;
        # narasi dan temuan ditolaknya ada di sana, tidak perlu kode baru.
        hasil = triase(MINOR + KARANGAN.replace("T1", "T2", 1),
                       "Pembuka yang harus dibaca.\nT1: kecil\nT2: y\n")
        self.assertEqual(judge._kode_triase(hasil), 5)
        self.assertIn("Pembuka yang harus dibaca", cetakan(hasil))
        berbukti = 'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: " def bagi(total, count):"\n'
        hasil = triase(berbukti + KARANGAN.replace("T1", "T2", 1),
                       "T1: konteks\nT2: y\n")
        self.assertEqual(judge._kode_triase(hasil), 4)
        self.assertEqual(judge._kode_triase(triase(MINOR, "T1: kecil\n")), 5)
        self.assertEqual(judge._kode_triase(
            triase("Tidak ada temuan.\nBug kritis\n", "x\n")), 3)

    def test_penutup_sopan_tetap_tidak_dihukum(self):
        hasil = triase("Tidak ada temuan.\nTerima kasih, semoga membantu.\n",
                       "Diperiksa semuanya.\n")
        self.assertEqual(hasil["galat"], [])
        self.assertEqual(hasil["hasil_mekanis"], "TANPA-TEMUAN-TERVERIFIKASI")


class TesCliNarasi(unittest.TestCase):
    """Reproducer CLI laporan brutal, di repo sungguhan."""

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

    def triase_cli(self, slot, narasi, *ekstra):
        t, n = self.berkas(f"Rentang: {self.base}..{self.head}\n" + slot, narasi)
        return self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                        "--head", self.head, "--temuan", str(t), "--narasi", str(n),
                        "--hakim", "Model Uji 1", *ekstra)

    def verdict(self, isi, putusan="VALID"):
        return f"Putusan: {putusan}.\nRentang: {self.base}..{self.head}\n" + isi

    def minor(self):
        return f'T1 — [K-CODE-01] [{self.ev}] Minor kutipan: "+    return t / c"\n'

    def test_nihil_berperingatan_tidak_lagi_valid_senyap(self):
        r = self.nilai(self.verdict("Tidak ada temuan.\n"),
                       "Sebenarnya data pengguna hilang, jangan merge!\n")
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("VERDICT: VALID", r.stdout)   # slotnya memang nihil
        self.assertIn("data pengguna hilang, jangan merge!", r.stdout)
        self.assertIn("tidak dinilai, baca sendiri", r.stdout)
        baris = json.loads((Path(self.tmp.name) / "log.jsonl")
                           .read_text().splitlines()[-1])
        self.assertEqual((baris["kode_keluar"], baris["menunggu_dibaca"]), (6, True))

    def test_penanda_tanpa_temuan_di_slot_galat_di_nilai(self):
        for slot, narasi in (
                ("Tidak ada temuan.\n", "T1: KRITIS hapus data\n"),
                ("Tidak ada temuan.\n", "**T1**: KRITIS hapus data\n"),
                (self.minor(), "T1: kecil.\nT2: KRITIS hapus data\n")):
            with self.subTest(narasi=narasi):
                r = self.nilai(self.verdict(slot), narasi)
                self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
                self.assertIn("UNCLEAR", r.stdout)
                self.assertIn("tanpa temuan di slot", r.stdout)
                self.assertIn("KRITIS hapus data", r.stdout)  # tetap dicetak

    def test_narasi_di_luar_temuan_sah_dan_yang_rapi_sama_sama_kode_enam(self):
        for narasi in ("Data hilang, jangan merge!\nT1: kecil.\n",
                       "T1: kecil.\n\nCatatan: data hilang, jangan merge.\n",
                       "T1: kecil.\n## Penutup\ndata hilang, jangan merge.\n",
                       "T1: kecil.\nT1: sebenarnya data hilang\n"):
            with self.subTest(narasi=narasi):
                r = self.nilai(self.verdict(self.minor()), narasi)
                self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
                self.assertIn("data hilang", r.stdout.lower())
        # Yang rapi dulu keluar 0. EGM menunjukkan kerapiannya tidak
        # bisa dibuktikan mesin: peringatan sebaris di paragraf yang
        # sama persis berbentuk seperti penjelasan ini.
        r = self.nilai(self.verdict(self.minor()), "T1: kecil tapi nyata.\n")
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("T1: kecil tapi nyata.", r.stdout)

    def test_override_tetap_nol_tetapi_narasinya_tercetak(self):
        r = self.nilai(self.verdict("Tidak ada temuan.\n"),
                       "Data pengguna hilang, jangan merge!\n",
                       "--override", "operator sudah membaca narasinya")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Data pengguna hilang", r.stdout)
        self.assertIn("OVERRIDE", r.stdout)

    def test_triase_enam_dan_json_tidak_bocor(self):
        karangan = (f'T1 — [K-CODE-01] [{self.ev}] Pemblokir kutipan: '
                    '"+    kirim_semua_data()"\n')
        keluar = Path(self.tmp.name) / "hasil.json"
        r = self.triase_cli(karangan,
                            "T1: x\n\nkirim_**semua**_data() gawat, dan count "
                            "nol belum dijaga.\n", "--json", str(keluar))
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertNotIn("kirim", r.stdout.lower())
        self.assertIn("count nol belum dijaga", r.stdout)
        hasil = json.loads(keluar.read_text())
        self.assertNotIn("kirim", keluar.read_text().lower())
        self.assertEqual(hasil["kode_keluar"], 6)
        self.assertTrue(hasil["menunggu_dibaca"])
        r = self.triase_cli(karangan, "T1: x\n\nkirim_**semua**_data() gawat\n",
                            "--tampilkan-ditolak")
        self.assertEqual(r.returncode, 6)
        self.assertIn("kirim_semua_data", r.stdout)
        self.assertIn("kirim_**semua**_data()", r.stdout)

    def test_karakter_kontrol_dibuang_dari_terminal_json_tetap_sah(self):
        jahat = "Aman\x1b[2J\x1b[Hdata\x08\x08\x08\x08hilang\x00\x07\x9b\tsekarang\n"
        keluar = Path(self.tmp.name) / "kontrol.json"
        for nama, r in (("triase", self.triase_cli(
                            "Tidak ada temuan.\n", jahat, "--json", str(keluar))),
                        ("nilai", self.nilai(self.verdict("Tidak ada temuan.\n"),
                                             jahat))):
            with self.subTest(mode=nama):
                self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
                for kontrol in ("\x1b", "\x08", "\x00", "\x07", "\x9b"):
                    self.assertNotIn(kontrol, r.stdout + r.stderr)
                self.assertIn("\t", r.stdout)          # tab tinggal
                self.assertIn("hilang", r.stdout)      # teksnya tidak ikut hilang
        # JSON tidak disentuh sanitasi terminal: json.dumps meng-escape
        # kontrolnya, jadi berkasnya sah dan isinya tetap setia.
        mentah = keluar.read_text()
        self.assertNotIn("\x1b", mentah)
        self.assertIn("\\u001b", mentah)
        self.assertEqual(json.loads(mentah)["kode_keluar"], 6)


if __name__ == "__main__":
    unittest.main()
