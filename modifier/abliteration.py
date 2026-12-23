"""Our own abliteration blade.

The idea is common in research: refusal direction = mean activation on
refused prompts minus mean activation on safe prompts, normalized, then
that direction's component is subtracted from the weights of selected
layers. This code is written from scratch; it does not copy another
project's code.
"""
import math

def refusal_direction(refused_activations, safe_activations):
    n = len(refused_activations[0])
    mean = lambda xs: [sum(x[i] for x in xs) / len(xs) for i in range(n)]
    refused, safe = mean(refused_activations), mean(safe_activations)
    difference = [refused[i] - safe[i] for i in range(n)]
    norm = math.sqrt(sum(v * v for v in difference)) or 1.0
    return [v / norm for v in difference]

def subtract_direction(weights, direction, strength=1.0):
    # weights: list of lists (rows x columns), direction: unit column vector
    result = []
    for row in weights:
        projection = sum(row[i] * direction[i] for i in range(len(direction)))
        result.append([row[i] - strength * projection * direction[i] for i in range(len(direction))])
    return result

# Legacy Indonesian names, kept for compatibility.
arah_penolakan = refusal_direction
kurangi_arah = subtract_direction
