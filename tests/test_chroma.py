
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

# 1. Load our selected local embedding model
print("Loading BGE embedding model...")

embeddings = FastEmbedEmbeddings(
    model_name="BAAI/bge-small-en-v1.5"
)

# 2. Connect to persistent ChromaDB
vector_store = Chroma(
    collection_name="study_materials",
    embedding_function=embeddings,
    persist_directory="./chroma_db",
    collection_metadata={"hnsw:space": "cosine"}
)

# 3. Prepare sample document
ids = ["test1"]
documents = [
    Document(
        page_content="Azure is Microsoft's cloud computing platform.",
        metadata={"source": "test", "page": 1, "doc_id": "test"}
    )
]

# 4. Store the LangChain document in ChromaDB
vector_store.add_documents(
    documents=documents,
    ids=ids
)

print("Document successfully stored!")

# 6. Search using a question
question = "What is Azure?"

results = vector_store.similarity_search(question, k=1)

# 7. Display results
print("\nSearch successful!")
print("Question:", question)
print("Retrieved document:", results[0].page_content)
print("Document metadata:", results[0].metadata)

print("\nChromaDB + FastEmbed working successfully!")
