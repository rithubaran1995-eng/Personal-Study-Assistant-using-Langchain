
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings

print("Loading embedding model...")

embeddings = FastEmbedEmbeddings(
    model_name="BAAI/bge-small-en-v1.5"
)

texts = [
    "What is cloud computing?",
    "Azure virtual machines are cloud resources."
]

vectors = embeddings.embed_documents(texts)

print("Embedding model loaded successfully!")
print("Number of vectors:", len(vectors))
print("Vector dimensions:", len(vectors[0]))
