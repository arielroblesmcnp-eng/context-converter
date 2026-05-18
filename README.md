# Context Converter API

> Convert any text or structured context to **JSON**, **TOML**, **YAML**, or **TOON** — and instantly discover which format is most efficient for your AI pipeline.

---

## What it does

| Feature | Description |
|---|---|
| **Multi-format conversion** | Parses raw text, key-value pairs, or existing JSON/YAML/TOML and re-serialises to your target format |
| **TOON format** | Token-Optimised Object Notation — a custom compact format purpose-built to reduce LLM token consumption |
| **AI effectiveness analysis** | Scores all four formats across token efficiency, clarity, parseability, and noise, then recommends the best one for your context |
| **Auto-detection** | No need to tell it the input format; the API tries JSON → YAML → TOML → key:value → raw text |
| **FastAPI foundation** | Automatic OpenAPI docs, async-ready, and modular for easy extension |

---

## Supported Formats

### JSON
Standard structured format. Highest LLM compatibility — virtually all models are heavily trained on JSON. Slightly verbose due to quotes, braces, and commas.

```json
{
  "role": "assistant",
  "task": "summarise documents",
  "max_tokens": 1024
}
```

### YAML
Indentation-based, minimal punctuation. Excellent for config-style contexts and system prompts. Widely used in DevOps and AI config files.

```yaml
role: assistant
task: summarise documents
max_tokens: 1024
```

### TOML
Section-based, human-readable. Best for flat or moderately nested configs. Common in Rust and Python tooling ecosystems.

```toml
role = "assistant"
task = "summarise documents"
max_tokens = 1024
```

### TOON (Token-Optimised Object Notation)
Custom compact notation designed to minimise token consumption while remaining unambiguous for LLMs.

```
role>assistant
task>summarise documents
max_tokens>1024
```

**TOON syntax rules:**
- `key>value` — scalar field
- `key:` followed by indented block — nested object
- `- item` — list element
- `#` — comment line

---

## Project Structure

```
context-converter/
├── app/
│   ├── main.py              # FastAPI app + middleware + router registration
│   ├── routers/
│   │   ├── convert.py       # POST /convert/ and POST /convert/all
│   │   └── analyze.py       # POST /analyze/
│   ├── services/
│   │   ├── converter.py     # Parsing + serialisation logic for all formats
│   │   └── analyzer.py      # Scoring engine + recommendation builder
│   └── models/
│       └── schemas.py       # Pydantic request/response models
├── tests/
│   └── test_api.py          # Pytest test suite (8 tests, all green)
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/you/context-converter.git
cd context-converter
# python -m venv .venv && source .venv/bin/activate
python3 -m venv venvMy && source venvMy/bin/activate
pip install -r requirements.txt
```

### 2. Run the server

```bash
uvicorn app.main:app --reload
```

API is live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

### 3. Run the tests

```bash
pytest tests/ -v
```

---

## API Reference

### `POST /convert/`
Convert context to a single target format.

**Request body:**
```json
{
  "context": "name: Alice\nage: 28\ncity: Paris",
  "format": "yaml",
  "pretty": true
}
```

**Response:**
```json
{
  "format": "yaml",
  "output": "name: Alice\nage: 28\ncity: Paris",
  "tokens_estimate": 12,
  "message": "Successfully converted to YAML"
}
```

`format` accepts: `json` | `toml` | `yaml` | `toon`

---

### `POST /convert/all`
Convert to all formats simultaneously. Useful for comparison or downstream routing.

**Query params:** `context` (string), `pretty` (bool, default `true`)

**Response:**
```json
{
  "json": { "output": "...", "tokens_estimate": 18 },
  "toml": { "output": "...", "tokens_estimate": 14 },
  "yaml": { "output": "...", "tokens_estimate": 11 },
  "toon": { "output": "...", "tokens_estimate":  8 }
}
```

---

### `POST /analyze/`
Score all formats for AI effectiveness and get a recommendation.

**Request body:**
```json
{
  "context": "role: assistant\ntask: summarise documents"
}
```

**Response:**
```json
{
  "best_format": "toon",
  "scores": [
    {
      "format": "toon",
      "score": 87,
      "tokens_estimate": 6,
      "pros": ["Lowest token count", "No quoting overhead", "Purpose-built for LLMs"],
      "cons": ["Not a standard format", "Less tooling support"]
    }
  ],
  "recommendation": "TOON is the most token-efficient choice. Use it when every token counts..."
}
```

---

## Scoring Dimensions

Each format is scored 0–100 across four dimensions (each 0–25):

| Dimension | What it measures |
|---|---|
| **Token efficiency** | Fewer tokens → higher score. Normalised across all four formats for the given input. |
| **Structure clarity** | How unambiguously an LLM can interpret the format based on training exposure. |
| **Parseability** | Can the LLM reuse the structure downstream without re-parsing? |
| **Noise level** | Punctuation and syntax overhead (quotes, braces, commas, brackets). |

---

## Extending the Project

The codebase is intentionally modular. Common extension points:

| Goal | Where to change |
|---|---|
| Add a new output format | Add a `convert_to_<fmt>` function in `services/converter.py` and register it in `FORMAT_MAP` |
| Add a new scoring dimension | Add the dimension score inside `services/analyzer.py → analyze_context()` |
| Add authentication | Add an `APIKeyMiddleware` in `app/main.py` |
| Add a database / history log | Create `app/services/storage.py` and wire it into the routers |
| Stream large context conversions | Replace `response_model` with `StreamingResponse` in the relevant router |

---

## Requirements

- Python 3.11+
- FastAPI, Uvicorn, Pydantic v2
- PyYAML, toml
- httpx, pytest (for tests)

See `requirements.txt` for pinned versions.

---

## License

MIT — use freely, modify openly.
