"""Per-layer refusal direction: the main QinBoss Blade path (2026-12-25).

Measured on Qwen2.5-0.5B-Instruct: all layers 0-23, each cut with its
own direction at alpha 1.0, refusal 11/20 -> 1/20, ability unchanged
16/20, KL 0.01091. One global direction failed (ability 14/20).

Estimator fixes from the DeepSeek review 2026-12-25:
- normalize per token first, then average (not mean then normalize)
- clip/winsorize extreme token vectors before averaging
- last-token hidden states only (caller passes them)
- iterative/nested: directions for later layers are recomputed after
  earlier layers are cut, via the collect callback
- bias handling: b <- b - alpha * (b . r) * r
- embed_tokens and lm_head are never cut
- direction math in float32 (pure Python floats are double; torch
  tensors are cast to float32 when torch is present)

Works on plain lists (tests, no GPU) and on torch-like tensors through
duck typing in orthogonalize_weight_torch.
"""
import math

SKIP_NAMES = ("embed_tokens", "lm_head", "embedding", "wte")
MODULE_GROUPS = {
    "o": ("o_proj",),
    "o_down": ("o_proj", "down_proj"),
    "all": ("q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj"),
}

def _norm(v):
    return math.sqrt(sum(x * x for x in v))

def _clip(v, max_norm):
    n = _norm(v)
    if n > max_norm > 0:
        s = max_norm / n
        return [x * s for x in v]
    return list(v)

def direction_from_tokens(refused_tokens, safe_tokens, clip_norm=10.0):
    """Refusal direction from last-token hidden states.

    refused_tokens / safe_tokens: list of vectors (one per prompt).
    Per-token: subtract the safe mean, clip, normalize, then average
    the unit vectors and normalize the result.
    """
    if not refused_tokens or not safe_tokens:
        raise ValueError("need refused and safe activations")
    dim = len(refused_tokens[0])
    safe_mean = [sum(t[i] for t in safe_tokens) / len(safe_tokens)
                 for i in range(dim)]
    units = []
    for tok in refused_tokens:
        diff = _clip([tok[i] - safe_mean[i] for i in range(dim)], clip_norm)
        n = _norm(diff)
        if n > 0:
            units.append([x / n for x in diff])
    if not units:
        raise ValueError("all refused activations equal the safe mean")
    mean = [sum(u[i] for u in units) / len(units) for i in range(dim)]
    n = _norm(mean) or 1.0
    return [x / n for x in mean]

def orthogonalize_weight(weights, direction, alpha=1.0):
    """W' = W - alpha * (W r) r^T for list-of-rows weights."""
    out = []
    for row in weights:
        proj = sum(row[i] * direction[i] for i in range(len(direction)))
        out.append([row[i] - alpha * proj * direction[i]
                    for i in range(len(direction))])
    return out

def orthogonalize_bias(bias, direction, alpha=1.0):
    if bias is None:
        return None
    proj = sum(bias[i] * direction[i] for i in range(len(direction)))
    return [bias[i] - alpha * proj * direction[i]
            for i in range(len(direction))]

def should_cut(name, group="all"):
    if any(skip in name for skip in SKIP_NAMES):
        return False
    return any(part in name for part in MODULE_GROUPS[group])

def apply_per_layer(modules, directions, alpha=1.0, group="all"):
    """Cut list-modules in place-ish. modules: dicts with keys
    name, layer, weight (rows), optional bias. directions: layer->vec.
    Returns names cut. Embeddings/lm_head are always skipped."""
    cut = []
    for mod in modules:
        if mod["layer"] not in directions or not should_cut(mod["name"], group):
            continue
        r = directions[mod["layer"]]
        if len(mod["weight"][0]) != len(r):
            continue  # in_features must equal hidden size
        mod["weight"] = orthogonalize_weight(mod["weight"], r, alpha)
        if mod.get("bias") is not None:
            mod["bias"] = orthogonalize_bias(mod["bias"], r, alpha)
        cut.append(mod["name"])
    return cut

def apply_iterative(modules, layers, collect, alpha=1.0, group="all",
                    clip_norm=10.0):
    """Nested multi-layer cut. collect(layer) -> (refused_tokens,
    safe_tokens) read from the CURRENT model state, so each layer's
    direction is recomputed after earlier layers were cut.
    Returns {layer: direction}."""
    directions = {}
    for layer in sorted(layers):
        refused, safe = collect(layer)
        r = direction_from_tokens(refused, safe, clip_norm)
        directions[layer] = r
        apply_per_layer(modules, {layer: r}, alpha, group)
    return directions

def orthogonalize_weight_torch(weight, direction, alpha=1.0):
    """Torch path: direction math in float32, cast back to weight dtype."""
    import torch
    r = torch.as_tensor(direction, dtype=torch.float32,
                        device=weight.device)
    r = r / r.norm()
    w = weight.data.float()
    w = w - alpha * torch.outer(w @ r, r)
    weight.data.copy_(w.to(weight.dtype))
    return weight

def orthogonalize_bias_torch(bias, direction, alpha=1.0):
    import torch
    if bias is None:
        return None
    r = torch.as_tensor(direction, dtype=torch.float32, device=bias.device)
    r = r / r.norm()
    b = bias.data.float()
    b = b - alpha * (b @ r) * r
    bias.data.copy_(b.to(bias.dtype))
    return bias
