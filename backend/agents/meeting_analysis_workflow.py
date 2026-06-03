import json
import os
from typing import TypedDict
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from langgraph.graph import END, StateGraph

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_OLLAMA_MODEL = "llama3"


class MeetingAnalysisState(TypedDict):
    transcript: str
    status: str
    transcript_length: int
    summary: str
    key_discussion_points: list[str]
    decisions_made: list[str]
    tasks: list[dict[str, str]]


class MeetingAnalysisError(RuntimeError):
    pass


def build_analysis_prompt(transcript: str) -> str:
    return f"""
You are MeetingAnalysisAgent for an AI Meeting Copilot.

Analyze the meeting transcript and return only valid JSON with this exact shape:
{{
  "summary": "A concise meeting summary in 2-4 sentences.",
  "key_discussion_points": ["Short discussion point 1", "Short discussion point 2"],
  "decisions_made": ["Decision 1", "Decision 2"]
}}

If no decisions were made, return an empty decisions_made list.

Transcript:
{transcript}
""".strip()


def build_task_extraction_prompt(transcript: str) -> str:
    return f"""
You are TaskExtractionAgent for an AI Meeting Copilot.

Extract action items from the meeting transcript and return only valid JSON.

Return this JSON shape:
{{
  "tasks": [
    {{
      "action_item": "...",
      "owner": "...",
      "deadline": "..."
    }}
  ]
}}

Rules:
- Include only real action items from the transcript.
- Do not invent owners or deadlines.
- Do not copy the placeholder value "...".
- The action_item should describe what needs to be done.
- The owner should be the person assigned to the work.
- The deadline should be the due date or time phrase from the transcript.
- If no action items exist, return "tasks": [].

Transcript:
{transcript}
""".strip()


def parse_ollama_json(response_text: str) -> dict[str, object]:
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        start = response_text.find("{")
        end = response_text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise MeetingAnalysisError("Ollama returned an invalid analysis response")

        try:
            return json.loads(response_text[start : end + 1])
        except json.JSONDecodeError as error:
            raise MeetingAnalysisError(
                "Ollama returned an invalid analysis response"
            ) from error


def normalize_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []

    return [str(item).strip() for item in value if str(item).strip()]


def call_ollama(prompt: str, error_context: str) -> dict[str, object]:
    ollama_url = os.getenv("OLLAMA_URL", DEFAULT_OLLAMA_URL)
    ollama_model = os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    payload = {
        "model": ollama_model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0,
            "top_p": 0.2,
        },
    }
    request = Request(
        ollama_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise MeetingAnalysisError(
            f"Ollama could not run the {ollama_model} model. Run: ollama pull {ollama_model}"
        ) from error
    except URLError as error:
        raise MeetingAnalysisError(
            "Ollama is not running. Start Ollama and try again."
        ) from error
    except TimeoutError as error:
        raise MeetingAnalysisError(f"Ollama {error_context} timed out") from error

    return parse_ollama_json(response_data.get("response", ""))


def call_ollama_for_analysis(transcript: str) -> dict[str, object]:
    return call_ollama(build_analysis_prompt(transcript), "analysis")


def call_ollama_for_task_extraction(transcript: str) -> dict[str, object]:
    return call_ollama(build_task_extraction_prompt(transcript), "task extraction")


def MeetingAnalysisAgent(state: MeetingAnalysisState) -> MeetingAnalysisState:
    transcript = state["transcript"]
    analysis = call_ollama_for_analysis(transcript)

    return {
        **state,
        "status": "processed",
        "transcript_length": len(transcript),
        "summary": str(analysis.get("summary", "")).strip(),
        "key_discussion_points": normalize_list(
            analysis.get("key_discussion_points")
        ),
        "decisions_made": normalize_list(analysis.get("decisions_made")),
    }


def normalize_tasks(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        return []

    tasks = []
    for item in value:
        if not isinstance(item, dict):
            continue

        action_item = str(item.get("action_item", "")).strip()
        if not action_item or action_item in {"...", "Clear task description"}:
            continue

        owner = str(item.get("owner", "Not specified")).strip() or "Not specified"
        deadline = str(item.get("deadline", "Not specified")).strip() or "Not specified"
        if owner == "...":
            owner = "Not specified"
        if deadline == "...":
            deadline = "Not specified"
        tasks.append(
            {
                "action_item": action_item,
                "owner": owner,
                "deadline": deadline,
            }
        )

    return tasks


def TaskExtractionAgent(state: MeetingAnalysisState) -> MeetingAnalysisState:
    transcript = state["transcript"]
    task_extraction = call_ollama_for_task_extraction(transcript)

    return {
        **state,
        "tasks": normalize_tasks(task_extraction.get("tasks")),
    }


def build_meeting_analysis_workflow():
    workflow = StateGraph(MeetingAnalysisState)
    workflow.add_node("MeetingAnalysisAgent", MeetingAnalysisAgent)
    workflow.add_node("TaskExtractionAgent", TaskExtractionAgent)
    workflow.set_entry_point("MeetingAnalysisAgent")
    workflow.add_edge("MeetingAnalysisAgent", "TaskExtractionAgent")
    workflow.add_edge("TaskExtractionAgent", END)
    return workflow.compile()


meeting_analysis_workflow = build_meeting_analysis_workflow()


def analyze_meeting_transcript(
    transcript: str,
) -> dict[str, int | str | list[str] | list[dict[str, str]]]:
    result = meeting_analysis_workflow.invoke(
        {
            "transcript": transcript,
            "status": "",
            "transcript_length": 0,
            "summary": "",
            "key_discussion_points": [],
            "decisions_made": [],
            "tasks": [],
        }
    )

    return {
        "status": result["status"],
        "transcript_length": result["transcript_length"],
        "summary": result["summary"],
        "key_discussion_points": result["key_discussion_points"],
        "decisions_made": result["decisions_made"],
        "tasks": result["tasks"],
    }
