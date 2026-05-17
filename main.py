"""
Main orchestrator and FastAPI application for the Multi-Agent Research System.
Coordinates the agent pipeline: Researcher -> Analyst -> Writer -> Reviewer.
"""

import sys

# Ensure UTF-8 output encoding on Windows terminals to support emojis
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        # Fallback for environments where stdout cannot be reconfigured
        pass

from typing import Dict, Any
from fastapi import FastAPI, Query
from agents.researcher import research
from agents.analyst import analyze
from agents.writer import write
from agents.reviewer import review

def run_pipeline(topic: str) -> Dict[str, Any]:
    """
    Executes the full multi-agent research pipeline.
    
    Flow: Researcher -> Analyst -> Writer -> Reviewer

    Args:
        topic (str): The subject or query to perform research on.

    Returns:
        Dict[str, Any]: Structured dictionary containing:
            - "topic": Original topic researched.
            - "quality_score": Quality score assigned by Reviewer (1-10).
            - "approved": Approval status (boolean).
            - "report": Final polished markdown report text.
            - "pipeline": Intermediate data payload from each agent stage.
    """
    print(f"🔍 Researching: {topic}")
    research_data = research(topic)
    
    print("🧠 Analyzing...")
    analysis = analyze(research_data)
    
    print("✍️ Writing report...")
    report = write(analysis)
    
    print("✅ Reviewing...")
    final = review(report)
    
    return {
        "topic": topic,
        "quality_score": final["score"],
        "approved": final["approved"],
        "report": final["final_report"],
        "pipeline": {
            "research": research_data,
            "analysis": analysis,
            "report": report,
            "review": final
        }
    }

# Initialize FastAPI application
app = FastAPI(title="Multi-Agent Research System")

@app.post("/research")
async def research_topic(topic: str = Query(..., description="The topic to research")) -> Dict[str, Any]:
    """
    HTTP POST Endpoint to trigger the research pipeline on a specific topic.

    Args:
        topic (str): The topic to research.

    Returns:
        Dict[str, Any]: Complete pipeline results, scores, and the final report.
    """
    result: Dict[str, Any] = run_pipeline(topic)
    return result

@app.get("/health")
async def health() -> Dict[str, Any]:
    """
    HTTP GET Health check endpoint for verifying the API server and agent count.

    Returns:
        Dict[str, Any]: JSON object with health status and number of configured agents.
    """
    return {"status": "ok", "agents": 4}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
