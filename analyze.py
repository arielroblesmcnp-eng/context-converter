from fastapi import APIRouter, HTTPException

from app.models.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.analyzer import analyze_context, build_recommendation

router = APIRouter()


@router.post("/", response_model=AnalyzeResponse, summary="Compare format effectiveness for AI")
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Analyze which output format is most effective for feeding the given context to an LLM.

    Scores each format across four dimensions:
    - **Token efficiency** – fewer tokens = lower cost and less context pressure
    - **Structure clarity** – how unambiguous the format is for an LLM
    - **Parseability** – can the LLM re-use the structure without extra parsing?
    - **Noise level** – punctuation / syntax overhead
    """
    try:
        scores = analyze_context(request.context)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Analysis failed: {exc}") from exc

    recommendation = build_recommendation(scores)

    return AnalyzeResponse(
        best_format=scores[0].format,
        scores=scores,
        recommendation=recommendation,
    )
