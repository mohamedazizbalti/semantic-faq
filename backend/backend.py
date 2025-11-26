from fastapi import FastAPI, UploadFile
from fastapi.params import File
import http
from fastapi.responses import JSONResponse
from langchain_community.document_loaders.csv_loader import CSVLoader
app = FastAPI()
# add cors middleware
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import http

@app.post("/initialize-faq")
async def initialize_faq(
    file: UploadFile = File(...),
    question_column: str = "question",
    answer_column: str = "answer"
):
    """
    This unified endpoint:
        1. Uploads and parses FAQ file
        2. Builds corpus.txt
        3. Splits into chunks
        4. Creates embeddings in Qdrant
        5. Initializes Redis semantic cache
        6. Returns success response
    """

    # -------------------------
    # Step 1: Load File
    # -------------------------
    if file.content_type == "application/json":
        df = pd.read_json(file.file, lines=True)

    elif file.content_type == "text/csv":
        df = pd.read_csv(file.file)

    elif file.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
        df = pd.read_excel(file.file)

    else:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")

    # -------------------------
    # Step 2: Build corpus.txt
    # -------------------------
    if question_column not in df.columns or answer_column not in df.columns:
        raise HTTPException(
            status_code=400,
            detail=f"Columns '{question_column}' or '{answer_column}' not found."
        )

    corpus = (df[question_column].astype(str) + " " + df[answer_column].astype(str) + " END_OF_CHUNK ").tolist()

    with open("corpus.txt", "w") as f:
        f.write("".join(corpus))

    # -------------------------
    # Step 3: Split and Embed
    # -------------------------
    collection = split_and_store("corpus.txt")
    return JSONResponse(
        status_code=200,
        content={
            "message": "FAQ initialization complete",
            "collection_name": collection,
            "cache": "initialized",
            "corpus": "corpus.txt created",
        }
    )
def split_and_store(corpus_path: str):
    from testing.splitting import FAQSplitter
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_qdrant import QdrantVectorStore
    from langchain_core.documents import Document
    from qdrant_client import QdrantClient
    from qdrant_client.http.models import Distance, VectorParams
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    with open(corpus_path, "r") as f:
        corpus = f.read()
    
    splitter = FAQSplitter()
    chunks = splitter.split_text(corpus)
    
    # Convert string chunks to Document objects
    documents = [Document(page_content=chunk,metadata={"source": "faq"}) for chunk in chunks]
    
    embedding_model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model_name)
    
    QDRANT_URL = os.getenv("QDRANT_URL")
    QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "demo_collection_1")
    
    client = QdrantClient(url=QDRANT_URL)
    embedding_dim = int(os.getenv("EMBEDDING_SIZE", "384"))
    
    # Check if collection exists
    if QDRANT_COLLECTION not in [collection.name for collection in client.get_collections().collections]:
        client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(size=embedding_dim, distance=Distance.COSINE),
        )
    else:
        # Clear existing collection
        client.delete_collection(collection_name=QDRANT_COLLECTION)
        client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(size=embedding_dim, distance=Distance.COSINE),
        )
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=QDRANT_COLLECTION,
        embedding=embeddings
    )
    vector_store = vector_store.add_documents(documents)
    print(f"✅ Stored {len(chunks)} chunks in Qdrant collection '{QDRANT_COLLECTION}'")
    return QDRANT_COLLECTION
try:
    from dotenv import load_dotenv
    import os
    load_dotenv()
    import redis
    REDIS_URL = os.getenv("REDIS_URL")
    try:
        r = redis.Redis.from_url(REDIS_URL) # type: ignore
        r.ping()
        print("✅ Redis is running and accessible")
    except redis.ConnectionError:
        print("❌ Cannot connect to Redis")
        raise

    from redisvl.utils.vectorize import HFTextVectorizer
    from redisvl.extensions.cache.embeddings import EmbeddingsCache

    langcache_embed = HFTextVectorizer(
    model=os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
    cache=EmbeddingsCache(redis_client=r, ttl=3600)
    )
    from redisvl.extensions.cache.llm import SemanticCache
    # generate unique cache name using uuid
    import uuid
    unique_cache_name = f"faq-cache-{uuid.uuid4()}"
    cache = SemanticCache(
        name=unique_cache_name,
        vectorizer=langcache_embed,
        redis_client=r,
        distance_threshold=0.3
    )
except Exception as e:
    print(f"Error initializing Redis cache: {e}")
    cache = None

def retrieve_documents(query: str, k: int = 3 , dataset_path : str = None):
    from langchain_qdrant import QdrantVectorStore
    from langchain_huggingface import HuggingFaceEmbeddings
    from qdrant_client import QdrantClient
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    embedding_model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model_name)
    
    QDRANT_URL = os.getenv("QDRANT_URL")
    QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "demo_collection_1")
    
    client = QdrantClient(url=QDRANT_URL)
    
    vector_store = QdrantVectorStore.from_existing_collection(
        collection_name=QDRANT_COLLECTION,
        embedding=embeddings,
        url=QDRANT_URL
    )
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": k})
    results = retriever.invoke(query)
    print(f"Retrieved {len(results)} documents from Qdrant for query: {query}")
    return results
from langchain_openai import ChatOpenAI
import os
model_name = os.getenv("MODEL_NAME")
base_url = os.getenv("BASE_URL")
api_key = os.getenv("API_KEY")
llm = ChatOpenAI(
model_name=model_name,
base_url=base_url,
api_key=api_key,
        temperature=0,
        max_retries=3,
        verbose=False
    )
prompt_template = """You are a helpful FAQ assistant. Use the following context to answer the question at the end.
If a question cannot be answered using the context, respond with "Sorry , I can't find the answer.".
Context:
{context}
Question: {question}
Answer:"""
@app.post("/query-faq")
def query_faq(question: str):
    if cache:
        cached_response = cache.check(question)
        if cached_response:
            print("✅ Cache Hit.")
            return {"response": cached_response[0]["response"], "source": "cache"}
        else:
            print("❌ Cache Miss.")
            print("⚙️ Generating new response...")
            # Retrieve relevant documents from Qdrant
            documents = retrieve_documents(question, k=3)
            for doc in documents:
                print(f"Retrieved document: {doc.page_content}")
                print("----------------------------------------")
            context = "\n".join([doc.page_content for doc in documents])
            prompt = prompt_template.format(context=context, question=question)
            response = llm.invoke(prompt)
        cache.store(prompt=question, response=response.content)
        return {"response": response.content, "source": "llm"}
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
