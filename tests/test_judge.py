#!/usr/bin/env python3
"""Baterai ramping: inti parser, kutipan, git range nyata, override, log.

Jalankan: python3 -m unittest discover -s tests -v   (atau berkas ini langsung)
Setiap tes git membangun repo sungguhan di direktori sementara; tidak
ada fixture diff yang diketik tangan untuk jalur git.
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


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True,
                          capture_output=True, text=True, env=ENV).stdout.strip()


def buat_repo(akar):
    """Repo dua commit: hunk kode, hunk kedua berkas sama, berkas biner."""
    repo = Path(akar) / "repo"; repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / "hitung.py").write_text(
        "def rata(xs):\n    return sum(xs) / len(xs)\n\n\n"
        + "\n".join(f"# pengisi {i}" for i in range(20))
        + "\n\n\ndef sapa(nama):\n    return 'halo'\n")
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "awal")
    base = git(repo, "rev-parse", "HEAD")
    isi = (repo / "hitung.py").read_text()
    isi = isi.replace("    return sum(xs) / len(xs)",
                      "    total = sum(xs)\n    return total / len(xs)")
    isi = isi.replace("    return 'halo'", '    return f"halo {nama}"')
    (repo / "hitung.py").write_text(isi)
    (repo / "data.bin").write_bytes(bytes(range(256)))
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "rata dan sapa")
    return repo, base, git(repo, "rev-parse", "HEAD")


class Dasar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo, self.base, self.head = buat_repo(self.tmp.name)
        self.bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        self.kepala = f"Rentang: {self.base}..{self.head}\n"

    def tearDown(self):
        self.tmp.cleanup()

    def urai(self, verdict, narasi="T1: jelas. T2: jelas. T3: jelas.\n"):
        return judge.urai_verdict(verdict, narasi, self.base, self.head, self.bukti)

    def cli(self, *a, cwd=None, env=None):
        return subprocess.run([sys.executable, str(JUDGE), *a], capture_output=True,
                              text=True, env={**ENV, **(env or {})},
                              cwd=cwd or self.tmp.name)

    def ev_berisi(self, potongan):
        return next(b["id"] for b in self.bukti if potongan in b["isi"])


class TesGit(Dasar):
    def test_hunk_dan_biner_jadi_blok(self):
        # dua hunk hitung.py + satu bagian biner tanpa hunk
        self.assertEqual(len(self.bukti), 3)
        self.assertTrue(any("Binary files" in b["isi"] for b in self.bukti))

    def test_pohon_kerja_kotor_tidak_terbaca(self):
        (self.repo / "hitung.py").write_text("RACUN pohon kerja\n")
        (self.repo / "baru.py").write_text("RACUN belum commit\n")
        bukti = judge.buat_bukti(self.repo, self.base, self.head, None)
        self.assertNotIn("RACUN", "\n".join(b["isi"] for b in bukti))
        self.assertEqual([b["isi"] for b in bukti], [b["isi"] for b in self.bukti])

    def test_rev_pendek_dan_ref(self):
        b, h = judge.selesaikan_rentang(self.repo, self.base[:8], "main")
        self.assertEqual((b, h), (self.base, self.head))

    def test_diff_kosong_dan_rev_jelek_ditolak(self):
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "kosong")
        kosong = git(self.repo, "rev-parse", "HEAD")
        r = self.cli("paket", "--repo", str(self.repo), "--base", self.head, "--head", kosong)
        self.assertEqual(r.returncode, 2)
        r = self.cli("paket", "--repo", str(self.repo), "--base", "tidak-ada", "--head", self.head)
        self.assertEqual(r.returncode, 2)

    def test_prompt_utuh_tanpa_potong(self):
        r = self.cli("paket", "--repo", str(self.repo), "--base", self.base, "--head", self.head)
        self.assertEqual(r.returncode, 0)
        for wajib in ("MULAI PAKET", "AKHIR PAKET", f"Rentang: {self.base}..{self.head}",
                      "K-CODE-01", "ISI-BUKTI EV-01", "rata dan sapa", "Binary files"):
            self.assertIn(wajib, r.stdout)
        self.assertNotIn("K-CONF-01", r.stdout)


class TesParser(Dasar):
    def temuan(self, severity="Pemblokir", kriteria="K-CODE-01"):
        ev = self.ev_berisi("return total / len(xs)")
        return f'T1 — [{kriteria}] [{ev}] {severity} kutipan: "+    return total / len(xs)"\n'

    def test_valid_nihil(self):
        v, *_ = self.urai(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n",
                          "Diperiksa: diff dan tesnya.\n")
        self.assertEqual(v, "VALID")

    def test_pemblokir_menurunkan_tidak_valid(self):
        v, _, t, g = self.urai(f"Putusan: TIDAK VALID.\n{self.kepala}{self.temuan()}")
        self.assertEqual((v, len(t), g), ("TIDAK VALID", 1, []))

    def test_minor_saja_tetap_valid(self):
        v, *_ = self.urai(f"Putusan: VALID.\n{self.kepala}{self.temuan('Minor', 'K-DOC-02')}")
        self.assertEqual(v, "VALID")

    def test_pemblokir_menang_atas_prosa_dan_putusan_bohong(self):
        v, _, _, g = self.urai(
            f"Putusan: VALID.\n{self.kepala}{self.temuan()}Semoga membantu!\n")
        self.assertEqual(v, "TIDAK VALID")
        self.assertGreaterEqual(len(g), 2)  # prosa + putusan tak cocok tetap dicatat

    def test_prosa_tanpa_pemblokir_unclear(self):
        for jahat in ("## Ringkasan\n", "- T1 pemblokir\n", "SELESAI\n",
                      '{"putusan": "VALID"}\n', "Tidak ada temuan. Bagus!\n"):
            v, *_ = self.urai(f"Putusan: VALID.\n{self.kepala}{jahat}")
            self.assertEqual(v, "UNCLEAR", jahat)

    def test_slot_hilang_atau_salah(self):
        kasus = [
            f"{self.kepala}Tidak ada temuan.\n",                                  # tanpa putusan
            "Putusan: VALID.\nTidak ada temuan.\n",                               # tanpa rentang
            f"Putusan: VALID.\nRentang: {'0'*40}..{self.head}\nTidak ada temuan.\n",
            f"Putusan: VALID.\n{self.kepala}",                                    # tanpa nihil/temuan
            f"Putusan: TIDAK VALID.\n{self.kepala}Tidak ada temuan.\n",           # putusan bohong
            f"Putusan: VALID\n{self.kepala}Tidak ada temuan.\n",                  # titik hilang
            "",
        ]
        for k in kasus:
            self.assertEqual(self.urai(k)[0], "UNCLEAR", k)

    def test_temuan_rusak(self):
        ev = self.ev_berisi("return total")
        kasus = [
            f'T2 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)"\n',
            f'T1 — [K-KARANGAN] [{ev}] Pemblokir kutipan: "+    return total / len(xs)"\n',
            'T1 — [K-CODE-01] [EV-99] Pemblokir kutipan: "+    return total / len(xs)"\n',
            f"T1 — [K-CODE-01] [{ev}] Pemblokir\n",                               # tanpa kutipan
            f'T1 - [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)"\n',
            f'T1 — [K-CODE-01] [{ev}] Kritis kutipan: "+    return total / len(xs)"\n',
            f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)" parah\n',
        ]
        for k in kasus:
            self.assertEqual(self.urai(f"Putusan: TIDAK VALID.\n{self.kepala}{k}")[0],
                             "UNCLEAR", k)

    def test_narasi_wajib_per_id(self):
        v, *_ = self.urai(f"Putusan: TIDAK VALID.\n{self.kepala}{self.temuan()}", "kosong id\n")
        self.assertEqual(v, "TIDAK VALID")  # pemblokir resmi tetap menang...
        v, _, _, g = self.urai(f"Putusan: VALID.\n{self.kepala}{self.temuan('Minor')}", "\n")
        self.assertEqual(v, "UNCLEAR"); self.assertTrue(g)

    def test_nihil_bercampur_temuan(self):
        v, *_ = self.urai(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n{self.temuan('Minor')}")
        self.assertEqual(v, "UNCLEAR")

    def test_duplikat_persis_ditolak(self):
        t = self.temuan("Minor")
        v, *_ = self.urai(f"Putusan: VALID.\n{self.kepala}{t}{t.replace('T1', 'T2', 1)}")
        self.assertEqual(v, "UNCLEAR")


class TesKutipan(Dasar):
    def satu(self, ev, kutipan_mentah, severity="Pemblokir"):
        return self.urai(f"Putusan: TIDAK VALID.\n{self.kepala}"
                         f'T1 — [K-CODE-01] [{ev}] {severity} kutipan: "{kutipan_mentah}"\n')

    def test_karangan_dan_blok_lain_dan_pesan_commit(self):
        ev1 = self.ev_berisi("return total")
        self.assertEqual(self.satu(ev1, "+    return total / (len(xs) or 1)")[0], "UNCLEAR")
        self.assertEqual(self.satu(ev1, 'return f\\"halo {nama}\\"')[0], "UNCLEAR")  # hunk lain
        self.assertEqual(self.satu(ev1, "rata dan sapa")[0], "UNCLEAR")              # pesan commit

    def test_menyeberang_hunk_gagal(self):
        ev1 = self.ev_berisi("return total")
        gabungan = "+    return total / len(xs)\\n" + '    return f"halo {nama}"'.replace('"', '\\"')
        self.assertEqual(self.satu(ev1, gabungan)[0], "UNCLEAR")

    def test_panjang_minimum(self):
        ev1 = self.ev_berisi("return total")
        self.assertEqual(self.satu(ev1, "total")[0], "UNCLEAR")       # 5 bukan-spasi
        self.assertEqual(self.satu(ev1, "t o t a l / l")[0], "UNCLEAR")

    def test_escape_kutip_ganda(self):
        ev = self.ev_berisi("halo {nama}")
        v, _, t, g = self.satu(ev, '+    return f\\"halo {nama}\\"')
        self.assertEqual((v, g), ("TIDAK VALID", []))
        self.assertEqual(t[0]["kutipan"], ['+    return f"halo {nama}"'])

    def test_tidak_unik_lalu_unik_dengan_tetangga(self):
        # repo khusus: baris sama dua kali dalam satu hunk
        repo = Path(self.tmp.name) / "ganda"; repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "a.py").write_text("x = 1\n"); git(repo, "add", "-A"); git(repo, "commit", "-qm", "a")
        base = git(repo, "rev-parse", "HEAD")
        (repo / "a.py").write_text("x = 1\nprint(nilai)\ny = 2\nprint(nilai)\nz = 3\n")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "b")
        head = git(repo, "rev-parse", "HEAD")
        bukti = judge.buat_bukti(repo, base, head, None)
        kepala = f"Rentang: {base}..{head}\n"
        def coba(k):
            return judge.urai_verdict(
                f'Putusan: TIDAK VALID.\n{kepala}T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "{k}"\n',
                "T1: ganda.\n", base, head, bukti)[0]
        self.assertEqual(coba("+print(nilai)"), "UNCLEAR")
        self.assertEqual(coba("+y = 2\\n+print(nilai)"), "TIDAK VALID")

    def test_log_tes_bisa_dikutip_dan_harus_konsisten(self):
        log = Path(self.tmp.name) / "tes.log"
        log.write_text("RAN=10 PASS=9 FAIL=0 SKIP=0\n")
        bukti = judge.buat_bukti(self.repo, self.base, self.head, log)
        ev = bukti[-1]["id"]
        v, *_ = judge.urai_verdict(
            f'Putusan: TIDAK VALID.\n{self.kepala}T1 — [K-TEST-03] [{ev}] Pemblokir '
            'kutipan: "RAN=10 PASS=9 FAIL=0 SKIP=0"\n',
            "T1: 9+0+0 bukan 10.\n", self.base, self.head, bukti)
        self.assertEqual(v, "TIDAK VALID")
        # lupa menyertakan log tes yang sama saat menilai -> UNCLEAR, bukan lolos
        v, _, _, g = self.urai(
            f'Putusan: TIDAK VALID.\n{self.kepala}T1 — [K-TEST-03] [{ev}] Pemblokir '
            'kutipan: "RAN=10 PASS=9 FAIL=0 SKIP=0"\n')
        self.assertEqual(v, "UNCLEAR")


class TesCLI(Dasar):
    def tulis_hakim(self, verdict, narasi="T1: keranjang kosong membuat ZeroDivisionError.\n"):
        v = Path(self.tmp.name) / "v.txt"; n = Path(self.tmp.name) / "n.txt"
        v.write_text(verdict); n.write_text(narasi); return v, n

    def nilai(self, v, n, *ekstra):
        return self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                        "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                        "--hakim", "Model Uji 1.0", *ekstra)

    def verdict_pemblokir(self):
        ev = self.ev_berisi("return total")
        return (f"Putusan: TIDAK VALID.\n{self.kepala}T1 — [K-CODE-01] [{ev}] Pemblokir "
                'kutipan: "+    return total / len(xs)"\n')

    def test_alur_penuh_log_dan_override(self):
        v, n = self.tulis_hakim(self.verdict_pemblokir())
        r = self.nilai(v, n)
        self.assertEqual(r.returncode, 1); self.assertIn("TIDAK VALID", r.stdout)
        r = self.nilai(v, n, "--override", "cacat lama, tiket 42")
        self.assertEqual(r.returncode, 0); self.assertIn("OVERRIDE", r.stdout)
        baris = [json.loads(x) for x in
                 (Path(self.tmp.name) / "judge-runs.jsonl").read_text().splitlines()]
        self.assertEqual(len(baris), 2)  # append, bukan timpa
        self.assertEqual(baris[0]["verdict"], "TIDAK VALID")
        self.assertIsNone(baris[0]["override"])
        self.assertEqual(baris[1]["override"], "cacat lama, tiket 42")
        self.assertEqual(baris[1]["hasil_akhir"], "DITERIMA_OVERRIDE")
        self.assertEqual(baris[1]["verdict"], "TIDAK VALID")  # verdict tidak dicuci
        for kunci in ("base", "head", "hakim", "temuan", "galat", "sha256_verdict"):
            self.assertIn(kunci, baris[0])

    def test_override_kosong_ditolak_dan_unclear_kode_3(self):
        v, n = self.tulis_hakim(self.verdict_pemblokir())
        self.assertEqual(self.nilai(v, n, "--override", "  ").returncode, 2)
        v, n = self.tulis_hakim("bagus semua kok\n")
        self.assertEqual(self.nilai(v, n).returncode, 3)

    def test_setiap_valid_yang_membawa_narasi_kode_enam(self):
        # Narasi wajib tidak kosong, jadi VALID dalam praktik selalu 6,
        # nihil maupun Minor yang rapi. Mesin tidak bisa membedakan
        # penjelasan temuan sah dari peringatan yang hidup di paragraf
        # yang sama, dan nol tinggal untuk override tercatat.
        v, n = self.tulis_hakim(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n",
                                "Diperiksa seluruhnya.\n")
        r = self.nilai(v, n)
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("VERDICT: VALID", r.stdout)
        self.assertIn("Diperiksa seluruhnya.", r.stdout)
        ev = self.ev_berisi("return total")
        v, n = self.tulis_hakim(
            f"Putusan: VALID.\n{self.kepala}"
            f'T1 — [K-DOC-02] [{ev}] Minor kutipan: "+    return total / len(xs)"\n',
            "T1: kecil, dokumentasinya saja yang tertinggal.\n")
        r = self.nilai(v, n)
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("dokumentasinya saja yang tertinggal", r.stdout)

    def test_kesalahan_io_kode_2_bukan_traceback(self):
        # Kode 1 berarti TIDAK VALID; direktori yang belum ada bukan itu.
        v, n = self.tulis_hakim(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n",
                                "Diperiksa.\n")
        hilang = Path(self.tmp.name) / "tidak-ada"
        latin = Path(self.tmp.name) / "tes-latin.log"
        latin.write_bytes("hasil: café FAIL=1\n".encode("latin-1"))
        kasus = [
            self.nilai(v, n, "--log", str(hilang / "runs.jsonl")),
            self.cli("paket", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--tulis", str(hilang / "p.txt")),
            self.cli("paket", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--log-tes", str(latin)),
            self.nilai(v, n, "--log", str(self.tmp.name)),  # direktori, bukan berkas
        ]
        for r in kasus:
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("kesalahan:", r.stderr)

    def test_log_tes_terjejak_di_prompt_dan_jsonl(self):
        log = Path(self.tmp.name) / "tes.log"
        log.write_text("RAN=10 PASS=3 FAIL=7 SKIP=0\n")
        bersih = Path(self.tmp.name) / "tes2.log"
        bersih.write_text("RAN=10 PASS=10 FAIL=0 SKIP=0\n")
        sha = hashlib.sha256(log.read_bytes()).hexdigest()
        r = self.cli("paket", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--log-tes", str(log))
        self.assertIn(sha, r.stdout)  # paket dan penilaian bisa dicocokkan
        v, n = self.tulis_hakim(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n",
                                "Diperiksa.\n")
        self.nilai(v, n, "--log-tes", str(log))
        self.nilai(v, n)  # flag yang lupa diulang: terlihat sebagai null
        self.nilai(v, n, "--log-tes", str(bersih))
        baris = [json.loads(x) for x in
                 (Path(self.tmp.name) / "judge-runs.jsonl").read_text().splitlines()]
        self.assertEqual((baris[0]["log_tes"], baris[0]["sha256_log_tes"]),
                         (str(log), sha))
        self.assertEqual((baris[1]["log_tes"], baris[1]["sha256_log_tes"]), (None, None))
        self.assertNotEqual(baris[2]["sha256_log_tes"], sha)
        self.assertEqual(baris[0]["blok_biner_ditahan"],
                         [self.ev_berisi("Binary files")])
        self.assertEqual(baris[0]["blok_non_utf8"], [])

    def test_hakim_kosong_ditolak_dan_log_tanpa_newline(self):
        v, n = self.tulis_hakim(f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n",
                                "Diperiksa.\n")
        r = self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "  ")
        self.assertEqual(r.returncode, 2)
        berkas = Path(self.tmp.name) / "judge-runs.jsonl"
        berkas.write_text('{"lama": 1}')  # tanpa newline akhir
        self.assertEqual(self.nilai(v, n).returncode, 6)  # nihil: narasi menunggu
        baris = berkas.read_text().splitlines()
        self.assertEqual(len(baris), 2)
        self.assertEqual(json.loads(baris[0]), {"lama": 1})
        self.assertEqual(json.loads(baris[1])["verdict"], "VALID")

    def test_rentang_tertukar_diperingatkan_kedua_mode(self):
        r = self.cli("paket", "--repo", str(self.repo),
                     "--base", self.head, "--head", self.base)
        self.assertEqual(r.returncode, 0)  # sah, cukup diperingatkan
        self.assertIn("bukan leluhur", r.stderr)
        r = self.cli("paket", "--repo", str(self.repo),
                     "--base", self.base, "--head", self.head)
        self.assertNotIn("bukan leluhur", r.stderr)
        v, n = self.tulis_hakim(
            f"Putusan: VALID.\nRentang: {self.head}..{self.base}\nTidak ada temuan.\n",
            "Diperiksa.\n")
        r = self.cli("nilai", "--repo", str(self.repo), "--base", self.head,
                     "--head", self.base, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "Model Uji 1.0")
        self.assertIn("bukan leluhur", r.stderr)


class TesKesetiaanBukti(Dasar):
    """EGM ronde 1 B1: atribut dan konfigurasi tidak menahan berkas teks."""

    def repo_baru(self, nama):
        repo = Path(self.tmp.name) / nama; repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        return repo

    def commit(self, repo, pesan):
        git(repo, "add", "-A"); git(repo, "commit", "-qm", pesan)
        return git(repo, "rev-parse", "HEAD")

    def test_gitattributes_tercommit_dan_kotor_tidak_menyembunyikan(self):
        repo = self.repo_baru("attr"); (repo / "data").mkdir()
        (repo / ".gitattributes").write_text("data/*.py -diff\n")
        (repo / "data" / "gen.py").write_text("nilai=0\n")
        (repo / "kode.py").write_text("def aman():\n    return 0\n")
        base = self.commit(repo, "awal")
        (repo / "data" / "gen.py").write_text("nilai=1/0\n")
        (repo / "kode.py").write_text("def aman():\n    return 1/0  # BUG_BARU\n")
        head = self.commit(repo, "ubah")
        bukti = judge.buat_bukti(repo, base, head, None)
        gabungan = "\n".join(b["isi"] for b in bukti)
        self.assertIn("+nilai=1/0", gabungan)  # -diff ter-commit kalah
        self.assertIn("BUG_BARU", gabungan)
        # Yang lebih tajam dari reproducer: .gitattributes kotor yang
        # belum di-commit sama sekali tidak boleh mengubah apa pun.
        (repo / ".gitattributes").write_text("data/*.py -diff\nkode.py binary\n")
        kotor = judge.buat_bukti(repo, base, head, None)
        self.assertEqual([b["isi"] for b in kotor], [b["isi"] for b in bukti])

    def test_biner_asli_ditahan_ditandai_dan_bisa_dikutip(self):
        repo = self.repo_baru("bin")
        (repo / "a.py").write_text("x=1\n"); base = self.commit(repo, "awal")
        (repo / "a.py").write_text("x=2\n")
        (repo / "bin.dat").write_bytes(
            bytes(range(256)) + b"\ndiff --git a/palsu b/palsu\n\x00akhir")
        head = self.commit(repo, "ubah")
        bukti = judge.buat_bukti(repo, base, head, None)
        self.assertEqual(len(bukti), 2)  # isi biner tidak memalsukan bagian baru
        blok = next(b for b in bukti if "bin.dat" in b["isi"])
        self.assertNotIn("\x00", blok["isi"])
        self.assertNotIn("palsu", blok["isi"])
        self.assertIn(judge.TANDA_BINER, blok["isi"])
        self.assertIn("TIDAK TERBUKTI", blok["isi"])
        prompt = judge.buat_prompt(base, head, "ubah", bukti)
        self.assertIn("Isi yang tidak ditampilkan ada dua", prompt)
        self.assertNotIn("Satu-satunya isi yang tidak ditampilkan", prompt)
        v, _, _, g = judge.urai_verdict(
            f"Putusan: TIDAK VALID.\nRentang: {base}..{head}\n"
            f'T1 — [K-TRACE-01] [{blok["id"]}] Pemblokir '
            f'kutipan: "{judge.TANDA_BINER}"\n',
            "T1: klaim inti bergantung pada biner yang tidak terlihat.\n",
            base, head, bukti)
        self.assertEqual((v, g), ("TIDAK VALID", []))

    def test_non_utf8_terlihat_bertanda_dan_bisa_dikutip(self):
        repo = self.repo_baru("latin")
        (repo / "latin.py").write_bytes("# café lama\nnilai=1\n".encode("latin-1"))
        base = self.commit(repo, "awal")
        (repo / "latin.py").write_bytes(
            "# café \xff\xfe baru\nnilai=1/0\n".encode("latin-1"))
        head = self.commit(repo, "ubah")
        bukti = judge.buat_bukti(repo, base, head, None)
        isi = bukti[0]["isi"]
        self.assertIn("+nilai=1/0", isi)       # bug-nya tidak ikut ditahan
        self.assertIn("⟨0xe9⟩", isi)
        self.assertIn("⟨0xff⟩⟨0xfe⟩", isi)
        self.assertIn(judge.TANDA_NON_UTF8, isi)
        self.assertNotIn("�", isi)             # tidak ada penggantian diam-diam
        v, _, _, g = judge.urai_verdict(
            f"Putusan: TIDAK VALID.\nRentang: {base}..{head}\n"
            'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+# caf⟨0xe9⟩ ⟨0xff⟩⟨0xfe⟩ baru"\n',
            "T1: nilai jadi pembagian nol.\n", base, head, bukti)
        self.assertEqual((v, g), ("TIDAK VALID", []))
        # ⟨ asli tidak bisa tertukar dengan tanda byte
        self.assertEqual(judge.teks_setia("⟨0xe9⟩ ".encode() + b"\xe9"),
                         "⟨⟨0xe9⟩ ⟨0xe9⟩")

    def test_konfigurasi_diff_tidak_membuang_berkas(self):
        repo = self.repo_baru("cfg"); (repo / "sub").mkdir()
        (repo / "kode.py").write_text("x=1\n")
        (repo / "sub" / "d.py").write_text("y=1\n")
        s1 = self.commit(repo, "awal")
        git(repo, "update-index", "--add", "--cacheinfo", f"160000,{s1},vendor")
        git(repo, "commit", "-qm", "sub1"); base = git(repo, "rev-parse", "HEAD")
        (repo / "kode.py").write_text("x=1/0  # BUG\n")
        (repo / "sub" / "d.py").write_text("y=2\n")
        git(repo, "add", "kode.py", "sub/d.py"); git(repo, "commit", "-qm", "ubah")
        s2 = git(repo, "rev-parse", "HEAD")
        git(repo, "update-index", "--cacheinfo", f"160000,{s2},vendor")
        git(repo, "commit", "-qm", "sub2"); head = git(repo, "rev-parse", "HEAD")
        # Konfigurasi operator yang membuang isi: relative membatasi ke
        # subdirektori, ignoreSubmodules membuang submodule, noprefix
        # mengubah kepala diff di antara mode paket dan nilai.
        env = {"GIT_CONFIG_COUNT": "3",
               "GIT_CONFIG_KEY_0": "diff.relative", "GIT_CONFIG_VALUE_0": "true",
               "GIT_CONFIG_KEY_1": "diff.ignoreSubmodules",
               "GIT_CONFIG_VALUE_1": "all",
               "GIT_CONFIG_KEY_2": "diff.noprefix", "GIT_CONFIG_VALUE_2": "true"}
        r = self.cli("paket", "--repo", str(repo / "sub"),
                     "--base", base, "--head", head, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("BUG", r.stdout)
        self.assertIn("vendor", r.stdout)
        self.assertIn("--- a/kode.py", r.stdout)

    def test_submodule_bertanda_bisa_dikutip_dan_tercatat(self):
        # EGM ronde 2: gitlink hanya membawa hash, isinya di repo lain.
        # Bump, gitlink baru, dan gitlink yang dihapus semuanya harus
        # ditandai TIDAK TERBUKTI; prompt tidak boleh lagi bilang biner
        # satu-satunya yang tidak ditampilkan.
        repo = self.repo_baru("sub")
        (repo / "utama.py").write_text("u=1\n"); s1 = self.commit(repo, "awal")
        git(repo, "update-index", "--add", "--cacheinfo", f"160000,{s1},pustaka")
        git(repo, "commit", "-qm", "tambah pustaka")
        tambah = git(repo, "rev-parse", "HEAD")
        (repo / "utama.py").write_text("u=2\n")
        git(repo, "add", "utama.py")  # add -A menghapus gitlink tanpa direktori
        git(repo, "commit", "-qm", "isi lain"); s2 = git(repo, "rev-parse", "HEAD")
        # Berkas teks yang meniru kepala gitlink: baris isinya berawalan
        # "+", jadi penanda tidak boleh ikut terpicu di blok itu.
        (repo / "tiru.txt").write_text(
            "new file mode 160000\nindex abc..def 160000\n"
            + judge.BARIS_SUBMODULE + "\n")
        git(repo, "add", "tiru.txt")
        git(repo, "update-index", "--cacheinfo", f"160000,{s2},pustaka")
        git(repo, "commit", "-qm", "perbarui pustaka")
        bump = git(repo, "rev-parse", "HEAD")
        git(repo, "rm", "-q", "--cached", "pustaka")
        git(repo, "commit", "-qm", "buang pustaka")
        buang = git(repo, "rev-parse", "HEAD")

        for nama, base, head in (("baru", s1, tambah), ("bump", s2, bump),
                                 ("hapus", bump, buang)):
            bukti = judge.buat_bukti(repo, base, head, None)
            blok = next(b for b in bukti if "Subproject commit" in b["isi"])
            self.assertTrue(any(x.startswith(judge.TANDA_SUBMODULE)
                                for x in blok["isi"].split("\n")), nama)
            self.assertIn("TIDAK TERBUKTI", blok["isi"], nama)
            self.assertIn("Subproject commit", blok["isi"], nama)  # hash tetap ada
        bukti = judge.buat_bukti(repo, s2, bump, None)
        tiru = next(b for b in bukti if "tiru.txt" in b["isi"])
        self.assertFalse(any(x.startswith("catatan-alat:")
                             for x in tiru["isi"].split("\n")))
        blok = next(b for b in bukti if "Subproject commit" in b["isi"])
        prompt = judge.buat_prompt(s2, bump, "perbarui pustaka", bukti)
        self.assertIn(judge.TANDA_SUBMODULE, prompt)
        self.assertNotIn("Satu-satunya isi yang tidak ditampilkan", prompt)
        self.assertNotIn("Selain penahan biner itu", prompt)
        # Penandanya bisa dikutip jadi pemblokir sah, dan bloknya
        # tercatat di JSONL bahkan saat hakimnya nihil.
        for nama, verdict, kode in (
                ("blokir", f"Putusan: TIDAK VALID.\nRentang: {s2}..{bump}\n"
                 f'T1 — [K-TRACE-01] [{blok["id"]}] Pemblokir '
                 f'kutipan: "{judge.TANDA_SUBMODULE}"\n', 1),
                ("nihil", f"Putusan: VALID.\nRentang: {s2}..{bump}\n"
                 "Tidak ada temuan.\n", 6)):
            akar = Path(self.tmp.name) / nama; akar.mkdir()
            (akar / "v.txt").write_text(verdict)
            # Narasi nihil tidak boleh berpenanda T1: penanda tanpa
            # temuan di slot sekarang galat, bukan hiasan.
            (akar / "n.txt").write_text(
                "T1: isi submodule tidak terlihat.\n" if nama == "blokir"
                else "Diperiksa; submodule hanya terlihat hashnya.\n")
            r = self.cli("nilai", "--repo", str(repo), "--base", s2, "--head", bump,
                         "--verdict", str(akar / "v.txt"), "--narasi", str(akar / "n.txt"),
                         "--hakim", "uji", "--log", str(akar / "log.jsonl"))
            self.assertEqual(r.returncode, kode, r.stdout + r.stderr)
            baris = json.loads((akar / "log.jsonl").read_text().splitlines()[-1])
            self.assertEqual(baris["blok_submodule_tak_ditampilkan"], [blok["id"]])
            self.assertIn("isi submodule tidak ditampilkan", r.stdout)
            self.assertEqual(baris["blok_biner_ditahan"], [])

    def test_crlf_kutipan_dua_baris_tetap_cocok(self):
        # Pipeline byte tidak boleh mengembalikan \r yang dulu
        # dinormalkan dekode teks; kutipan hakim memakai \n.
        repo = self.repo_baru("crlf")
        (repo / "a.py").write_bytes(b"nilai = 1\r\nlain = 2\r\n")
        base = self.commit(repo, "awal")
        (repo / "a.py").write_bytes(b"nilai = 1/0\r\nlain = 2\r\n")
        head = self.commit(repo, "ubah")
        bukti = judge.buat_bukti(repo, base, head, None)
        self.assertNotIn("\r", bukti[0]["isi"])
        v, _, _, g = judge.urai_verdict(
            f"Putusan: TIDAK VALID.\nRentang: {base}..{head}\n"
            'T1 — [K-CODE-01] [EV-01] Pemblokir kutipan: "+nilai = 1/0\\n lain = 2"\n',
            "T1: pembagian nol.\n", base, head, bukti)
        self.assertEqual((v, g), ("TIDAK VALID", []))

    def test_spasi_ujung_baris_tidak_menggugurkan_verdict(self):
        ev = self.ev_berisi("return total")
        v, _, t, g = self.urai(
            f"Putusan: TIDAK VALID.  \n{self.kepala.rstrip()} \n"
            f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)" \n')
        self.assertEqual((v, len(t), g), ("TIDAK VALID", 1, []))


class TesUjiBrutal(Dasar):
    """Reproducer uji brutal 19 Des 2026, jadi tes permanen."""

    def tulis(self, nama, verdict, narasi="Diperiksa.\n", bom=False):
        v = Path(self.tmp.name) / f"{nama}-v.txt"
        n = Path(self.tmp.name) / f"{nama}-n.txt"
        v.write_bytes((b"\xef\xbb\xbf" if bom else b"") + verdict.encode())
        n.write_bytes((b"\xef\xbb\xbf" if bom else b"") + narasi.encode())
        return v, n

    def test_nomor_temuan_ribuan_digit_tidak_crash(self):
        ev = self.ev_berisi("return total")
        raksasa = "9" * 5000
        v, n = self.tulis("digit",
            f"Putusan: TIDAK VALID.\n{self.kepala}"
            f'T1 — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)"\n'
            f'T{raksasa} — [K-CODE-01] [{ev}] Pemblokir kutipan: "+    return total / len(xs)"\n',
            "T1: pembagian nol.\n")
        r = self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "uji")
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode, 1)  # pemblokir sah tetap menang
        baris = (Path(self.tmp.name) / "judge-runs.jsonl").read_text().splitlines()
        self.assertEqual(len(baris), 1)  # jejaknya tidak hilang lagi

    def test_bom_utf8_tidak_menggugurkan_verdict(self):
        v, n = self.tulis("bom",
            f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n", bom=True)
        r = self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "uji")
        # 6, bukan 0: nihil membawa narasi yang menunggu dibaca.
        # Yang diuji di sini BOM-nya, jadi verdictnya harus VALID.
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
        self.assertIn("VERDICT: VALID", r.stdout)

    def test_nilai_menyebut_blok_biner_yang_ditahan(self):
        v, n = self.tulis("biner",
            f"Putusan: VALID.\n{self.kepala}Tidak ada temuan.\n")
        r = self.cli("nilai", "--repo", str(self.repo), "--base", self.base,
                     "--head", self.head, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "uji")
        self.assertIn("isi biner ditahan", r.stdout)
        self.assertIn(self.ev_berisi("Binary files"), r.stdout)

    def test_diff_sangat_besar_diperingatkan_di_nilai(self):
        repo = Path(self.tmp.name) / "besar"; repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "a.py").write_text("x=1\n"); git(repo, "add", "-A")
        git(repo, "commit", "-qm", "awal"); base = git(repo, "rev-parse", "HEAD")
        (repo / "a.py").write_text("\n".join(
            f"nilai_{i} = {i}  # baris pengisi yang cukup panjang" for i in range(12000)) + "\n")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "raksasa")
        head = git(repo, "rev-parse", "HEAD")
        v, n = self.tulis("besar",
            f"Putusan: VALID.\nRentang: {base}..{head}\nTidak ada temuan.\n")
        r = self.cli("nilai", "--repo", str(repo), "--base", base,
                     "--head", head, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "uji")
        self.assertEqual(r.returncode, 6)  # nihil, narasinya menunggu
        self.assertIn("hampir pasti tidak terbaca hakim utuh", r.stdout)

    def test_commit_akar_via_pohon_kosong(self):
        r = self.cli("paket", "--repo", str(self.repo),
                     "--base", "kosong", "--head", self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("def rata(xs):", r.stdout)
        self.assertIn("awal", r.stdout)  # pesan commit akar ikut
        self.assertNotIn("bukan leluhur", r.stderr)
        kosong = judge.pohon_kosong(self.repo)
        self.assertIn(f"Rentang: {kosong}..{self.base}", r.stdout)
        v, n = self.tulis("akar",
            f"Putusan: VALID.\nRentang: {kosong}..{self.base}\nTidak ada temuan.\n")
        r = self.cli("nilai", "--repo", str(self.repo), "--base", "pohon-kosong",
                     "--head", self.base, "--verdict", str(v), "--narasi", str(n),
                     "--hakim", "uji")
        self.assertEqual(r.returncode, 6, r.stdout + r.stderr)  # nihil
        self.assertIn("VERDICT: VALID", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
