# backend/app/services/memory_service.py

import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime
import os

class MemoryService:
    def __init__(self, db_path: str = "chat_memory.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database with conversations table"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                session_id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                content TEXT,
                tool_calls TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES conversations(session_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_or_create_session(self, session_id: str) -> str:
        """Ensure session exists"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT OR IGNORE INTO conversations (session_id) VALUES (?)",
            (session_id,)
        )
        conn.commit()
        conn.close()
        return session_id
    
    def add_message(
        self, 
        session_id: str, 
        role: str, 
        content: str,
        tool_calls: Optional[List] = None
    ):
        """Add a message to conversation history"""
        self.get_or_create_session(session_id)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        tool_calls_json = json.dumps(tool_calls) if tool_calls else None
        
        cursor.execute("""
            INSERT INTO messages (session_id, role, content, tool_calls)
            VALUES (?, ?, ?, ?)
        """, (session_id, role, content, tool_calls_json))
        
        # Update conversation timestamp
        cursor.execute("""
            UPDATE conversations SET updated_at = CURRENT_TIMESTAMP
            WHERE session_id = ?
        """, (session_id,))
        
        conn.commit()
        conn.close()
    
    def get_history(self, session_id: str, limit: int = 10) -> List[Dict]:
        """Retrieve conversation history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT role, content, tool_calls FROM messages
            WHERE session_id = ?
            ORDER BY timestamp ASC
            LIMIT ?
        """, (session_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for role, content, tool_calls in rows:
            msg = {"role": role, "content": content}
            if tool_calls:
                msg["tool_calls"] = json.loads(tool_calls)
            history.append(msg)
        
        return history
    
    def extract_order_context(self, session_id: str) -> Optional[str]:
        """Extract mentioned order numbers from history for context"""
        history = self.get_history(session_id, limit=20)
        
        # Look for order numbers in user messages
        import re
        order_pattern = r'(?:order|#)\s*#?\s*(\d{3,})'
        
        for msg in reversed(history):
            if msg["role"] == "user":
                matches = re.findall(order_pattern, msg["content"], re.IGNORECASE)
                if matches:
                    return matches[-1]  # Return most recent order mention
        
        return None
