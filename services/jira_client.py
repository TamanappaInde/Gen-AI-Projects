from __future__ import annotations

from dataclasses import dataclass

import requests

from core.config import Settings


class JiraClientError(Exception):
    pass


@dataclass
class JiraRequirement:
    issue_key: str
    requirement_text: str


class JiraClient:
    def __init__(self, settings: Settings):
        self._settings = settings

    def fetch_requirement(self, issue_key: str) -> JiraRequirement:
        if not self._settings.jira_base_url or not self._settings.jira_email or not self._settings.jira_api_token:
            raise JiraClientError("Jira credentials are not configured. Set JIRA_BASE_URL, JIRA_EMAIL, and JIRA_API_TOKEN.")

        url = f"{self._settings.jira_base_url.rstrip('/')}/rest/api/3/issue/{issue_key}"
        params = {"fields": "summary,description"}

        try:
            response = requests.get(
                url,
                params=params,
                auth=(self._settings.jira_email, self._settings.jira_api_token),
                timeout=self._settings.jira_timeout_seconds,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise JiraClientError(f"Failed to fetch Jira issue {issue_key}: {exc}") from exc

        payload = response.json()
        fields = payload.get("fields", {})
        summary = fields.get("summary") or ""
        description = self._extract_description_text(fields.get("description"))

        requirement_text = f"Summary: {summary}\n\nDescription:\n{description}".strip()
        if not requirement_text:
            raise JiraClientError(f"Issue {issue_key} does not contain summary/description text.")

        return JiraRequirement(issue_key=issue_key, requirement_text=requirement_text)

    @staticmethod
    def _extract_description_text(description_field: dict | None) -> str:
        if not description_field:
            return ""

        # Jira cloud description is Atlassian Document Format (ADF).
        parts: list[str] = []

        def walk(nodes: list[dict] | None) -> None:
            if not nodes:
                return
            for node in nodes:
                if node.get("type") == "text":
                    parts.append(node.get("text", ""))
                walk(node.get("content"))

        walk(description_field.get("content"))
        return " ".join(part.strip() for part in parts if part and part.strip())
