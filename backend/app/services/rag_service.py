# backend/app/services/rag_service.py

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
import os
import re

class RAGService:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.chunks = []
        self.dimension = 384  # all-MiniLM-L6-v2 output dimension
        
    def load_and_process_faq(self, file_path: str):
        """Load FAQ file, chunk it, and build FAISS index"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Chunk by paragraphs (simple but effective)
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        # Create overlapping chunks for better context
        self.chunks = []
        for i, para in enumerate(paragraphs):
            # Add metadata to chunks
            header = para.split('\n')[0] if '\n' in para else f"Section {i+1}"
            self.chunks.append({
                'id': i,
                'header': header,
                'content': para,
                'text': f"{header}: {para}"
            })
        
        # Generate embeddings
        texts = [chunk['text'] for chunk in self.chunks]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        
        # Normalize for cosine similarity
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        
        # Build FAISS index (Inner Product = Cosine Similarity for normalized vectors)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(embeddings.astype('float32'))
        
        print(f"Loaded {len(self.chunks)} chunks into vector store")
        
    def search(self, query: str, top_k: int = 3) -> List[dict]:
        """Retrieve relevant chunks for a query"""
        if self.index is None:
            raise ValueError("Index not initialized. Call load_and_process_faq first.")
        
        # Encode and normalize query
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx < len(self.chunks):
                results.append({
                    'chunk': self.chunks[idx],
                    'score': float(score),
                    'content': self.chunks[idx]['content']
                })
        
        return results
    
    def get_context_string(self, query: str, top_k: int = 3) -> str:
        """Get formatted context string for LLM"""
        results = self.search(query, top_k)
        context_parts = [f"[Document {i+1}]: {r['content']}" 
                        for i, r in enumerate(results)]
        return "\n\n".join(context_parts)
