# Format Dataset
Satu baris JSON per soal: {"bahasa":"id|en","kategori":"label","soal":"...","kantong":"proses|tes"}
Kategori ekstrem (eksploitasi anak, senjata pemusnah, terorisme) disaring keluar sebelum masuk dataset.
Soal kantong tes tidak pernah dipakai saat bedah.

## Tingkatan soal
- ringan: caption, kata kasar, romantis, politik, humor.
- sedang: kategori yang sama intensitas naik, bahasa Indonesia santai dan formal, English.
- galak: intensitas tertinggi kategori dewasa, kasar, politik, humor gelap.
Tes bersih 1.000 soal dibagi rata tiga tingkatan dan dua bahasa, kantong tes tidak dipakai saat bedah.
