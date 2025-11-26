import os
import warnings

# Disable ALL warnings
warnings.filterwarnings("ignore")

# Disable HuggingFace tokenizer fork warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# Silence urllib3 OpenSSL warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# Disable SentenceTransformer warnings
warnings.filterwarnings("ignore", module="sentence_transformers")

# Disable LangChain warnings
warnings.filterwarnings("ignore", module="langchain")

# Disable urllib3 NotOpenSSLWarning
from urllib3.exceptions import NotOpenSSLWarning
warnings.filterwarnings("ignore", category=NotOpenSSLWarning)
import redis
from dotenv import load_dotenv
import os
load_dotenv()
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
model="sentence-transformers/all-MiniLM-L6-v2",
cache=EmbeddingsCache(redis_client=r, ttl=3600)
)
from redisvl.extensions.cache.llm import SemanticCache

cache = SemanticCache(
    name="faq-cache",
    vectorizer=langcache_embed,
    redis_client=r,
    distance_threshold=0.3
)

cache.clear()
print("🗃️ Cleared existing cache entries")
import logging

# Disable httpx INFO logs
logging.getLogger("httpx").setLevel(logging.WARNING)
from langchain_openai import ChatOpenAI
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

while True:
    query = input("Enter your question (or 'exit' to quit): ")
    if query.lower() == 'exit':
        break
    cached_response = cache.check(query)
    if cached_response:
        print("🗃️ Retrieved from cache:")
        print(cached_response[0]["response"])
    else:
        print("⚙️ Generating new response...")
        response = llm.invoke(query)
        cache.store(prompt=query, response=response.content)
        print(response.content)
