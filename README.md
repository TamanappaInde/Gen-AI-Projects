# Requirement Quality Review Agent

End-to-end QA assistant that:
- Fetches requirement text from Jira, or accepts manual requirement text.
- Reviews requirement quality using LangChain + LangGraph + GPT-4o-mini.
- Detects missing roles, ambiguity, correctness gaps, and clarifying questions.
- Provides a frontend dashboard and backend API.

## Tech Stack

- Backend: FastAPI
- Workflow: LangGraph
- LLM orchestration: LangChain + OpenAI GPT-4o-mini
- Frontend: HTML/CSS/JavaScript (served by FastAPI)

## Project Structure

```
Requirement_Quality_Review_Agent/
	app.py
	requirements.txt
	.env.example
	README.md
	api/
		routes.py
	agents/
		prompts.py
		reviewer.py
		workflow.py
	core/
		config.py
	services/
		jira_client.py
	models/
		review_results.py
	static/
		index.html
		styles.css
		app.js
```

## Setup

1. Create and activate virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create env file:

```bash
copy .env.example .env
```

4. Fill values in `.env`:
- `OPENAI_API_KEY`
- `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` (for Jira ingestion)

## Run

```bash
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

Open:
- UI: http://127.0.0.1:8000
- Health: http://127.0.0.1:8000/api/health

## API

### POST `/api/review`

Manual requirement:

```json
{
	"source": "manual",
	"requirement_text": "As a compliance officer, I must validate uploaded KYC documents within 2 minutes. Acceptance criteria: ..."
}
```

Jira requirement:

```json
{
	"source": "jira",
	"jira_issue_key": "PROJ-123"
}
```

## Notes

- If `OPENAI_API_KEY` is missing, app falls back to deterministic heuristic review.
- Jira description is parsed from Atlassian Document Format (ADF) recursively.
