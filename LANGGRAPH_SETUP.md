# LangGraph Meeting Analysis Setup

This step adds only a minimal LangGraph workflow. It does not generate
summaries, extract tasks, or call an LLM.

## Endpoint

```text
POST /analyze-meeting
```

Request body:

```json
{
  "transcript": "hello meeting"
}
```

Response:

```json
{
  "status": "processed",
  "transcript_length": 13
}
```

## Changed Files

- `backend/agents/meeting_analysis_workflow.py`: defines the LangGraph state,
  one node named `MeetingAnalysisAgent`, and a compiled workflow.
- `backend/app.py`: adds the `/analyze-meeting` endpoint.
- `backend/requirements.txt`: adds `langgraph`.

## Run Backend

```powershell
cd "$env:USERPROFILE\OneDrive\Desktop\ai-meeting-copilot\backend"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```
