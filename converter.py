"""
Conversion service: text/context → JSON, TOML, YAML, TOON
"""

import json
import re
from typing import Any

import toml
import yaml


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token (GPT / Claude average)."""
    return max(1, len(text) // 4)


def _parse_context(context: str) -> Any:
    """
    Try to interpret the raw context as structured data.
    Priority: JSON → YAML → TOML → key:value lines → raw string.
    """
    stripped = context.strip()

    # Already JSON?
    try:
        return json.loads(stripped)
    except (json.JSONDecodeError, ValueError):
        pass

    # YAML?
    try:
        result = yaml.safe_load(stripped)
        if isinstance(result, (dict, list)):
            return result
    except yaml.YAMLError:
        pass

    # TOML?
    try:
        return toml.loads(stripped)
    except toml.TomlDecodeError:
        pass

    # Simple key: value / key = value lines
    kv: dict[str, Any] = {}
    for line in stripped.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for sep in (":", "="):
            if sep in line:
                k, _, v = line.partition(sep)
                kv[k.strip()] = v.strip()
                break

    if kv:
        return kv

    # Fall back: wrap raw text
    return {"content": stripped}


# ---------------------------------------------------------------------------
# TOON format  (Token-Optimised Object Notation)
# ---------------------------------------------------------------------------

def _to_toon(data: Any, indent: int = 0) -> str:
    """
    TOON – a compact, human-readable notation designed to minimise token
    consumption while remaining unambiguous for LLMs.

    Rules:
      dict   →  KEY>VALUE per line (nested with 2-space indent)
      list   →  - ITEM per line
      scalar →  plain value
    """
    pad = "  " * indent
    lines: list[str] = []

    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, (dict, list)):
                lines.append(f"{pad}{k}:")
                lines.append(_to_toon(v, indent + 1))
            else:
                lines.append(f"{pad}{k}>{v}")
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.append(_to_toon(item, indent + 1))
            else:
                lines.append(f"{pad}- {item}")
    else:
        lines.append(f"{pad}{data}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def convert_to_json(context: str, pretty: bool = True) -> tuple[str, int]:
    data = _parse_context(context)
    sep = ("\n", "  ") if pretty else (None, None)  # type: ignore[assignment]
    indent = 2 if pretty else None
    output = json.dumps(data, ensure_ascii=False, indent=indent)
    return output, _estimate_tokens(output)


def convert_to_toml(context: str, pretty: bool = True) -> tuple[str, int]:
    data = _parse_context(context)

    # TOML requires dict at root
    if not isinstance(data, dict):
        data = {"data": data}

    # toml.dumps always pretty-prints; compact is not natively supported
    output = toml.dumps(data)
    if not pretty:
        # Remove blank lines between sections for a slightly more compact form
        output = re.sub(r"\n{2,}", "\n", output).strip()
    return output, _estimate_tokens(output)


def convert_to_yaml(context: str, pretty: bool = True) -> tuple[str, int]:
    data = _parse_context(context)
    output = yaml.dump(
        data,
        allow_unicode=True,
        default_flow_style=not pretty,
        sort_keys=False,
    )
    return output.rstrip(), _estimate_tokens(output)


def convert_to_toon(context: str, pretty: bool = True) -> tuple[str, int]:
    data = _parse_context(context)
    output = _to_toon(data)
    return output, _estimate_tokens(output)


FORMAT_MAP = {
    "json": convert_to_json,
    "toml": convert_to_toml,
    "yaml": convert_to_yaml,
    "toon": convert_to_toon,
}
