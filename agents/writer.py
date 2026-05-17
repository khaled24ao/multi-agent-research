"""
Writer Agent module.
Synthesizes research insights and structures them into a comprehensive written report.
"""

import os
import json
from typing import Dict, Any
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class WriterAgent:
    """
    Agent responsible for writing structured reports based on analyzed findings using Groq LLM.
    """
    def __init__(self) -> None:
        """
        Initializes the WriterAgent with a Groq client.
        """
        api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    def write(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Drafts a structured, publication-quality report based on analyzed findings.

        Args:
            analysis (Dict[str, Any]): The output from the AnalystAgent containing:
                - "insights": List of insights.
                - "patterns": List of patterns.
                - "credibility": Integrity score.
                - "gaps": Identified research gaps.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - "title": Title of the report.
                - "summary": Executive Summary of the report.
                - "findings": Summary of Key Findings.
                - "report": The full report body in markdown, including:
                    * Executive Summary
                    * Key Findings
                    * Details
                    * Conclusion
        """
        fallback_output: Dict[str, Any] = {
            "title": "Fallback: Research Report Draft",
            "summary": "Fallback: Unable to generate executive summary.",
            "findings": "Fallback: Unable to generate findings summary.",
            "report": "# Research Report\n\nFallback: No report body generated."
        }

        if not self.client:
            fallback_output["summary"] = "Error: GROQ_API_KEY not set."
            return fallback_output

        system_prompt = (
            "You are a professional Writer Agent. Your goal is to craft highly detailed, structured reports.\n"
            "Using the provided analysis data, write an outstanding, publication-quality research report.\n"
            "The report must be well-structured and written in professional Markdown syntax.\n"
            "You must return your response as a valid JSON object containing exactly the following keys:\n"
            "- \"title\": A compelling, professional title for the report.\n"
            "- \"summary\": A clear, concise Executive Summary paragraph.\n"
            "- \"findings\": A summary paragraph of the Key Findings.\n"
            "- \"report\": The complete, full-length report body in Markdown. The report body MUST include the following sections:\n"
            "  * Executive Summary\n"
            "  * Key Findings\n"
            "  * Details (diving deep into the insights, patterns, and source credibility)\n"
            "  * Conclusion (including how to address the identified research gaps)\n\n"
            "JSON format example:\n"
            "{\n"
            '  "title": "Compelling Title",\n'
            '  "summary": "Executive summary paragraph...",\n'
            '  "findings": "Key findings summary paragraph...",\n'
            '  "report": "# Compelling Title\\n\\n## Executive Summary\\n..." \n'
            "}"
        )

        user_prompt = f"Analysis Data to Synthesize:\n{json.dumps(analysis, indent=2)}"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )

            response_text = response.choices[0].message.content
            if response_text:
                data = json.loads(response_text)
                return {
                    "title": data.get("title", fallback_output["title"]),
                    "summary": data.get("summary", fallback_output["summary"]),
                    "findings": data.get("findings", fallback_output["findings"]),
                    "report": data.get("report", fallback_output["report"])
                }
        except Exception as e:
            fallback_output["report"] = f"# Error\n\nAn error occurred while generating the report draft: {str(e)}"

        return fallback_output

def write(analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to draft a report using WriterAgent.

    Args:
        analysis (Dict[str, Any]): Analysis data dictionary.

    Returns:
        Dict[str, Any]: The written draft structure.
    """
    return WriterAgent().write(analysis)
