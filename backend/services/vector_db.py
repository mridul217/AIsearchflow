from pinecone import Pinecone, ServerlessSpec
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class VectorDBService:
    def __init__(self):
        self.api_key = settings.PINECONE_API_KEY
        self.index_name = settings.PINECONE_INDEX_NAME
        self.pc = None
        self.index = None
        
        if self.api_key:
            self._init_pinecone()
        else:
            logger.warning("Pinecone API Key not found. Vector DB service disabled.")

    def _init_pinecone(self):
        try:
            self.pc = Pinecone(api_key=self.api_key)
            # Check if index exists, if not create (for simple setups)
            # In prod, we might separate index creation
            existing_indexes = [i.name for i in self.pc.list_indexes()]
            if self.index_name not in existing_indexes:
                 logger.info(f"Index {self.index_name} not found. Creating...")
                 # Example spec, might need adjustment based on user tier
                 self.pc.create_index(
                    name=self.index_name,
                    dimension=1536, # OpenAI small embedding dimension
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    ) 
                )
            
            self.index = self.pc.Index(self.index_name)
            logger.info("Pinecone initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {str(e)}")
            self.pc = None

    async def upsert_vectors(self, vectors: list):
        """
        vectors: list of dictionaries {'id': str, 'values': list, 'metadata': dict}
        """
        if not self.index:
            raise ValueError("Pinecone index not initialized.")
        
        # Batching logic could go here, for now direct upsert
        try:
            self.index.upsert(vectors=vectors)
        except Exception as e:
            logger.error(f"Upsert failed: {str(e)}")
            raise e

    async def query_vectors(self, vector: list, top_k: int = 5, filter_dict: dict = None):
        if not self.index:
             raise ValueError("Pinecone index not initialized.")
        
        try:
            result = self.index.query(
                vector=vector,
                top_k=top_k,
                include_metadata=True,
                filter=filter_dict
            )
            return result
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            raise e

vector_db = VectorDBService()
