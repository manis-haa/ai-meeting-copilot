# AI Meeting Copilot

A multi-agent AI meeting assistant that converts meeting audio into structured insights using Whisper, LangGraph, and Llama 3.2.

## Features

- Meeting Audio Upload
- Whisper Speech-to-Text Transcription
- AI Meeting Summarization
- Decision Extraction
- Action Item Tracking
- Agent Workflow Visualization
- Local LLM Inference using Ollama

## Dashboard

![Home](screenshots/home.png)

## Meeting Summary

![Summary](screenshots/summary.png)

## Action Items & Agent Workflow

![Agents](screenshots/agents.png)

## Tech Stack

### Frontend
- React
- Vite
- Tailwind CSS

### Backend
- FastAPI

### AI Stack
- Whisper
- LangGraph
- Ollama
- Llama 3.2

## Workflow

Audio Upload
↓
Whisper Transcription
↓
Meeting Analysis Agent
↓
Decision Extraction Agent
↓
Task Extraction Agent
↓
Dashboard Visualization

## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Future Enhancements

- Email Follow-up Agent
- Meeting Knowledge Base (RAG)
- Automatic Meeting Joining
- Meeting Search

## Author

Manisha Anchuri