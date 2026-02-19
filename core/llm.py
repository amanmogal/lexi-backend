import json
import time
import hashlib
from typing import Optional, Any, Dict, List
from abc import ABC, abstractmethod
import logging

from config import settings

logger = logging.getLogger("lexi-llm")


class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        pass
    
    @abstractmethod
    async def embed(self, text: str) -> List[float]:
        pass
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        pass


class MockLLMProvider(BaseLLMProvider):
    def __init__(self):
        self._model = "mock-llm"
        logger.info("MockLLMProvider initialized (returns template responses)")
    
    async def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        logger.debug(f"Mock generate called with prompt length: {len(prompt)}")
        
        if "summarize" in prompt.lower():
            return "This legal document has been analyzed and contains key provisions that require attention. Please review the highlighted sections for important details."
        elif "contract" in prompt.lower():
            return "CONTRACT ANALYSIS SUMMARY:\n\n1. Parties identified and verified\n2. Terms and conditions reviewed\n3. Key clauses extracted\n4. Recommendations provided\n\nThis document appears to be legally sound with standard provisions."
        elif "extract" in prompt.lower() or "ner" in prompt.lower():
            return "Entities identified: Multiple parties, dates, monetary amounts, and legal references found in the document."
        else:
            return f"LLM Response (Mock): Processed {len(prompt)} characters of input. This is a placeholder response - connect a real LLM provider for production use."
    
    async def embed(self, text: str) -> List[float]:
        hash_val = hashlib.md5(text.encode()).hexdigest()
        embedding = [float(int(hash_val[i:i+2], 16)) / 255.0 for i in range(0, 32, 2)]
        embedding.extend([0.0] * (1536 - 16))
        return embedding
    
    async def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        last_message = messages[-1]["content"] if messages else ""
        return await self.generate(last_message, max_tokens)
    
    def get_model_name(self) -> str:
        return self._model


class OpenAILLMProvider(BaseLLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4", embedding_model: str = "text-embedding-3-small"):
        self._api_key = api_key
        self._model = model
        self._embedding_model = embedding_model
        self._client = None
        logger.info(f"OpenAILLMProvider initialized with model: {model}")
    
    def _get_client(self):
        if self._client is None:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=self._api_key)
        return self._client
    
    async def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        try:
            client = self._get_client()
            response = await client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI generate error: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        try:
            client = self._get_client()
            response = await client.embeddings.create(
                model=self._embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI embed error: {e}")
            raise
    
    async def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        try:
            client = self._get_client()
            response = await client.chat.completions.create(
                model=self._model,
                messages=messages,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI chat error: {e}")
            raise
    
    def get_model_name(self) -> str:
        return self._model


class LangChainLLMProvider(BaseLLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self._api_key = api_key
        self._model = model
        self._llm = None
        self._embeddings = None
        logger.info(f"LangChainLLMProvider initialized with model: {model}")
    
    def _get_llm(self):
        if self._llm is None:
            from langchain_openai import ChatOpenAI, OpenAIEmbeddings
            self._llm = ChatOpenAI(api_key=self._api_key, model=self._model)
            self._embeddings = OpenAIEmbeddings(api_key=self._api_key)
        return self._llm
    
    async def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        try:
            llm = self._get_llm()
            response = await llm.ainvoke(prompt)
            return response.content
        except Exception as e:
            logger.error(f"LangChain generate error: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        try:
            self._get_llm()
            embedding = await self._embeddings.aembed_query(text)
            return embedding
        except Exception as e:
            logger.error(f"LangChain embed error: {e}")
            raise
    
    async def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        try:
            from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
            
            llm = self._get_llm()
            lc_messages = []
            
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "system":
                    lc_messages.append(SystemMessage(content=content))
                elif role == "assistant":
                    lc_messages.append(AIMessage(content=content))
                else:
                    lc_messages.append(HumanMessage(content=content))
            
            response = await llm.ainvoke(lc_messages)
            return response.content
        except Exception as e:
            logger.error(f"LangChain chat error: {e}")
            raise
    
    def get_model_name(self) -> str:
        return f"langchain-{self._model}"


class LLMService:
    _instance: Optional['LLMService'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        provider = settings.LLM_PROVIDER.lower()
        
        if provider == "mock" or not settings.LLM_API_KEY:
            self._provider = MockLLMProvider()
        elif provider == "openai":
            self._provider = OpenAILLMProvider(
                api_key=settings.LLM_API_KEY,
                model=settings.LLM_MODEL,
                embedding_model=settings.LLM_EMBEDDING_MODEL
            )
        elif provider == "langchain":
            self._provider = LangChainLLMProvider(
                api_key=settings.LLM_API_KEY,
                model=settings.LLM_MODEL
            )
        else:
            self._provider = MockLLMProvider()
        
        logger.info(f"LLM Service initialized with provider: {provider}")
    
    async def generate(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        return await self._provider.generate(prompt, max_tokens, temperature)
    
    async def embed(self, text: str) -> List[float]:
        return await self._provider.embed(text)
    
    async def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        return await self._provider.chat(messages, max_tokens)
    
    async def generate_legal_summary(self, document_text: str, doc_type: str) -> str:
        prompt = f"""Analyze the following {doc_type} document and provide a concise legal summary:

Document:
{document_text[:3000]}

Provide:
1. Key parties and their roles
2. Main obligations and rights
3. Critical dates and deadlines
4. Risk assessment
5. Recommendations"""
        
        return await self.generate(prompt, max_tokens=1000, temperature=0.5)
    
    async def answer_legal_question(self, question: str, context: str) -> str:
        prompt = f"""Based on the following legal document context, answer the question:

Context:
{context[:2000]}

Question: {question}

Answer:"""
        
        return await self.generate(prompt, max_tokens=500, temperature=0.3)
    
    def get_model_name(self) -> str:
        return self._provider.get_model_name()


llm_service = LLMService()
