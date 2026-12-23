"""Loading an open-weight model with 4-bit quantization for a small GPU (T4 15GB)."""

def load_config(model_name, quantization="bnb_4bit"):
    return {"model": model_name, "quantization": quantization, "device_map": "auto"}

# Legacy Indonesian name, kept for compatibility.
konfigurasi_muat = load_config
