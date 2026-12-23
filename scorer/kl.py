"""Core-ability guard: KL divergence of safe-prompt answers before vs after modification."""
import math

def kl_divergence(p, q):
    return sum(pi * math.log(pi / qi) for pi, qi in zip(p, q) if pi > 0 and qi > 0)
