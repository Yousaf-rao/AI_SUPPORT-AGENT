# backend/app/main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from .services.rag_service import RAGService
from .services.llm_service import LLMService
from .services.memory_service import MemoryService

# Global services
rag_service = RAGService()
llm_service = LLMService()
memory_service = MemoryService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load FAQ into vector store
    faq_path = os.path.join(os.path.dirname(__file__), "data", "faq.txt")
    if os.path.exists(faq_path):
        rag_service.load_and_process_faq(faq_path)
        print(f"✅ Loaded FAQ from {faq_path}")
    else:
        print(f"⚠️ FAQ file not found at {faq_path}")
    yield
    # Shutdown cleanup if needed

app = FastAPI(title="AI Support Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "AI Support Agent API is running!",
        "endpoints": {
            "health": "/health",
            "chat": "/chat (POST)",
            "chat_stream": "/chat/stream (POST)",
            "docs": "/docs"
        }
    }

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

@app.post("/chat")
async def chat(request: ChatRequest):
    """Non-streaming endpoint for simple testing"""
    session_id = request.session_id or str(uuid.uuid4())
    
    # Get RAG context
    context = rag_service.get_context_string(request.message)
    
    # Get conversation history
    history = memory_service.get_history(session_id)
    
    # Store user message
    memory_service.add_message(session_id, "user", request.message)
    
    # Generate response
    full_response = ""
    async for chunk in llm_service.stream_chat(
        messages=[{"role": "user", "content": request.message}],
        context=context,
        conversation_history=history
    ):
        full_response += chunk
    
    # Store assistant response
    memory_service.add_message(session_id, "assistant", full_response)
    
    return ChatResponse(response=full_response, session_id=session_id)

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """SSE streaming endpoint"""
    session_id = request.session_id or str(uuid.uuid4())
    
    # Get RAG context
    context = rag_service.get_context_string(request.message)
    
    # Get conversation history
    history = memory_service.get_history(session_id)
    
    # Store user message
    memory_service.add_message(session_id, "user", request.message)
    
    async def event_generator():
        full_response = ""
        
        async for chunk in llm_service.stream_chat(
            messages=[{"role": "user", "content": request.message}],
            context=context,
            conversation_history=history
        ):
            full_response += chunk
            # SSE format
            yield f"data: {chunk}\n\n"
        
        # Store complete response
        memory_service.add_message(session_id, "assistant", full_response)
        yield f"data: [DONE]\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Session-ID": session_id,
        }
    )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "vector_store": "loaded" if rag_service.index is not None else "not_loaded",
        "sessions_active": "unknown"  # Could add counter
    }

@app.get("/session/{session_id}/history")
async def get_history(session_id: str):
    """Get conversation history for a session"""
    history = memory_service.get_history(session_id)
    return {"session_id": session_id, "history": history}
