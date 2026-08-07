from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, StateGraph

from agents.reviewer import RequirementReviewer
from core.config import get_settings
from models.review_results import ReviewResult
from services.jira_client import JiraClient, JiraClientError


class ReviewState(TypedDict, total=False):
    source: Literal["jira", "manual"]
    jira_issue_key: str
    requirement_text: str
    source_metadata: dict
    review_result: ReviewResult
    error: str


def _fetch_requirement(state: ReviewState) -> ReviewState:
    settings = get_settings()
    source = state.get("source", "manual")

    if source == "jira":
        issue_key = state.get("jira_issue_key", "").strip()
        if not issue_key:
            return {**state, "error": "jira_issue_key is required when source='jira'."}

        client = JiraClient(settings)
        try:
            issue = client.fetch_requirement(issue_key)
        except JiraClientError as exc:
            return {**state, "error": str(exc)}

        return {
            **state,
            "requirement_text": issue.requirement_text,
            "source_metadata": {"jira_issue_key": issue.issue_key},
        }

    if not state.get("requirement_text", "").strip():
        return {**state, "error": "requirement_text is required when source='manual'."}

    return state


def _review_requirement(state: ReviewState) -> ReviewState:
    if state.get("error"):
        return state

    settings = get_settings()
    reviewer = RequirementReviewer(settings)
    result = reviewer.review(
        requirement_text=state.get("requirement_text", ""),
        source=state.get("source", "manual"),
    )
    return {**state, "review_result": result}


def build_graph():
    graph = StateGraph(ReviewState)
    graph.add_node("fetch_requirement", _fetch_requirement)
    graph.add_node("review_requirement", _review_requirement)
    graph.set_entry_point("fetch_requirement")
    graph.add_edge("fetch_requirement", "review_requirement")
    graph.add_edge("review_requirement", END)
    return graph.compile()


_GRAPH = build_graph()


def run_quality_review(state: ReviewState) -> ReviewState:
    return _GRAPH.invoke(state)
