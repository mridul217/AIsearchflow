import httpx
from bs4 import BeautifulSoup
import logging
from typing import List
import asyncio

logger = logging.getLogger(__name__)

class CrawlerService:
    async def fetch_page(self, url: str) -> str:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=10.0, follow_redirects=True)
                response.raise_for_status()
                return response.text
            except Exception as e:
                logger.error(f"Failed to fetch {url}: {str(e)}")
                return None

    def parse_and_chunk(self, html: str, url: str) -> List[dict]:
        """
        Parses HTML and returns a list of chunks with metadata.
        """
        if not html:
            return []
            
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer"]):
            script.decompose()

        # Get text
        text = soup.get_text()
        
        # Simple chunking (character based for MVP, can improve to token based)
        # 500 tokens ~ 2000 chars. Overlap ~ 200 chars.
        chunk_size = 2000
        overlap = 200
        
        lines = (line.strip() for line in text.splitlines())
        chunks = []
        clean_text = ' '.join(chunk for chunk in lines if chunk)
        
        if not clean_text:
            return []

        for i in range(0, len(clean_text), chunk_size - overlap):
            chunk_text = clean_text[i:i + chunk_size]
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": url,
                    "title": soup.title.string if soup.title else url,
                    "chunk_index": i // (chunk_size - overlap)
                }
            })
            
        return chunks

crawler_service = CrawlerService()
