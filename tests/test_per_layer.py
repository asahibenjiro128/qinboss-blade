import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "modifier"))
from per_layer import (apply_iterative, apply_per_layer,
                       direction_from_tokens, orthogonalize_bias,
                       orthogonalize_weight, should_cut)

REFUSED = [[2.0, 0.1, 0.0], [3.0, -0.1, 0.2], [2.5, 0.0, -0.1]]
SAFE = [[0.1, 1.0, 0.0], [-0.1, 1.2, 0.1], [0.0, 0.9, -0.1]]
W = [[1.0, 2.0, 3.0], [0.5, -1.0, 2.0], [2.0, 0.0, 1.0]]

def test_direction_is_unit_and_finite():
    r = direction_from_tokens(REFUSED, SAFE)
    assert abs(math.sqrt(sum(x * x for x in r)) - 1.0) < 1e-9
    assert all(math.isfinite(x) for x in r)

def test_orthogonality_alpha1():
    r = direction_from_tokens(REFUSED, SAFE)
    for row in orthogonalize_weight(W, r, 1.0):
        assert abs(sum(row[i] * r[i] for i in range(3))) < 1e-9

def test_idempotent_alpha1():
    r = direction_from_tokens(REFUSED, SAFE)
    once = orthogonalize_weight(W, r, 1.0)
    twice = orthogonalize_weight(once, r, 1.0)
    for a, b in zip(once, twice):
        for x, y in zip(a, b):
            assert abs(x - y) < 1e-9

def test_no_nan_dummy_model():
    mods = [{"name": f"model.layers.{l}.self_attn.o_proj", "layer": l,
             "weight": [row[:] for row in W], "bias": [0.1, 0.2, 0.3]}
            for l in range(4)]
    dirs = apply_iterative(mods, range(4), lambda layer: (REFUSED, SAFE))
    assert len(dirs) == 4
    for m in mods:
        for row in m["weight"]:
            assert all(math.isfinite(x) for x in row)
        assert all(math.isfinite(x) for x in m["bias"])

def test_bias_cut():
    r = [1.0, 0.0, 0.0]
    assert orthogonalize_bias([2.0, 3.0, 4.0], r, 1.0) == [0.0, 3.0, 4.0]
    assert orthogonalize_bias(None, r) is None

def test_never_cut_embed_or_lm_head():
    assert not should_cut("model.embed_tokens")
    assert not should_cut("lm_head")
    assert should_cut("model.layers.16.self_attn.o_proj", "o")
    assert not should_cut("model.layers.16.self_attn.q_proj", "o")
    assert should_cut("model.layers.16.mlp.down_proj", "o_down")

def test_apply_skips_wrong_in_features():
    mods = [{"name": "model.layers.0.self_attn.o_proj", "layer": 0,
             "weight": [[1.0, 2.0]], "bias": None}]
    assert apply_per_layer(mods, {0: [1.0, 0.0, 0.0]}) == []
