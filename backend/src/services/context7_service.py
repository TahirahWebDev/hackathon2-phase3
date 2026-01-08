import os
import json
import logging
import httpx
from typing import Optional, Dict, Any
from sqlmodel import Session

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Context7Service:
    """
    Service to connect with Context7 API for enhanced context management
    and documentation lookup.
    """
    
    def __init__(self):
        self.api_key = os.getenv("CONTEXT7_API_KEY")
        self.base_url = os.getenv("CONTEXT7_BASE_URL", "https://api.context7.com")
        
        if not self.api_key:
            logger.warning("CONTEXT7_API_KEY not found in environment variables")
    
    async def search_documentation(self, query: str, max_results: int = 5) -> Optional[Dict[str, Any]]:
        """
        Search Context7 documentation based on the query
        
        Args:
            query: The search query
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with search results or None if error
        """
        if not self.api_key:
            logger.error("Context7 API key not configured")
            return None
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "query": query,
                "max_results": max_results
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/search",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Context7 search successful for query: {query}")
                    return result
                else:
                    logger.error(f"Context7 search failed with status {response.status_code}: {response.text}")
                    return None
        except Exception as e:
            logger.error(f"Error searching Context7 documentation: {str(e)}")
            return None
    
    async def get_library_docs(self, library_id: str, topic: str) -> Optional[Dict[str, Any]]:
        """
        Get documentation for a specific library and topic from Context7
        
        Args:
            library_id: The ID of the library (e.g., '/vercel/next.js/v15.0.0')
            topic: The topic to get documentation for (e.g., 'server-actions')
            
        Returns:
            Dictionary with documentation content or None if error
        """
        if not self.api_key:
            logger.error("Context7 API key not configured")
            return None
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "library_id": library_id,
                "topic": topic
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/libraries/get_docs",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Context7 get_docs successful for {library_id}/{topic}")
                    return result
                else:
                    logger.error(f"Context7 get_docs failed with status {response.status_code}: {response.text}")
                    return None
        except Exception as e:
            logger.error(f"Error getting Context7 documentation: {str(e)}")
            return None
    
    async def resolve_library_id(self, library_name: str) -> Optional[Dict[str, Any]]:
        """
        Resolve a library name to its ID using Context7
        
        Args:
            library_name: The name of the library (e.g., "Next.js", "FastAPI", "SQLModel")
            
        Returns:
            Dictionary with library ID information or None if error
        """
        if not self.api_key:
            logger.error("Context7 API key not configured")
            return None
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "library_name": library_name
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/libraries/resolve",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Context7 resolve_library_id successful for {library_name}")
                    return result
                else:
                    logger.error(f"Context7 resolve_library_id failed with status {response.status_code}: {response.text}")
                    return None
        except Exception as e:
            logger.error(f"Error resolving Context7 library ID: {str(e)}")
            return None


# Global instance of Context7Service
context7_service = Context7Service()