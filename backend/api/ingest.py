from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import List
from services.crawler import crawler_service
from services.llm import llm_service
from services.vector_db import vector_db
import logging
import uuid

router = APIRouter()
logger = logging.getLogger(__name__)

class IngestRequest(BaseModel):
    url: HttpUrl
    type: str = "url" # 'url' or 'sitemap'

async def process_ingestion(request: IngestRequest):
    """
    Background task to process ingestion.
    """
    try:
        # 1. Fetch
        # TODO: Handle Sitemap iteration. For MVP assuming single URL or manually passed list later.
        if request.type == 'sitemap':
             # Placeholder for sitemap logic
             logger.info("Sitemap parsing not yet fully implemented for MVP demo, processing root.")
        
        url_str = str(request.url)
        html = await crawler_service.fetch_page(url_str)
        
        if not html:
            logger.error(f"No content found for {url_str}")
            return

        # 2. Chunk
        chunks = crawler_service.parse_and_chunk(html, url_str)
        logger.info(f"Generated {len(chunks)} chunks for {url_str}")

        # 3. Embed & Upsert
        vectors = []
        for chunk in chunks:
            try:
                embedding = await llm_service.get_embedding(chunk['text'])
                
                # Create ID
                chunk_id = f"{url_str}-{chunk['metadata']['chunk_index']}"
                
                vectors.append({
                    "id": chunk_id,
                    "values": embedding,
                    "metadata": {
                        "text": chunk['text'], # Storing text in metadata for retrieval
                        **chunk['metadata']
                    }
                })
            except Exception as e:
                logger.error(f"Error embedding chunk: {str(e)}")
                continue
        
        if vectors:
            await vector_db.upsert_vectors(vectors)
            logger.info(f"Successfully ingested {len(vectors)} vectors for {url_str}")

    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)}")

@router.post("/ingest")
async def ingest_content(request: IngestRequest, background_tasks: BackgroundTasks):
    """
    Triggers content ingestion for a URL or Sitemap. Runs in background.
    """
    background_tasks.add_task(process_ingestion, request)
    return {"status": "processing", "message": f"Ingestion started for {request.url}"}
