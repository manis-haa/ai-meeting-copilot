# Task Extraction Agent

This step adds `TaskExtractionAgent` as the next LangGraph node after
`MeetingAnalysisAgent`.

## Workflow

```text
MeetingAnalysisAgent
        |
        v
TaskExtractionAgent
        |
        v
END
```

Both agents use the local Ollama model configured in `backend/.env`:

```dotenv
OLLAMA_MODEL=llama3.2
```

## `/analyze-meeting` Response

The endpoint now returns meeting analysis plus extracted tasks:

```json
{
  "status": "processed",
  "transcript_length": 189,
  "summary": "...",
  "key_discussion_points": ["..."],
  "decisions_made": ["..."],
  "tasks": [
    {
      "action_item": "finish the dashboard",
      "owner": "Rahul",
      "deadline": "Friday"
    }
  ]
}
```

No email generation, reminders, FAISS, or RAG were added in this step.
