# AI Support Agent with Context and Actions

A production-ready AI customer support widget featuring RAG-based knowledge retrieval, function calling for real-time data, and streaming responses.

## 🚀 Quick Start (Docker - Recommended)

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd ai-support-agent

# 2. Set up environment variables
cp .env.example .env
# Edit .env and add your OpenAI API key

# 3. Start with Docker Compose
docker-compose up --build

# 4. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## 📋 Prerequisites

- Docker & Docker Compose
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

## 🏗️ Architecture

### System Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | FastAPI (Python) | API server, LLM orchestration |
| **Vector Store** | FAISS + Sentence Transformers | Document retrieval |
| **LLM** | OpenAI GPT-3.5/4 | Natural language processing |
| **Memory** | SQLite | Conversation history |
| **Frontend** | React + Vite | User interface |
| **Streaming** | Server-Sent Events | Real-time responses |

### Data Flow

1. **User Query** → Frontend captures message
2. **Context Retrieval** → RAG service searches FAQ vector store
3. **Memory Loading** → SQLite retrieves conversation history
4. **LLM Processing** → OpenAI API with function calling
5. **Tool Execution** → Mock order database queried if needed
6. **Streaming Response** → SSE chunks sent to frontend
7. **Memory Storage** → Conversation saved to SQLite

## 💻 Local Development (Non-Docker)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

## 🧪 Testing the Application

### Test Scenarios

1. **Knowledge Base Query**
   - "What is your return policy?"
   - "How long does shipping take?"

2. **Order Status with Function Calling**
   - "Where is order #123?"
   - "My order number is 456. What's its status?"

3. **Context Memory**
   - "My order number is 123"
   - "What is its status?" (Should understand "its" refers to #123)

4. **Streaming Verification**
   - Responses should appear word-by-word, not all at once

### Available Mock Orders

| Order # | Status | Details |
|---------|--------|---------|
| 123 | Shipped | UPS, tracking: 1Z999AA10123456784 |
| 456 | Processing | Est. delivery: 2024-03-18 |
| 789 | Delivered | Delivered on 2024-03-10 |

## 📁 Project Structure

```
ai-support-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── services/
│   │   │   ├── rag_service.py   # FAISS vector store
│   │   │   ├── llm_service.py   # OpenAI integration
│   │   │   ├── memory_service.py # SQLite chat history
│   │   │   └── tools.py         # Function calling tools
│   │   └── data/
│   │       └── faq.txt          # Knowledge base
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWidget.jsx   # Main chat interface
│   │   │   └── MessageBubble.jsx # Message display
│   │   └── App.jsx
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── .env.example
```

## 🔧 Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | Required | Your OpenAI API key |
| `LLM_MODEL` | gpt-3.5-turbo | Model to use (gpt-4, gpt-3.5-turbo) |
| `PORT` | 8000 | Backend port |
| `VITE_API_URL` | http://localhost:8000 | Backend URL for frontend |

## 🎥 Loom Video Script (2-3 minutes)

**Introduction (0:00-0:30)**
- Introduce yourself and the project
- Overview: AI support agent with RAG, tools, and memory

**Demo (0:30-2:00)**
1. Start the application with `docker-compose up`
2. Show the chat interface
3. Ask a policy question: "What is your return policy?"
   - Explain RAG retrieval from faq.txt
4. Ask about an order: "Where is order #123?"
   - Highlight function calling to get_order_status
5. Test memory: "What is its status?"
   - Show context understanding across messages
6. Show streaming effect in real-time

**Architecture (2:00-2:30)**
- Briefly explain the tech stack
- Why FastAPI + FAISS + SQLite for zero-friction setup
- How function calling enables real-time data

**Conclusion (2:30-3:00)**
- Summarize key features
- Mention potential production enhancements (see below)

## 🚀 Production Enhancements

For a production deployment, consider:

- **Authentication**: Add user authentication and session management
- **Vector Database**: Migrate to Pinecone/Weaviate for scale
- **Database**: PostgreSQL for concurrent access
- **Caching**: Redis for frequent queries
- **Monitoring**: LangSmith or similar for LLM observability
- **Testing**: Add unit tests (pytest) and integration tests
- **CI/CD**: GitHub Actions for automated testing and deployment

## 📝 License

MIT License - See LICENSE file for details
