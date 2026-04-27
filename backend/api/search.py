from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from services.llm import llm_service
from services.vector_db import vector_db
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class SearchRequest(BaseModel):
    query: str
    limit: int = 5
    # session_id: Optional[str] = None # For analytics logging later

class Source(BaseModel):
    title: str
    url: str
    text: str

class SearchResponse(BaseModel):
    answer: str
    sources: List[Source]

@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    try:
        # 1. Embed Query
        query_embedding = await llm_service.get_embedding(request.query)

        # 2. Retrieve
        results = await vector_db.query_vectors(
            vector=query_embedding,
            top_k=request.limit
        )
        
        if not results or not results.matches:
            # Fallback if no index or empty
            return SearchResponse(answer="I couldn't find any documents to answer your question.", sources=[])

        # 3. Construct Context
        context_text = ""
        sources = []
        seen_urls = set()

        for match in results.matches:
            meta = match.metadata
            if not meta: 
                continue
                
            source_url = meta.get('source', 'Unknown')
            # Deduplicate sources for the UI list, but keep text for context
            if source_url not in seen_urls:
                sources.append(Source(
                    title=meta.get('title', 'Untitled'),
                    url=source_url,
                    text=meta.get('text', '')[:200] + "..." # Snippet
                ))
                seen_urls.add(source_url)
            
            context_text += f"\n---\nSource: {source_url}\nContent: {meta.get('text', '')}\n"

        # 4. Generate Answer
        system_prompt = """You are a helpful AI assistant for a B2B website. 
Answer the user's question ONLY using the provided context. 
If the answer is not in the context, strictly state "I don't have enough information to answer that."
Cite your sources by referring to the URL provided in the context blocks.
Format your answer in Markdown."""
        
        user_prompt = f"Context:\n{context_text}\n\nQuestion: {request.query}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        answer = await llm_service.generate_response(messages)

        return SearchResponse(
            answer=answer,
            sources=sources
        )

    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
