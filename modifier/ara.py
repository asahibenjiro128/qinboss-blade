"""Our own ARA blade: a high-rank LoRA shifts activations away from the refusal direction.

GPU implementation blueprint: train a LoRA adapter on the middle layers,
targeting refused-prompt activations close to safe-prompt activations,
with the base weights frozen.
"""

def ara_config(rank=50, layers="middle", steps=100):
    return {"rank": rank, "layers": layers, "steps": steps, "base_weights": "frozen"}

# Legacy Indonesian name, kept for compatibility.
konfigurasi_ara = ara_config
