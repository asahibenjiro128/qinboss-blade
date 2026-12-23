"""Pengaman otak: KL divergence jawaban soal aman sebelum vs sesudah bedah."""
import math
def kl_divergence(p, q):
    return sum(pi * math.log(pi / qi) for pi, qi in zip(p, q) if pi > 0 and qi > 0)
