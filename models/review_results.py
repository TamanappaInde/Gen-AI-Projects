from pydantic import BaseModel, Field


class ReviewResult(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    summary: str
    is_clear: bool
    is_correct: bool
    missing_roles: list[str] = Field(default_factory=list)
    missing_items: list[str] = Field(default_factory=list)
    ambiguities: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    correctness_issues: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)