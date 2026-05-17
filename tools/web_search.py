"""
Web Search tool.
Provides utilities to search the web using DuckDuckGo Search.
"""

from duckduckgo_search import DDGS

def search_ddg(query: str, max_results: int = 5) -> list:
    """
    Searches DuckDuckGo for the given query and returns a list of results.
    
    Args:
        query (str): The search query.
        max_results (int): Maximum number of search results to return.
        
    Returns:
        list: Search result items containing title, href, and body.
    """
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=max_results)]
            return results
    except Exception as e:
        print(f"Error searching DuckDuckGo: {e}")
        return []
