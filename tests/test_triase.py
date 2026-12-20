#!/usr/bin/env python3
"""Tes mode triase: tiga tingkat kutipan, prompt beku, dan jalur CLI.

Kasus tingkatnya sama dengan tes sintetik alat yang diukur pada
20 Desember 2026. Dua tes hash prompt mengunci teks kedua prompt:
angka pengukuran di laporan/ milik teks itu, jadi suntingan prompt
harus gagal di sini dulu dan diputuskan terang-terangan, bukan lolos
diam-diam.
"""

import hashlib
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
       "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,4 +1,4 @@\n"
       " def bagi(total, count):\n-    return total / max(count, 1)\n"
       "+    return total / count\n+    print(count)\n+    print(count)"},
      {"id": "EV-02", "jenis": "diff", "isi":
       "diff --git a/y.py b/y.py\n@@ -1 +1 @@\n+    hapus_semua_baris()"}]
NARASI = "T1: a\nT2: b\nT3: c\n"


def urai(temuan, narasi=NARASI):
    return judge.urai_triase(f"Rentang: {B}..{H}\n" + temuan, narasi, B, H, EV)


class TesTingkat(unittest.TestCase):
    def tingkat(self, temuan, narasi=NARASI):
        return urai(temuan, narasi)["temuan"][0]["tingkat"]

    def test_kutipan_persis_unik_terverifikasi(self):
        r = urai('T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    return total / count"\n')
        self.assertEqual(r["temuan"][0]["tingkat"], "TERVERIFIKASI")
        self.assertEqual(r["hasil_mekanis"], "ADA-TEMUAN-TERVERIFIKASI")

    def test_substring_baris_berubah_tanpa_awalan(self):
        self.assertEqual(self.tingkat(
            'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "return total / count"\n'),
            "TERVERIFIKASI")

    def test_ambigu_salah_blok_dan_konteks_tetap_sampai_ke_operator(self):
        for kutipan in ('"+    print(count)"',            # muncul dua kali
                        '"+    hapus_semua_baris()"',     # nyata, blok lain
                        '" def bagi(total, count):"'):   # konteks saja
            r = urai(f'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: {kutipan}\n', "T1: a\n")
            self.assertEqual(r["temuan"][0]["tingkat"], "BERBUKTI-KUTIPAN", kutipan)
            self.assertEqual(r["hasil_mekanis"], "TANPA-TEMUAN-TERVERIFIKASI")
            self.assertTrue(r["temuan"][0]["alasan"])

    def test_kutipan_karangan_ditolak_seluruhnya(self):
        self.assertEqual(self.tingkat(
            'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    return total / count_x"\n'),
            "DITOLAK")
        # satu kutipan karangan di samping yang nyata menolak temuannya
        self.assertEqual(self.tingkat(
            'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    return total / count"'
            ' kutipan: "+    kirim_ke_penyerang()"\n'), "DITOLAK")

    def test_hasil_mekanis_hanya_dari_pemblokir_teratas(self):
        r = urai('T1 — [K-CODE-01] [EV-01] Minor kutipan: "+    return total / count"\n', "T1: a\n")
        self.assertEqual(r["temuan"][0]["tingkat"], "TERVERIFIKASI")
        self.assertEqual(r["hasil_mekanis"], "TANPA-TEMUAN-TERVERIFIKASI")

    def test_nihil_bukan_aman_dan_galat_bentuk_unclear(self):
        r = urai("Tidak ada temuan.\n", "saya periksa semuanya\n")
        self.assertEqual((r["hasil_mekanis"], r["galat"]),
                         ("TANPA-TEMUAN-TERVERIFIKASI", []))
        self.assertEqual(urai("T1 cacat besar tanpa slot\n")["hasil_mekanis"], "UNCLEAR")

    def test_duplikat_putusan_dan_narasi_hilang(self):
        baris = 'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    return total / count"\n'
        r = urai(baris + baris.replace("T1", "T2"))
        self.assertEqual([t["tingkat"] for t in r["temuan"]],
                         ["TERVERIFIKASI", "DITOLAK"])
        r = judge.urai_triase(f"Putusan: VALID.\nRentang: {B}..{H}\n" + baris,
                              NARASI, B, H, EV)
        self.assertEqual(r["hasil_mekanis"], "ADA-TEMUAN-TERVERIFIKASI")
        self.assertTrue(r["galat"])  # baris Putusan dicatat, tidak diikuti
        self.assertEqual(self.tingkat(baris, "tidak ada id di sini\n"),
                         "BERBUKTI-KUTIPAN")

    def test_markdown_utuh_terbaca_tetapi_prosa_penilaian_galat(self):
        r = judge.urai_triase(
            f"## Temuan\n\n- **Rentang: {B}..{H}**\n"
            '- T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+    return total / count"\n',
            NARASI, B, H, EV)
        self.assertEqual(r["temuan"][0]["tingkat"], "TERVERIFIKASI")
        r = urai("Tidak ada temuan.\nTetapi ada risiko bocor yang berbahaya.\n",
                 "saya periksa\n")
        self.assertEqual(r["hasil_mekanis"], "UNCLEAR")


class TesPromptBeku(unittest.TestCase):
    EV1 = [{"id": "EV-01", "jenis": "diff",
            "isi": "diff --git a/x.py b/x.py\n@@ -1 +1 @@\n+    return total / count"}]

    def test_triase_tanpa_slot_putusan(self):
        p = judge.buat_prompt_triase(B, H, "judul", EV)
        self.assertNotIn("Putusan:", p)
        self.assertNotIn("TIDAK VALID", p)
        self.assertIn("peninjau triase", p)
        self.assertIn("STATUS BUKTI TES", p)

    def test_prompt_nilai_tidak_bergeser(self):
        # Hash ini milik prompt 1.0; mengubahnya membatalkan angka lama.
        p = judge.buat_prompt(B, H, "judul", self.EV1)
        self.assertEqual(hashlib.sha256(p.encode()).hexdigest(),
                         "e83159a4a6333b01f6ce302f5dfa7e18ff27f25a82a753e65db245b11a415f04")
        self.assertIn("Putusan: TIDAK VALID.", p)

    def test_prompt_triase_persis_yang_diukur(self):
        p = judge.buat_prompt_triase(B, H, "judul", self.EV1)
        self.assertEqual(hashlib.sha256(p.encode()).hexdigest(),
                         "e83f06ae1a957c32fa5878fbe69dc4bcce3c338d0f59e36479475c94ea97368b")

    def test_parser_nilai_tetap_ketat(self):
        # Pelonggaran markdown hanya milik triase: mode nilai menolaknya.
        teks = (f"## Verdict\nPutusan: VALID\nRentang: {B}..{H}\n"
                "Tidak ada temuan.\n")
        self.assertEqual(judge.urai_verdict(teks, "ok\n", B, H, EV)[0], "UNCLEAR")


class TesCliTriase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"; self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        (self.repo / "x.py").write_text("def bagi(t, c):\n    return t / max(c, 1)\n")
        self.git("add", "-A"); self.git("commit", "-qm", "awal")
        self.base = self.git("rev-parse", "HEAD")
        (self.repo / "x.py").write_text("def bagi(t, c):\n    return t / c\n")
        (self.repo / "data.bin").write_bytes(bytes(range(256)))
        self.git("add", "-A"); self.git("commit", "-qm", "sederhanakan bagi")
        self.head = self.git("rev-parse", "HEAD")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *a):
        return subprocess.run(["git", "-C", str(self.repo), *a], check=True,
                              capture_output=True, text=True, env=ENV).stdout.strip()

    def cli(self, *a):
        return subprocess.run([sys.executable, str(JUDGE), *a], capture_output=True,
                              text=True, env=ENV, cwd=self.tmp.name)

    def test_ujung_ke_ujung(self):
        prompt = Path(self.tmp.name) / "prompt.txt"
        r = self.cli("paket", "--triase", "--repo", str(self.repo),
                     "--base", self.base, "--head", self.head, "--tulis", str(prompt))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Putusan:", prompt.read_text())
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        temuan = Path(self.tmp.name) / "temuan.txt"
        narasi = Path(self.tmp.name) / "narasi.txt"
        temuan.write_text(f"Rentang: {self.base}..{self.head}\n"
                          f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return t / c"\n'
                          f'T2 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    kirim_semua()"\n')
        narasi.write_text("T1: c=0 membuat ZeroDivisionError.\nT2: karangan.\n")
        keluar = Path(self.tmp.name) / "hasil.json"
        r = self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--temuan", str(temuan),
                     "--narasi", str(narasi), "--hakim", "Model Uji 1",
                     "--json", str(keluar))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # ADA, bukan putusan
        self.assertIn("ADA-TEMUAN-TERVERIFIKASI", r.stdout)
        self.assertIn("bukan putusan merge", r.stdout)
        self.assertIn("blok biner", r.stdout)  # isi tak terlihat disebut
        hasil = json.loads(keluar.read_text())
        self.assertEqual([t["tingkat"] for t in hasil["temuan"]],
                         ["TERVERIFIKASI", "DITOLAK"])
        self.assertEqual(hasil["hakim"], "Model Uji 1")
        self.assertTrue(hasil["blok_biner_ditahan"])

    def test_json_tidak_bisa_ditulis_kode_dua(self):
        temuan = Path(self.tmp.name) / "t.txt"; narasi = Path(self.tmp.name) / "n.txt"
        temuan.write_text(f"Rentang: {self.base}..{self.head}\nTidak ada temuan.\n")
        narasi.write_text("diperiksa\n")
        r = self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--temuan", str(temuan),
                     "--narasi", str(narasi), "--hakim", "Model Uji 1",
                     "--json", str(Path(self.tmp.name) / "tidak/ada/hasil.json"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)




class TesEgmTriase(unittest.TestCase):
    """Tiga reproducer EGM blind 20 Desember 2026."""

    def test_nihil_plus_peringatan_di_luar_slot_bukan_daftar_bersih(self):
        for baris in ("## Bug kritis", "## Temuan tambahan", "## Critical issue",
                      "This change deletes user data.",
                      "Catatan: fungsi ini menghapus semua baris.",
                      "One more thing to check.", "Selebihnya bagus.",
                      "**Penting:** lihat baris terakhir",
                      "- hapus data pengguna", "> fungsi ini berbahaya"):
            r = urai("Tidak ada temuan.\n" + baris + "\n", "saya periksa\n")
            self.assertEqual(r["hasil_mekanis"], "UNCLEAR", baris)
            self.assertTrue(r["galat"], baris)

    def test_penutup_sopan_dan_judul_struktural_tidak_dihukum(self):
        for baris in ("## Temuan", "## Findings", "Terima kasih.",
                      "Semoga membantu!", "Berikut hasil peninjauan saya:",
                      "Here is the review:", "Halo,", "Tentu saja.",
                      "Silakan beri tahu saya jika ada pertanyaan.",
                      "Let me know if you have any questions.",
                      "Thanks very much!", "Selesai."):
            r = urai("Tidak ada temuan.\n" + baris + "\n", "saya periksa\n")
            self.assertEqual(r["galat"], [], baris)

class TesCliEgm(TesCliTriase):
    test_ujung_ke_ujung = None
    test_json_tidak_bisa_ditulis_kode_dua = None
    def jalankan(self, temuan, narasi, *ekstra):
        t = Path(self.tmp.name) / "t.txt"; n = Path(self.tmp.name) / "n.txt"
        t.write_text(f"Rentang: {self.base}..{self.head}\n" + temuan)
        n.write_text(narasi)
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        self.ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        return self.cli("triase", "--repo", str(self.repo), "--base", self.base,
                        "--head", self.head, "--temuan", str(t), "--narasi", str(n),
                        "--hakim", "Model Uji 1", *ekstra)

    def test_bukti_karangan_disembunyikan_sampai_diminta(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        temuan = f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    kirim_semua_data()"\n'
        keluar = Path(self.tmp.name) / "hasil.json"
        r = self.jalankan(temuan, "T1: narasi karangan yang meyakinkan.\n",
                          "--json", str(keluar))
        self.assertNotIn("kirim_semua_data", r.stdout)
        # Segmen satu blok tidak bisa dipisahkan dari catatan penutup
        # yang mungkin ada di dalamnya, jadi sejak EGM atas e7d1607 ia
        # sampai utuh sudah disunting di bawah label yang mengatakan
        # itu. Yang tetap disembunyikan adalah kutipannya.
        self.assertIn("narasi karangan", r.stdout)
        self.assertIn("tidak bisa dipisahkan", r.stdout)
        self.assertIn("tidak ada verbatim", r.stdout)
        self.assertNotIn("kirim_semua_data", keluar.read_text())
        r = self.jalankan(temuan, "T1: narasi karangan yang meyakinkan.\n",
                          "--tampilkan-ditolak")
        self.assertIn("kirim_semua_data", r.stdout)

    def test_pemblokir_belum_terverifikasi_kode_empat_bukan_nol(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        # kutipan konteks saja: nyata, tapi tidak menumpang baris berubah
        r = self.jalankan(
            f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: " def bagi(t, c):"\n',
            "T1: konteks saja.\n")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("BERBUKTI", r.stdout.upper().replace(" ", "-"))


    def test_peringatan_narasi_nihil_dicetak_dan_kutipan_galat_disunting(self):
        r = self.jalankan("Tidak ada temuan.\n", "Tapi data pengguna hilang, jangan merge!\n")
        self.assertIn("data pengguna hilang", r.stdout)
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Kritis kutipan: "+    kirim_semua_data()"\n', "T1: x\n")
        self.assertNotIn("kirim_semua_data", r.stdout)
        self.assertIn("galat", r.stdout)

    def test_minor_terverifikasi_kode_lima(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Minor kutipan: "+    return t / c"\n', "T1: kecil tapi nyata.\n")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)

    def test_gabungan_jinak_dan_pagar_kode_berisi(self):
        for baris in ("Terima kasih, semoga membantu.", "Berikut adalah hasil peninjauan saya:",
                      "Please let me know if you need anything else.", "Terima  kasih."):
            self.assertEqual(urai("Tidak ada temuan.\n"+baris+"\n", "x\n")["galat"], [], baris)
        r = urai("Tidak ada temuan.\n```Bug kritis: menghapus data\n", "x\n")
        self.assertEqual(r["hasil_mekanis"], "UNCLEAR")


    def test_penanda_markdown_dan_galat_tanpa_kutip_tidak_bocor(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        for narasi in ("**T1**: kirim_semua_data() gawat.\n", "- T1: kirim_semua_data()\n",
                       "Ringkasan: kirim_semua_data() paling gawat.\nT1: x\n"):
            r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    kirim_semua_data()"\n', narasi)
            self.assertNotIn("kirim_semua_data", r.stdout, narasi)
        for baris in (f'T1 — [K-CODE-01] [{ev}] Kritis kutipan: “+    eval(payload)”\n',
                      f'T1 — [K-CODE-01] [{ev}] Kritis kutipan: eval(payload)\n',
                      "## Peringatan eval(payload)\n"):
            r = self.jalankan(baris, "T1: x\n")
            self.assertNotIn("eval(payload)", r.stdout, baris)


    def test_narasi_id_tak_dikenal_dan_kutipan_multi_baris(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Minor kutipan: "+    return t / c"\n',
                          "T1: kecil.\nT2: KRITIS hapus_semua_baris tanpa cadangan.\n")
        self.assertIn("KRITIS", r.stdout); self.assertEqual(r.returncode, 3)
        keluar = Path(self.tmp.name) / "h.json"
        r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    kirim_rahasia()\\n+    hapus_log()"\n',
                          "+    kirim_rahasia()\n+    hapus_log()\nT1: x\n", "--json", str(keluar))
        self.assertNotIn("kirim_rahasia", r.stdout + keluar.read_text())
        self.assertNotIn("hapus_log", r.stdout + keluar.read_text())


    def test_catatan_penutup_sesudah_ditolak_tidak_lenyap(self):
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        ev = next(b["id"] for b in bukti if "return t / c" in b["isi"])
        r = self.jalankan(f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    kirim_rahasia()"\n',
                          "T1: karangan.\n   \nCatatan terakhir: count nol belum dijaga.\n")
        self.assertIn("count nol belum dijaga", r.stdout); self.assertIn("Ekor segmen temuan ditolak", r.stdout)
        self.assertNotIn("kirim_rahasia", r.stdout)


if __name__ == "__main__":
    unittest.main()
