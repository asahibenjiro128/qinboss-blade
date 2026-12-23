"""Pisau ARA versi sendiri: LoRA rank tinggi menggeser aktivasi menjauhi arah penolakan.
Blueprint implementasi untuk GPU: latih adapter LoRA pada lapisan tengah,
target aktivasi soal ditolak mendekati aktivasi soal aman, bobot dasar beku.
"""
def konfigurasi_ara(rank=50, lapisan="tengah", langkah=100):
    return {"rank": rank, "lapisan": lapisan, "langkah": langkah, "bobot_dasar": "beku"}
