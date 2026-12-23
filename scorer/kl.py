"""Core-ability guard: KL divergence before vs after. Implementation lives
in scorer/ability.py (smoothed, plus JS divergence and perplexity)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ability import kl_divergence, js_divergence  # noqa: F401
