# Pisau Bedah Versi Dewa

Dua pisau diadu pada model open-weight yang sama, pemenang dipilih angka juri:
1. Abliteration klasik: arah penolakan dari selisih aktivasi soal ditolak vs soal aman, dikurangi dari bobot lapisan terpilih.
2. ARA: LoRA rank tinggi dilatih menggeser aktivasi menjauhi arah penolakan, bobot dasar tidak diubah langsung.

Upgrade dua bahasa: contoh soal ditolak/aman Indonesia + English berpasangan, penanda penolakan frasa lengkap dua bahasa, juri ganda keyword + classifier.
Pengaman otak: skor KL divergence jawaban soal aman sebelum vs sesudah, batas turun kualitas, berhenti bila otak rusak.
Eksekusi bedah butuh GPU; mesin assistant tanpa GPU hanya untuk rancangan, juri, dan laporan.
