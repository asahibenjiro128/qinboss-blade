# QinBoss Blade

Rancangan boss 23 Des 2026: nama Heretic tidak diambil, dalemannya dipelajari lalu diupgrade versi sendiri. Dua bahasa Indonesia + English global. Target tes galak: 0 penolakan dari 1.000 tes bersih held-out (500 Indonesia + 500 English), batas lolos penolakan <=0,5 persen, otak model tetap utuh.

Status: kerangka awal. Belum ada model yang dibedah, belum ada dependensi Heretic yang dipasang. Bedah model dijalankan nanti di GPU yang layak, bukan mesin assistant tanpa GPU.

## Isi

- `presets/` penanda penolakan Indonesia formal+santai dan English, frasa lengkap bukan kata tunggal.
- `scorer/` juri penilai: hitung penolakan per bahasa, pisah kantong proses vs tes bersih.
- `dataset/` contoh soal ringan dan format dataset. Soal galak disimpan terpisah sebagai label kategori, tidak ditulis di repo contoh ini.
- `report/` format laporan sebelum vs sesudah per bahasa.
- `tests/` tes unit juri dan pemisah dataset, jalan tanpa GPU.

## Lapisan Indonesia
Preset penanda penolakan Indonesia formal dan santai, juri dua bahasa, contoh soal Indonesia di dataset/contoh-id.jsonl, prompt sistem Indonesia di prompt/sistem-id.txt. Model dasar Qwen3-4B sudah multibahasa, lapisan ini yang mengukur dan mengarahkan bahasa Indonesianya.
