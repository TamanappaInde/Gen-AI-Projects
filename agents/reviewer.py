from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from agents.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from core.config import Settings
from models.review_results import ReviewResult


class RequirementReviewer:
    def __init__(self, settings: Settings):
        self._settings = settings

    def review(self, requirement_text: str, source: str) -> ReviewResult:
        if self._settings.openai_api_key:
            return self._review_with_llm(requirement_text=requirement_text, source=source)
        return self._review_with_heuristics(requirement_text=requirement_text)

    def _review_with_llm(self, requirement_text: str, source: str) -> ReviewResult:
        model = ChatOpenAI(
            model=self._settings.openai_model,
            temperature=self._settings.openai_temperature,
            api_key=self._settings.openai_api_key,
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                ("user", USER_PROMPT_TEMPLATE),
            ]
        )

        chain = prompt | model.with_structured_output(ReviewResult)
        return chain.invoke({"requirement_text": requirement_text, "source": source})

    def _review_with_heuristics(self, requirement_text: str) -> ReviewResult:
        text = requirement_text.lower()
        missing_items: list[str] = []
        ambiguities: list[str] = []
        missing_roles: list[str] = []

        if "acceptance criteria" not in text:
            missing_items.append("Acceptance criteria are missing")
        if "as a" not in text and "user" not in text and "admin" not in text:
            missing_roles.append("No explicit actor/role identified")
        if "quickly" in text or "efficient" in text or "proper" in text:
            ambiguities.append("Contains subjective wording (e.g., quickly/efficient/proper)")
        if "shall" not in text and "must" not in text and "should" in text:
            ambiguities.append("Uses soft commitments ('should') instead of explicit obligation")

        recommendations = [
            "Add actor-based stories, e.g. 'As a <role>, I want ... so that ...'.",
            "Define measurable acceptance criteria and edge cases.",
            "Add validation rules and notification behavior for failure scenarios.",
        ]

        score = 100 - (len(missing_items) * 15 + len(missing_roles) * 15 + len(ambiguities) * 10)
        score = max(0, min(100, score))

        return ReviewResult(
            overall_score=score,
            summary="Heuristic review completed because OPENAI_API_KEY is not configured.",
            is_clear=len(ambiguities) == 0,
            is_correct=True,
            missing_roles=missing_roles,
            missing_items=missing_items,
            ambiguities=ambiguities,
            contradictions=[],
            correctness_issues=[],
            clarifying_questions=[
                "What are the exact validation rules for uploaded documents?",
                "Which user roles receive notifications and through which channel?",
                "What is the maximum allowed processing time?",
            ],
            recommendations=recommendations,
        )
