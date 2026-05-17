"""
Analyst Agent module.
Analyzes research data to identify patterns, insights, credibility score, and missing gaps.
"""

import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class AnalystAgent:
    """
    Agent responsible for analyzing and evaluating research results using Groq LLM.
    """
    def __init__(self) -> None:
        """
        Initializes the AnalystAgent with a Groq client.
        """
        api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    def analyze(self, research_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes the researcher's output to identify patterns, insights, credibility, and gaps.

        Args:
            research_data (Dict[str, Any]): The output dictionary from the ResearcherAgent containing:
                - "topic": The research topic.
                - "sources": List of sources.
                - "facts": List of extracted facts.
                - "raw_data": Raw search content.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - "insights": List of key qualitative insights.
                - "patterns": List of identified patterns or trends.
                - "credibility": Integrity/credibility score (integer 1-10).
                - "gaps": List of missing information or research gaps.
        """
        fallback_output: Dict[str, Any] = {
            "insights": ["Fallback: Unable to perform detailed LLM analysis."],
            "patterns": ["Fallback: Pattern analysis skipped."],
            "credibility": 5,
            "gaps": ["Fallback: Gaps analysis skipped."]
        }

        if not self.client:
            fallback_output["insights"] = ["Error: GROQ_API_KEY not set. Analysis skipped."]
            return fallback_output

        system_prompt = (
            "You are an expert Analyst Agent. Your role is to critically analyze research data.\n"
            "Examine the topic, the extracted facts, and the sources provided by the researcher.\n"
            "Perform the following tasks:\n"
            "1. Identify deep insights and implications from the facts.\n"
            "2. Identify structural patterns, themes, or trends across the sources.\n"
            "3. Assess the credibility of the sources and findings, scoring it from 1 to 10 (integer).\n"
            "4. Identify any missing information, discrepancies, or research gaps.\n\n"
            "You must return your response as a valid JSON object in this exact format:\n"
            "{\n"
            '  "insights": ["insight 1", "insight 2", ...],\n'
            '  "patterns": ["pattern 1", "pattern 2", ...],\n'
            '  "credibility": 8,\n'
            '  "gaps": ["gap 1", "gap 2", ...]\n'
            "}"
        )

        user_prompt = f"Research Data to Analyze:\n{json.dumps(research_data, indent=2)}"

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
                    "insights": data.get("insights", fallback_output["insights"]),
                    "patterns": data.get("patterns", fallback_output["patterns"]),
                    "credibility": int(data.get("credibility", fallback_output["credibility"])),
                    "gaps": data.get("gaps", fallback_output["gaps"])
                }
        except Exception as e:
            fallback_output["insights"] = [f"Error during analysis: {str(e)}"]

        return fallback_output

def analyze(research_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to analyze research data using AnalystAgent.

    Args:
        research_data (Dict[str, Any]): The research data.

    Returns:
        Dict[str, Any]: The structured analysis results.
    """
    return AnalystAgent().analyze(research_data)
