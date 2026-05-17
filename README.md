# Multi-Agent Research System

A modular and highly robust multi-agent AI system designed to automate comprehensive research, critical analysis, report writing, and quality review. 

By separating duties among specialist agents, the system achieves a level of depth, factuality, and polish that exceeds standard single-prompt LLM generation.

---

## What is Multi-Agent AI?

Multi-Agent AI is a paradigm where complex tasks are decomposed and assigned to multiple specialized AI agents. Each agent acts as an expert in a specific domain, equipped with unique instructions (system prompts), tools, and validation rules. 

Instead of a single large model attempting to research, analyze, draft, and self-correct all at once (which often leads to hallucinations or shallow analysis), the agents work collaboratively in a pipeline. The output of one agent becomes the context for the next, introducing a structured workflow that mimics professional human research and editorial teams.

---

## System Architecture

The workflow progresses sequentially through the following pipeline:

```text
       +------+       +------------+       +----------+       +--------+       +----------+       +--------+
       | User | ----> | Researcher | ----> | Analyst  | ----> | Writer | ----> | Reviewer | ----> | Report |
       +------+       +------------+       +----------+       +--------+       +----------+       +--------+
```

1. **User**: Requests research on a specific topic.
2. **Researcher**: Searches the web using DuckDuckGo Search, filters sources, and extracts key facts.
3. **Analyst**: Scrutinizes facts, identifies trends, grades credibility, and flags research gaps.
4. **Writer**: Structures all insights into a publication-ready Markdown report draft.
5. **Reviewer**: Evaluates formatting/correctness, scores quality, provides feedback, and refines the report into its finalized state.

---

## How Each Agent Works

### 1. Researcher Agent (`agents/researcher.py`)
* **Role**: Information harvester.
* **Input**: `topic: str`
* **Workflow**: 
  1. Executes a web search query for the given topic using the DuckDuckGo Search tool.
  2. Aggregates results from up to 5 sources (titles, URLs, and text snippets).
  3. Uses Groq `llama-3.3-70b-versatile` to parse the search results and extract a list of 5-10 clean, verified facts.
* **Returns**: `{topic: str, sources: list, facts: list, raw_data: str}`

### 2. Analyst Agent (`agents/analyst.py`)
* **Role**: Critical evaluator and strategist.
* **Input**: `research_data: dict` (Output from the Researcher Agent)
* **Workflow**:
  1. Evaluates the list of facts and source materials.
  2. Uses Groq to identify deep structural trends, patterns, and qualitative insights.
  3. Scores the credibility of findings on a scale from 1 to 10.
  4. Flags knowledge gaps or discrepancies where further research is recommended.
* **Returns**: `{insights: list, patterns: list, credibility: int, gaps: list}`

### 3. Writer Agent (`agents/writer.py`)
* **Role**: Master draft composer.
* **Input**: `analysis: dict` (Output from the Analyst Agent)
* **Workflow**:
  1. Synthesizes the qualitative insights and structural patterns.
  2. Drafts a cohesive, publication-quality report in professional Markdown.
  3. Includes mandatory sections: *Executive Summary*, *Key Findings*, *Details*, and *Conclusion*.
* **Returns**: `{title: str, summary: str, findings: str, report: str}`

### 4. Reviewer Agent (`agents/reviewer.py`)
* **Role**: Strict quality editor and gatekeeper.
* **Input**: `report: dict` (Output from the Writer Agent)
* **Workflow**:
  1. Inspects the draft report for grammar, structure, tone, and completeness.
  2. Assesses the overall quality and scores it from 1 to 10 (approves if score >= 7).
  3. Formulates constructive, detailed review feedback.
  4. Corrects minor typos and refines layout formatting to produce the finalized report text.
* **Returns**: `{score: int, feedback: str, approved: bool, final_report: str}`

---

## API Endpoints

The system is exposed as a high-performance REST API powered by FastAPI:

### 1. **Run Research Pipeline**
* **Endpoint**: `POST /research`
* **Query Parameter**: `topic` (string)
* **Description**: Triggers the full sequential multi-agent research pipeline and returns the complete execution logs and final report.

### 2. **Health Check**
* **Endpoint**: `GET /health`
* **Description**: Verifies if the FastAPI server is running and displays the count of operational agents.

---

## Setup & Running Instructions

### 1. Clone & Navigate
```bash
cd multi-agent-research
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your Groq API key:
```bash
cp .env.example .env
```
Inside `.env`:
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the API Server
Start the Uvicorn ASGI server:
```bash
python main.py
```
The server will boot up and listen locally at `http://localhost:7860`.

---

## Example Output

When triggering a request:
`POST http://localhost:7860/research?topic=artificial+intelligence+trends+2026`

The JSON response will look similar to this:

```json
{
  "topic": "artificial intelligence trends 2026",
  "quality_score": 9,
  "approved": true,
  "report": "# The Horizon of Intelligence: Key AI Trends for 2026\n\n## Executive Summary\n...",
  "pipeline": {
    "research": {
      "topic": "artificial intelligence trends 2026",
      "sources": [
        "https://example.com/source-1",
        "https://example.com/source-2"
      ],
      "facts": [
        "Agentic workflows and multi-agent frameworks dominate enterprise deployment.",
        "Edge-based SLMs (Small Language Models) perform 80% of consumer-facing AI operations."
      ],
      "raw_data": "..."
    },
    "analysis": {
      "insights": [
        "A shifting paradigm from centralized large language models to federated local models."
      ],
      "patterns": [
        "High convergence on agent autonomy and privacy-centric deployments."
      ],
      "credibility": 9,
      "gaps": [
        "Lack of standardized benchmark datasets evaluating cross-agent communication protocols."
      ]
    },
    "report": {
      "title": "The Horizon of Intelligence: Key AI Trends for 2026",
      "summary": "...",
      "findings": "...",
      "report": "..."
    },
    "review": {
      "score": 9,
      "feedback": "The report is highly comprehensive, structures the findings clearly, and outlines clear action items.",
      "approved": true,
      "final_report": "# The Horizon of Intelligence: Key AI Trends for 2026\n\n## Executive Summary\n..."
    }
  }
}
```
