
import hashlib
import pymupdf

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_chroma import Chroma

from src.database import (
    get_document_by_hash,
    add_document,
    get_all_documents,
    delete_document
)

class RAGPipeline:

    def __init__(self):

        self.embeddings = FastEmbedEmbeddings(
            model_name="BAAI/bge-small-en-v1.5"
        )

        self.vector_store = Chroma(
            collection_name="study_materials",
            embedding_function=self.embeddings,
            persist_directory="./chroma_db",
            collection_metadata={"hnsw:space": "cosine"}
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=150,
            separators=["\n\n", "\n", " ", ""]
        )

    def process_pdf(self, uploaded_file):

        file_bytes = uploaded_file.getvalue()

        # 1. Generate document hash
        file_hash = hashlib.sha256(
            file_bytes
        ).hexdigest()

        # 2. Check duplicate
        existing = get_document_by_hash(file_hash)

        if existing:
            return {
                "status": "duplicate",
                "message": "This PDF is already indexed."
            }

        # 3. Extract PDF text
        pdf = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        documents = []
        ids = []
        chunk_index = 0

        for page_number, page in enumerate(pdf, start=1):

            text = " ".join(
                page.get_text("text").split()
            )

            if not text:
                continue

            page_documents = self.splitter.create_documents(
                texts=[text],
                metadatas=[{
                    "source": uploaded_file.name,
                    "page": page_number,
                    "doc_id": file_hash
                }]
            )

            for document in page_documents:
                chunk_id = hashlib.sha256(
                    f"{file_hash}|{page_number}|{chunk_index}".encode()
                ).hexdigest()

                document.metadata["chunk_index"] = chunk_index
                documents.append(document)
                ids.append(chunk_id)
                chunk_index += 1

        page_count = len(pdf)
        pdf.close()

        if not documents:
            return {
                "status": "empty",
                "message": "No extractable text found."
            }

        # 4. Store LangChain documents in ChromaDB
        batch_size = 64

        try:
            for start in range(0, len(documents), batch_size):

                end = start + batch_size

                self.vector_store.add_documents(
                    documents=documents[start:end],
                    ids=ids[start:end]
                )

            # 5. Register document in SQLite
            add_document(
                doc_id=file_hash,
                filename=uploaded_file.name,
                file_hash=file_hash,
                pages=page_count,
                chunks=len(documents)
            )

        except Exception:
            self.vector_store.delete(
                where={"doc_id": file_hash}
            )
            raise

        return {
            "status": "success",
            "chunks": len(documents),
            "pages": page_count
        }

    def get_documents(self):
        return get_all_documents()

    def delete_pdf(self, doc_id):

        # Delete all chunks belonging to this PDF
        self.vector_store.delete(
            where={"doc_id": doc_id}
        )

        # Remove document registry entry
        delete_document(doc_id)

        return True


    def search(self, question, top_k=4):

        # Get currently active documents from SQLite
        documents = self.get_documents()

        active_doc_ids = [
            doc["doc_id"] for doc in documents
        ]

        # No active documents
        if not active_doc_ids:
            return []

        # Search LangChain documents only within active documents
        results = self.vector_store.similarity_search_with_score(
            query=question,
            k=top_k,
            filter={
                "doc_id": {
                    "$in": active_doc_ids
                }
            }
        )

        matches = []

        for document, score in results:

            matches.append({
                "text": document.page_content,
                "source": document.metadata["source"],
                "page": document.metadata["page"],
                "distance": score
            })

        return matches
