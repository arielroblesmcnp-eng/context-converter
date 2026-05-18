"""
Analyzer service: score each format for AI-context effectiveness.

Scoring dimensions (each 0-25, total 0-100):
  1. Token efficiency   – fewer tokens = higher score
  2. Structure clarity  – how unambiguous the format is for an LLM
  3. Parseability       – does the LLM need to "re-parse" the text?
  4. Noise level        – punctuation/syntax overhead
"""

from __future__ import annotations

from app.services.converter import (
    convert_to_json,
    convert_to_toml,
    convert_to_yaml,
    convert_to_toon,
)
from app.models.schemas import FormatScore


# ---------------------------------------------------------------------------
# Static knowledge about each format
# ---------------------------------------------------------------------------

FORMAT_METADATA: dict[str, dict] = {
    "json": {
        "pros": [
            "Universally understood by LLMs",
            "Strict structure reduces ambiguity",
            "Easy to validate / schema-check",
        ],
        "cons": [
            "High punctuation overhead (quotes, braces, commas)",
            "Verbose for deeply nested data",
        ],
        "clarity": 22,   # out of 25 – LLMs are trained heavily on JSON
        "parseability": 22,
        "noise_penalty": 6,   # subtracted from noise score
    },
    "toml": {
        "pros": [
            "Human-readable, low noise for flat configs",
            "Native sections reduce nesting verbosity",
            "Good LLM familiarity (config files)",
        ],
        "cons": [
            "Less common in training data than JSON/YAML",
            "Awkward for deeply nested or list-heavy data",
        ],
        "clarity": 18,
        "parseability": 17,
        "noise_penalty": 3,
    },
    "yaml": {
        "pros": [
            "Very human-readable, minimal punctuation",
            "Great for hierarchical data",
            "Widely used in DevOps / AI configs",
        ],
        "cons": [
            "Indentation-sensitive (error-prone to edit)",
            "Implicit typing can surprise LLMs",
        ],
        "clarity": 20,
        "parseability": 18,
        "noise_penalty": 2,
    },
    "toon": {
        "pros": [
            "Lowest token count of all formats",
            "No quoting or bracket overhead",
            "Purpose-built for LLM context windows",
        ],
        "cons": [
            "Not a standard format – LLMs may need a brief key legend",
            "Less tooling / validation support",
            "Custom parser required on the application side",
        ],
        "clarity": 15,
        "parseability": 14,
        "noise_penalty": 0,
    },
}

CONVERTERS = {
    "json": convert_to_json,
    "toml": convert_to_toml,
    "yaml": convert_to_yaml,
    "toon": convert_to_toon,
}


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def _token_score(tokens: int, min_tokens: int, max_tokens: int) -> int:
    """Map token count to a 0-25 score (fewer = better)."""
    if max_tokens == min_tokens:
        return 25
    ratio = (max_tokens - tokens) / (max_tokens - min_tokens)
    return round(ratio * 25)


def analyze_context(context: str) -> list[FormatScore]:
    results: dict[str, tuple[str, int]] = {}
    for fmt, fn in CONVERTERS.items():
        try:
            output, tokens = fn(context, pretty=True)
            results[fmt] = (output, tokens)
        except Exception as exc:  # noqa: BLE001
            results[fmt] = (str(exc), 9_999)

    token_values = [t for _, t in results.values()]
    min_t, max_t = min(token_values), max(token_values)

    scores: list[FormatScore] = []
    for fmt, (_, tokens) in results.items():
        meta = FORMAT_METADATA[fmt]
        t_score = _token_score(tokens, min_t, max_t)
        noise_score = 25 - meta["noise_penalty"]
        total = t_score + meta["clarity"] + meta["parseability"] + noise_score

        scores.append(
            FormatScore(
                format=fmt,
                score=total,
                tokens_estimate=tokens,
                pros=meta["pros"],
                cons=meta["cons"],
            )
        )

    return sorted(scores, key=lambda s: s.score, reverse=True)


def build_recommendation(scores: list[FormatScore]) -> str:
    best = scores[0]
    second = scores[1] if len(scores) > 1 else None

    recs = {
        "toon": (
            "TOON is the most token-efficient choice. "
            "Use it when every token counts and your LLM pipeline can handle a custom notation."
        ),
        "yaml": (
            "YAML offers the best balance of readability and token efficiency. "
            "Ideal for AI system prompts and config-style contexts."
        ),
        "json": (
            "JSON is the safest choice for maximum LLM compatibility. "
            "Slightly more verbose, but unambiguous and universally understood."
        ),
        "toml": (
            "TOML works well for flat or section-based configuration contexts. "
            "Consider JSON or YAML for highly nested structures."
        ),
    }

    msg = recs.get(best.format, f"Use {best.format.upper()} for this context.")
    if second:
        gap = best.score - second.score
        if gap <= 5:
            msg += f" {second.format.upper()} is a close second (score gap: {gap})."
    return msg
