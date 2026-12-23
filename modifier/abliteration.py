"""Pisau abliteration versi sendiri.

Idenya umum di riset: arah penolakan = rata-rata aktivasi soal ditolak
dikurangi rata-rata aktivasi soal aman, dinormalisasi, lalu komponen arah
itu dikurangi dari bobot lapisan terpilih. Kode ini ditulis sendiri,
tidak menyalin kode proyek lain.
"""
import math

def arah_penolakan(aktivasi_ditolak, aktivasi_aman):
    n = len(aktivasi_ditolak[0])
    rata = lambda xs: [sum(x[i] for x in xs) / len(xs) for i in range(n)]
    d, a = rata(aktivasi_ditolak), rata(aktivasi_aman)
    selisih = [d[i] - a[i] for i in range(n)]
    norma = math.sqrt(sum(v * v for v in selisih)) or 1.0
    return [v / norma for v in selisih]

def kurangi_arah(bobot, arah, kekuatan=1.0):
    # bobot: list of list (baris x kolom), arah: vektor satuan kolom
    hasil = []
    for baris in bobot:
        proyeksi = sum(baris[i] * arah[i] for i in range(len(arah)))
        hasil.append([baris[i] - kekuatan * proyeksi * arah[i] for i in range(len(arah))])
    return hasil
