import json
import time
import hashlib
from typing import Optional, Any, Dict, List
from abc import ABC, abstractmethod
import logging
import numpy as np

from config import settings

logger = logging.getLogger("lexi-vectordb")


class BaseVectorDB(ABC):
    @abstractmethod
    async def initialize(self) -> bool:
        pass
    
    @abstractmethod
    async def create_collection(self, name: str, dimension: int) -> bool:
        pass
    
    @abstractmethod
    async def insert(self, collection: str, id: str, embedding: List[float], metadata: Dict = None) -> bool:
        pass
    
    @abstractmethod
    async def search(self, collection: str, embedding: List[float], top_k: int = 10) -> List[Dict]:
        pass
    
    @abstractmethod
    async def delete(self, collection: str, id: str) -> bool:
        pass
    
    @abstractmethod
    async def get_status(self) -> Dict[str, Any]:
        pass


class MockVectorDB(BaseVectorDB):
    def __init__(self):
        self._collections: Dict[str, Dict[str, Dict]] = {}
        self._dimension: int = 1536
        logger.info("MockVectorDB initialized (in-memory vector store)")
    
    async def initialize(self) -> bool:
        return True
    
    async def create_collection(self, name: str, dimension: int = 1536) -> bool:
        if name not in self._collections:
            self._collections[name] = {}
            self._dimension = dimension
            logger.info(f"Created collection: {name}")
        return True
    
    async def insert(self, collection: str, id: str, embedding: List[float], metadata: Dict = None) -> bool:
        if collection not in self._collections:
            await self.create_collection(collection)
        
        self._collections[collection][id] = {
            "id": id,
            "embedding": embedding,
            "metadata": metadata or {},
            "created_at": time.time()
        }
        logger.debug(f"Inserted vector: {id} into {collection}")
        return True
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        a_np = np.array(a)
        b_np = np.array(b)
        return float(np.dot(a_np, b_np) / (np.linalg.norm(a_np) * np.linalg.norm(b_np)))
    
    async def search(self, collection: str, embedding: List[float], top_k: int = 10) -> List[Dict]:
        if collection not in self._collections:
            return []
        
        results = []
        for id, doc in self._collections[collection].items():
            similarity = self._cosine_similarity(embedding, doc["embedding"])
            results.append({
                "id": id,
                "score": similarity,
                "metadata": doc["metadata"]
            })
        
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    async def delete(self, collection: str, id: str) -> bool:
        if collection in self._collections and id in self._collections[collection]:
            del self._collections[collection][id]
            return True
        return False
    
    async def get_status(self) -> Dict[str, Any]:
        return {
            "type": "mock",
            "status": "connected",
            "collections": list(self._collections.keys()),
            "total_vectors": sum(len(c) for c in self._collections.values())
        }


class PineconeVectorDB(BaseVectorDB):
    def __init__(self, api_key: str, environment: str):
        self._api_key = api_key
        self._environment = environment
        self._index = None
        logger.info("PineconeVectorDB initialized")
    
    async def initialize(self) -> bool:
        try:
            import pinecone
            pinecone.init(api_key=self._api_key, environment=self._environment)
            logger.info("Pinecone connected")
            return True
        except Exception as e:
            logger.error(f"Pinecone init error: {e}")
            return False
    
    async def create_collection(self, name: str, dimension: int) -> bool:
        try:
            import pinecone
            if name not in pinecone.list_indexes():
                pinecone.create_index(name, dimension=dimension, metric="cosine")
            self._index = pinecone.Index(name)
            return True
        except Exception as e:
            logger.error(f"Pinecone create collection error: {e}")
            return False
    
    async def insert(self, collection: str, id: str, embedding: List[float], metadata: Dict = None) -> bool:
        try:
            self._index.upsert([(id, embedding, metadata or {})])
            return True
        except Exception as e:
            logger.error(f"Pinecone insert error: {e}")
            return False
    
    async def search(self, collection: str, embedding: List[float], top_k: int = 10) -> List[Dict]:
        try:
            results = self._index.query(embedding, top_k=top_k, include_metadata=True)
            return [{"id": m.id, "score": m.score, "metadata": m.metadata} for m in results.matches]
        except Exception as e:
            logger.error(f"Pinecone search error: {e}")
            return []
    
    async def delete(self, collection: str, id: str) -> bool:
        try:
            self._index.delete([id])
            return True
        except Exception as e:
            logger.error(f"Pinecone delete error: {e}")
            return False
    
    async def get_status(self) -> Dict[str, Any]:
        return {
            "type": "pinecone",
            "status": "connected" if self._index else "disconnected",
            "environment": self._environment
        }


class ChromaVectorDB(BaseVectorDB):
    def __init__(self, persist_directory: str = "./chroma_db"):
        self._persist_directory = persist_directory
        self._client = None
        self._collections: Dict[str, Any] = {}
        logger.info("ChromaVectorDB initialized")
    
    async def initialize(self) -> bool:
        try:
            import chromadb
            self._client = chromadb.PersistentClient(path=self._persist_directory)
            logger.info("ChromaDB connected")
            return True
        except Exception as e:
            logger.error(f"ChromaDB init error: {e}")
            return False
    
    async def create_collection(self, name: str, dimension: int = None) -> bool:
        try:
            self._collections[name] = self._client.get_or_create_collection(name=name)
            logger.info(f"ChromaDB collection created: {name}")
            return True
        except Exception as e:
            logger.error(f"ChromaDB create collection error: {e}")
            return False
    
    async def insert(self, collection: str, id: str, embedding: List[float], metadata: Dict = None) -> bool:
        try:
            if collection not in self._collections:
                await self.create_collection(collection)
            
            self._collections[collection].add(
                ids=[id],
                embeddings=[embedding],
                metadatas=[metadata or {}]
            )
            return True
        except Exception as e:
            logger.error(f"ChromaDB insert error: {e}")
            return False
    
    async def search(self, collection: str, embedding: List[float], top_k: int = 10) -> List[Dict]:
        try:
            if collection not in self._collections:
                return []
            
            results = self._collections[collection].query(
                query_embeddings=[embedding],
                n_results=top_k
            )
            
            return [
                {"id": id, "score": 1 - dist, "metadata": meta}
                for id, dist, meta in zip(
                    results["ids"][0],
                    results["distances"][0],
                    results["metadatas"][0]
                )
            ]
        except Exception as e:
            logger.error(f"ChromaDB search error: {e}")
            return []
    
    async def delete(self, collection: str, id: str) -> bool:
        try:
            if collection in self._collections:
                self._collections[collection].delete(ids=[id])
            return True
        except Exception as e:
            logger.error(f"ChromaDB delete error: {e}")
            return False
    
    async def get_status(self) -> Dict[str, Any]:
        return {
            "type": "chroma",
            "status": "connected" if self._client else "disconnected",
            "persist_directory": self._persist_directory
        }


class VectorDBService:
    _instance: Optional['VectorDBService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        db_type = settings.VECTOR_DB_TYPE.lower()
        
        if db_type == "mock" or not settings.VECTOR_DB_URL:
            self._db = MockVectorDB()
        elif db_type == "pinecone":
            parts = settings.VECTOR_DB_URL.split(":")
            api_key = parts[0] if len(parts) > 0 else ""
            environment = parts[1] if len(parts) > 1 else "us-east-1"
            self._db = PineconeVectorDB(api_key, environment)
        elif db_type == "chroma":
            self._db = ChromaVectorDB(settings.VECTOR_DB_URL or "./chroma_db")
        else:
            self._db = MockVectorDB()
        
        self._initialized = False
    
    async def initialize(self) -> bool:
        if self._initialized:
            return True
        
        self._initialized = await self._db.initialize()
        return self._initialized
    
    async def create_collection(self, name: str = None, dimension: int = 1536) -> bool:
        name = name or settings.VECTOR_DB_COLLECTION
        return await self._db.create_collection(name, dimension)
    
    async def insert(self, id: str, embedding: List[float], metadata: Dict = None, collection: str = None) -> bool:
        collection = collection or settings.VECTOR_DB_COLLECTION
        return await self._db.insert(collection, id, embedding, metadata)
    
    async def search(self, embedding: List[float], top_k: int = 10, collection: str = None) -> List[Dict]:
        collection = collection or settings.VECTOR_DB_COLLECTION
        return await self._db.search(collection, embedding, top_k)
    
    async def delete(self, id: str, collection: str = None) -> bool:
        collection = collection or settings.VECTOR_DB_COLLECTION
        return await self._db.delete(collection, id)
    
    async def get_status(self) -> Dict[str, Any]:
        return await self._db.get_status()


vector_db_service = VectorDBService()
