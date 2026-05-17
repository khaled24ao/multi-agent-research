"""
Researcher Agent module.
Uses DuckDuckGo Search to find web sources and Groq LLM to extract key facts.
"""

import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv
from groq import Groq
from tools.web_search import search_ddg

load_dotenv()

class ResearcherAgent:
    """
    Agent responsible for conducting web research and extracting key facts using Groq LLM.
    """
    def __init__(self) -> None:
        """
        Initializes the ResearcherAgent with a Groq client.
        """
        api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    def research(self, topic: str) -> Dict[str, Any]:
        """
        Searches the web for a topic, extracts key facts using Groq LLM,
        and returns structured research results.

        Args:
            topic (str): The search query or topic to research.

        Returns:
            Dict[str, Any]: Dictionary containing:
                - "topic": The input topic.
                - "sources": List of source URLs.
                - "facts": List of key facts extracted.
                - "raw_data": String representation of the raw search results.
        """
        # Step 1: Search the web for the topic (5 sources)
        search_results = search_ddg(topic, max_results=5)
        
        sources: List[str] = []
        raw_data_parts: List[str] = []
        
        for result in search_results:
            url = result.get("href", "")
            title = result.get("title", "")
            body = result.get("body", "")
            if url:
                sources.append(url)
            raw_data_parts.append(f"Title: {title}\nURL: {url}\nContent: {body}\n---")
            
        raw_data = "\n".join(raw_data_parts)
        
        # Default fallback structure
        output: Dict[str, Any] = {
            "topic": topic,
            "sources": sources,
            "facts": ["Fallback: No search results or LLM API error occurred."],
            "raw_data": raw_data
        }
        
        if not search_results:
            return output
            
        if not self.client:
            output["facts"] = ["Error: GROQ_API_KEY not set. Unable to extract facts."]
            return output

        # Step 2: Use Groq LLM to extract key facts
        system_prompt = (
            "You are a meticulous Researcher Agent. Your goal is to extract key facts from raw search results.\n"
            "Analyze the provided search results and extract a list of 5-10 distinct, verified key facts relevant to the topic.\n"
            "You must return your response as a valid JSON object in this exact format:\n"
            "{\n"
            '  "facts": ["fact 1", "fact 2", ...]\n'
            "}"
        )
        
        user_prompt = f"Topic: {topic}\n\nSearch Results:\n{raw_data}"
        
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
                if "facts" in data and isinstance(data["facts"], list):
                    output["facts"] = data["facts"]
        except Exception as e:
            output["facts"] = [f"Error extracting facts: {str(e)}"]
            
        return output

def research(topic: str) -> Dict[str, Any]:
    """
    Convenience function to perform research on a topic using ResearcherAgent.

    Args:
        topic (str): The search query or topic to research.

    Returns:
        Dict[str, Any]: Structured research results.
    """
    return ResearcherAgent().research(topic)
