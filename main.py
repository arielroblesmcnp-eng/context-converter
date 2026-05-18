from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import convert, analyze

app = FastAPI(
    title="Context Converter API",
    description="Convert text/context to JSON, TOML, YAML, TOML and analyze AI effectiveness",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(convert.router, prefix="/convert", tags=["Convert"])
app.include_router(analyze.router, prefix="/analyze", tags=["Analyze"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Context Converter API is running"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
