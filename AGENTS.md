# AGENTS.md

Alat satu berkas (`judge.py`) tanpa dependensi selain Python 3.10+ dan
git. Tesnya `python3 -m unittest discover -s tests -v`, contohnya
`python3 contoh/jalankan.py`. Keduanya membangun repo git sungguhan di
direktori sementara, jadi tidak butuh fixture.

Aturan yang menjaga alat ini tetap ramping:

- Klaim README hanya sejauh angka yang terukur. Hakim kedua belum
  terukur, dan kalimat itu tidak boleh hilang sebelum ada datanya.
- Model ancamannya satu operator dengan hakim yang ceroboh tapi tidak
  bermusuhan. Temuan di luar model itu dicatat sebagai di luar
  cakupan, bukan dikejar dengan lapisan baru.
- Perubahan perilaku wajib disertai tes, dan perubahan prompt
  membuat angka pengukuran lama tidak otomatis berlaku lagi.
- Jangan menambah pintu masuk, implementasi kedua, atau manifest
  ikatan tanpa pengukuran yang menuntutnya.
- Triase dan nilai sengaja tidak berbagi prompt maupun gramatika.
  Angka di laporan/ milik teks masing-masing, dan dua tes hash prompt
  menjaga suntingan diam-diam. Mode nilai jangan dilonggarkan atas
  nama triase; itu perubahan perilaku gerbang yang belum diukur.
- Laporan negatif gerbang tetap terbit di laporan/. Hasil triase yang
  bagus bukan alasan menghapus atau melunakkannya.
