from litellm import completion, embedding
from core.config import settings
from typing import List
import logging

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.default_model = settings.DEFAULT_MODEL

    async def generate_response(
        self, 
        messages: list, 
        model: str = None,
        temperature: float = 0.0,
        max_tokens: int = 1000
    ) -> str:
        """
        Generates a response using the configured LLM provider.
        """
        target_model = model or self.default_model
        
        try:
            # litellm handles the provider logic based on the model name prefix or environment vars
            # We explicitly pass the key from settings if available to ensure it works even if os.environ isn't set
            api_key = settings.OPENAI_API_KEY
            if "openrouter" in target_model:
                api_key = settings.OPENROUTER_API_KEY
                
            response = completion(
                model=target_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=api_key
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM Generation failed: {str(e)}")
            raise e

    async def get_embedding(self, text: str, model: str = None) -> List[float]:
        """
        Generates embeddings for the given text.
        """
        target_model = model or settings.EMBEDDING_MODEL
        try:
            response = embedding(
                model=target_model,
                input=[text],
                api_key=settings.OPENAI_API_KEY # Assuming we use OpenAI for embeddings for now
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Embedding generation failed: {str(e)}")
            raise e

llm_service = LLMService()
