from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from agents.workflow import run_quality_review
from core.config import get_settings
from models.review_results import ReviewResult

router = APIRouter(prefix="/api", tags=["review"])


class ReviewRequest(BaseModel):
    source: str = Field(default="manual", description="manual or jira")
    requirement_text: str | None = None
    jira_issue_key: str | None = None

    @model_validator(mode="after")
    def _validate_source_payload(self):
        source = (self.source or "manual").strip().lower()
        if source not in {"manual", "jira"}:
            raise ValueError("source must be 'manual' or 'jira'")
        if source == "manual" and not (self.requirement_text or "").strip():
            raise ValueError("requirement_text is required when source='manual'")
        if source == "jira" and not (self.jira_issue_key or "").strip():
            raise ValueError("jira_issue_key is required when source='jira'")
        self.source = source
        return self


class ReviewResponse(BaseModel):
    source: str
    source_metadata: dict = Field(default_factory=dict)
    requirement_text: str
    review: ReviewResult


@router.get("/health")
def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "llm_model": settings.openai_model,
        "jira_enabled": bool(settings.jira_base_url and settings.jira_email and settings.jira_api_token),
    }


@router.post("/review", response_model=ReviewResponse)
def review_requirement(request: ReviewRequest):
    state = run_quality_review(
        {
            "source": request.source,
            "jira_issue_key": request.jira_issue_key or "",
            "requirement_text": request.requirement_text or "",
        }
    )

    if state.get("error"):
        raise HTTPException(status_code=400, detail=state["error"])

    review = state.get("review_result")
    if not review:
        raise HTTPException(status_code=500, detail="Review generation failed.")

    return ReviewResponse(
        source=state.get("source", request.source),
        source_metadata=state.get("source_metadata", {}),
        requirement_text=state.get("requirement_text", ""),
        review=review,
    )
