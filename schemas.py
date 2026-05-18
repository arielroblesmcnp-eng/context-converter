from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class OutputFormat(str, Enum):
    json = "json"
    toml = "toml"
    yaml = "yaml"
    toon = "toon"  # simplified/narrative format for AI contexts


class ConvertRequest(BaseModel):
    context: str = Field(..., min_length=1, description="Raw text or structured context to convert")
    format: OutputFormat = Field(OutputFormat.json, description="Target output format")
    pretty: bool = Field(True, description="Pretty-print the output")

    model_config = {
        "json_schema_extra": {
            "example": {
                "context": "name: John\nage: 30\ncity: New York",
                "format": "yaml",
                "pretty": True,
            }
        }
    }


class ConvertResponse(BaseModel):
    format: str
    output: str
    tokens_estimate: int
    message: Optional[str] = None


class AnalyzeRequest(BaseModel):
    context: str = Field(..., min_length=1, description="Context to analyze for AI effectiveness")

    model_config = {
        "json_schema_extra": {
            "example": {
                "context": "You are a helpful assistant. The user wants to book a flight to NYC."
            }
        }
    }


class FormatScore(BaseModel):
    format: str
    score: int  # 0-100
    tokens_estimate: int
    pros: list[str]
    cons: list[str]


class AnalyzeResponse(BaseModel):
    best_format: str
    scores: list[FormatScore]
    recommendation: str
