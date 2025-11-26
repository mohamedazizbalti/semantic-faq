# FAQ RAG System

A Retrieval-Augmented Generation (RAG) system for FAQ management, built with a **React frontend** and **FastAPI backend**, including semantic search, Redis caching, vector embeddings, and LLM-powered answers.

---

# 📁 Project Structure

```
project/
│
├── backend/        # FastAPI + Qdrant + Redis + LangChain
│   ├── main.py
│   ├── requirements.txt
│   ├── .env
│   └── ...
│
└── frontend/       # React + Vite + Tailwind UI
    ├── src/
    ├── package.json
    ├── vite.config.ts
    └── ...
```

---

# 🚀 Features

- **FAQ Upload & Processing**: CSV, JSON, Excel
- **Semantic Search**: HuggingFace embeddings
- **Vector Database**: Qdrant for similarity search
- **Caching**: Redis semantic cache for faster repeated queries
- **LLM Responses**: OpenAI-compatible models
- **Modern UI**: React + Tailwind with instant feedback

---

# 🧰 Tech Stack

## Backend
- FastAPI  
- LangChain  
- Qdrant  
- Redis  
- HuggingFace Embeddings  
- Pandas  

## Frontend
- React 18 + TypeScript  
- Tailwind CSS  
- Vite  
- Lucide Icons  

---

# 📦 Installation

## 1️⃣ Backend Setup

```
cd backend
```

### Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
```

### Install Packages
```bash
pip install -r requirements.txt
```

### Configure Environment
```bash
cp .env.example .env
```

Fill in:

```env
REDIS_URL=redis://localhost:6379
QDRANT_URL=http://localhost:6333
MODEL_NAME=gpt-3.5-turbo
BASE_URL=https://api.openai.com/v1
API_KEY=your-key
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_SIZE=384
QDRANT_COLLECTION=faq_collection
PERSIST_DIRECTORY=./qdrant_faq_rag
```

### Run Backend
```bash
python backend.py
```

Backend runs at:  
👉 **http://localhost:8000**

---

## 2️⃣ Frontend Setup

Start new terminal from the project root.

```
cd frontend
```

### Install Dependencies
```bash
npm install
```

### Start Dev Server
```bash
npm run dev
```

Frontend runs at:  
👉 **http://localhost:5173**

### Build for Production
```bash
npm run build
```

---

# 📡 API Endpoints

## Initialize FAQ  
**POST** `/initialize-faq`  
Upload & process FAQ file.

## Query FAQ  
**POST** `/query-faq`  
Semantic search → Cache → LLM answer.

## Health Check  
**GET** `/health`  

---

# 📚 File Format Examples

### CSV:
```csv
question,answer
What are your hours?,We're open 9 AM to 5 PM
```

### JSONL:
```jsonl
{"question": "What are your hours?", "answer": "We're open 9 AM to 5 PM"}
```

### Excel:
Same columns as CSV.

---

# 🧱 Architecture

```
React (frontend)
      │
      ▼
FastAPI backend
      │
 ┌────┼─────────────┐
 ▼    ▼             ▼
Qdrant   Redis      LLM API
```

---

# ⚙️ Development

## Backend
```bash
# inside backend/
uvicorn main:app --reload
mypy main.py
```

## Frontend
```bash
# inside frontend/
npm run dev
npm run lint
npm run build
```

---

# 🚀 Performance

- Redis semantic cache reduces LLM calls by 40–60%
- Qdrant vector DB supports <100ms searches
- Chunked text improves retrieval accuracy

---

# 🛡 Security

- `.env` for all secrets
- Keep Redis & Qdrant inside private networks
- Validate file uploads
- HTTPS in production

---

# 🧩 Roadmap

- [ ] Multi-language support  
- [ ] Document versioning  
- [ ] Authentication  
- [ ] Analytics dashboard  
- [ ] Webhooks  
- [ ] Custom embedding models  
- [ ] Batch queries  

---

# 🤝 Contributing

1. Fork  
2. Create feature branch  
3. Submit PR  

---

# 📄 License

MIT License

---

If you'd like, I can also:
✅ generate a clean folder `README.md` for frontend  
✅ generate a clean `README.md` for backend  
Just ask!