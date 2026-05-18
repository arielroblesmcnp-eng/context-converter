from fastapi import APIRouter, HTTPException

from app.models.schemas import ConvertRequest, ConvertResponse
from app.services.converter import FORMAT_MAP

router = APIRouter()


@router.post("/", response_model=ConvertResponse, summary="Convert context to a target format")
def convert(request: ConvertRequest) -> ConvertResponse:
    """
    Convert raw text or structured context to **JSON**, **TOML**, **YAML**, or **TOON**.

    The endpoint auto-detects the input structure (JSON → YAML → TOML → key:value → raw text)
    and produces the requested output format.
    """
    converter = FORMAT_MAP.get(request.format.value)
    if not converter:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")

    try:
        output, tokens = converter(request.context, pretty=request.pretty)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Conversion failed: {exc}") from exc

    return ConvertResponse(
        format=request.format.value,
        output=output,
        tokens_estimate=tokens,
        message=f"Successfully converted to {request.format.value.upper()}",
    )


@router.post("/all", summary="Convert context to all formats at once")
def convert_all(context: str, pretty: bool = True) -> dict:
    """Return the context converted to every supported format simultaneously."""
    results = {}
    for fmt, converter in FORMAT_MAP.items():
        try:
            output, tokens = converter(context, pretty=pretty)
            results[fmt] = {"output": output, "tokens_estimate": tokens}
        except Exception as exc:  # noqa: BLE001
            results[fmt] = {"error": str(exc)}
    return results
