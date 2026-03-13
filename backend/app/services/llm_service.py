# backend/app/services/llm_service.py

import json
import os
from typing import List, Dict, Any, AsyncGenerator
from openai import AsyncOpenAI
from .tools import get_order_status_tool, execute_tool

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        
        # Tool definitions for OpenAI function calling
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_order_status",
                    "description": "Get the current status of a customer order",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_number": {
                                "type": "string",
                                "description": "The order number (e.g., '123', '456')"
                            }
                        },
                        "required": ["order_number"]
                    }
                }
            }
        ]
        
    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        context: str = "",
        conversation_history: List[Dict] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat responses with RAG context and tool calling
        """
        # Build system prompt with RAG context
        system_prompt = self._build_system_prompt(context)
        
        # Prepare message history
        chat_messages = [{"role": "system", "content": system_prompt}]
        
        if conversation_history:
            chat_messages.extend(conversation_history)
        
        chat_messages.extend(messages)
        
        # First call - check if tool is needed
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=chat_messages,
            tools=self.tools,
            tool_choice="auto",
            stream=False
        )
        
        message = response.choices[0].message
        
        # Handle tool calls
        if message.tool_calls:
            # Add assistant message with tool call
            chat_messages.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [tc.model_dump() for tc in message.tool_calls]
            })
            
            # Execute tools
            for tool_call in message.tool_calls:
                if tool_call.function.name == "get_order_status":
                    args = json.loads(tool_call.function.arguments)
                    result = await execute_tool("get_order_status", args)
                    
                    chat_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })
            
            # Stream final response after tool execution
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=chat_messages,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            # No tool needed, stream directly
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=chat_messages,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
    
    def _build_system_prompt(self, context: str) -> str:
        return f"""You are a helpful AI customer support agent for an e-commerce company. 
Your goal is to assist customers with their questions about orders, policies, and general inquiries.

GUIDELINES:
- Answer questions based on the provided context from our knowledge base
- If you need order information, use the get_order_status tool
- Maintain a friendly, professional tone
- If you don't know something, say so honestly
- Keep responses concise but helpful

RELEVANT KNOWLEDGE BASE INFORMATION:
{context}

CONVERSATION MEMORY:
You have access to previous messages in this conversation. Use them to understand context and references like "it", "that order", "my previous question", etc."""
