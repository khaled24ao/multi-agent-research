"""
Reviewer Agent module.
Evaluates, refines, and approves reports drafted by the Writer Agent.
"""

import os
import json
from typing import Dict, Any
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class ReviewerAgent:
    """
    Agent responsible for reviewing drafted reports, providing feedback, scoring quality,
    and outputting the finalized report using Groq LLM.
    """
    def __init__(self) -> None:
        """
        Initializes the ReviewerAgent with a Groq client.
        """
        api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    def review(self, report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reviews and refines the drafted research report for quality, correctness, and structure.

        Args:
            report (Dict[str, Any]): The output from the WriterAgent containing:
                - "title": Report title.
                - "summary": Executive summary.
                - "findings": Key findings.
                - "report": Markdown text of the drafted report.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - "score": Quality score (integer 1-10).
                - "feedback": Structural feedback and suggested improvements.
                - "approved": Approval status (boolean).
                - "final_report": The polished, corrected, and finalized report body in Markdown.
        """
        fallback_output: Dict[str, Any] = {
            "score": 5,
            "feedback": "Fallback: Reviewer could not evaluate the report due to system limitations.",
            "approved": False,
            "final_report": report.get("report", "# Fallback Report\n\nNo report text provided.")
        }

        if not self.client:
            fallback_output["feedback"] = "Error: GROQ_API_KEY not set. Review skipped."
            return fallback_output

        system_prompt = (
            "You are a rigorous, highly critical Reviewer Agent. Your goal is to review, polish, and evaluate drafted research reports.\n"
            "Examine the report's content, grammar, layout, tone, flow, and completeness.\n"
            "Perform the following tasks:\n"
            "1. Score the drafted report's quality from 1 to 10 (integer).\n"
            "2. Provide constructive feedback detailing areas of strength and specific areas needing improvement.\n"
            "3. Determine if the report is approved for publication (approved is true if the score is 7 or higher, otherwise false).\n"
            "4. Refine the markdown report, fixing any typos, improving wording, layout flow, and format consistency to produce a polished final_report.\n\n"
            "You must return your response as a valid JSON object in this exact format:\n"
            "{\n"
            '  "score": 8,\n'
            '  "feedback": "Detailed feedback string goes here...",\n'
            '  "approved": true,\n'
            '  "final_report": "# Compelling Title\\n\\n## Executive Summary\\n..." \n'
            "}"
        )

        user_prompt = f"Report Draft to Review:\n{json.dumps(report, indent=2)}"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2
            )

            response_text = response.choices[0].message.content
            if response_text:
                data = json.loads(response_text)
                return {
                    "score": int(data.get("score", fallback_output["score"])),
                    "feedback": data.get("feedback", fallback_output["feedback"]),
                    "approved": bool(data.get("approved", fallback_output["approved"])),
                    "final_report": data.get("final_report", fallback_output["final_report"])
                }
        except Exception as e:
            fallback_output["feedback"] = f"Error during review: {str(e)}"

        return fallback_output

def review(report: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to review a report using ReviewerAgent.

    Args:
        report (Dict[str, Any]): The report draft to review.

    Returns:
        Dict[str, Any]: Structured review output.
    """
    return ReviewerAgent().review(report)
