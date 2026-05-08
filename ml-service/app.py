"""FastAPI wrapper around the API categorization prototype.

The model code remains in ../ml-categorization for now so the research runner
and the MVP service use the same taxonomy and embedding logic.
"""

from functools import lru_cache
from pathlib import Path
import sys
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


PROTO_ROOT = Path(__file__).resolve().parents[1] / "ml-categorization"
if str(PROTO_ROOT) not in sys.path:
    sys.path.insert(0, str(PROTO_ROOT))

from embeddings_clf import EmbeddingClassifier  # noqa: E402


MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

app = FastAPI(
    title="HivePoint ML Categorization Service",
    version="0.1.0",
)


class ClassifyRequest(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=10, max_length=2000)
    topKTags: int = Field(default=3, ge=1, le=10)


class TagSuggestion(BaseModel):
    tag: str
    score: float


class ClassifyResponse(BaseModel):
    category: str
    categoryScore: float
    tags: list[TagSuggestion]
    method: Literal["embeddings"] = "embeddings"
    model: str = MODEL_NAME


@lru_cache(maxsize=1)
def get_classifier() -> EmbeddingClassifier:
    return EmbeddingClassifier(model_name=MODEL_NAME)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/classify", response_model=ClassifyResponse)
def classify(payload: ClassifyRequest) -> ClassifyResponse:
    try:
        text = f"{payload.title}. {payload.description}"
        result = get_classifier().predict_with_scores(
            text,
            top_k_tags=payload.topKTags,
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="MODEL_UNAVAILABLE") from exc

    return ClassifyResponse(
        category=result["category"],
        categoryScore=result["category_score"],
        tags=result["tags"],
    )
