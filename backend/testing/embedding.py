from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

with open("corpus.txt", "r") as f:
    corpus = f.read()

from splitting import FAQSplitter

splitter = FAQSplitter()
chunks = splitter.split_text(corpus)

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

client = QdrantClient(url="http://localhost:6333")

# Create collection if it doesn't exist
if "demo_collection_1" not in [collection.name for collection in client.get_collections().collections]:
     client.create_collection(
        collection_name="demo_collection_1",
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )
vector_store = QdrantVectorStore.from_existing_collection(
    client=client,
    collection_name="demo_collection_1",
    embedding=embeddings,
)

qdrant = vector_store.from_texts(chunks, embedding=embeddings)

retriever = qdrant.as_retriever(search_type="similarity", search_kwargs={"k": 3})

query = "How can I reset my password?"
docs = retriever.get_relevant_documents(query)
print(f"Top {len(docs)} relevant documents for the query: '{query}'")
print(docs)
for doc in docs:
    print(doc.page_content)
    print("similarity score:",doc.metadata.get("score"))
    print("-----")
