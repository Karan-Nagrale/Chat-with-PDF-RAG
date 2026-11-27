import chromadb

from config import Config


class VectorStore:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=str(Config.CHROMA_DB_PATH)
        )

        self.collection = self.client.get_or_create_collection(
            name=Config.COLLECTION_NAME,
            metadata={
                "hnsw:space": "cosine"
            }
        )

    def add_documents(
        self,
        chunks: list[dict],
        embeddings: list[list[float]],
        document_id: str,
        filename: str
    ):
        """
        Store document chunks and embeddings in ChromaDB.
        """

        if not chunks:
            raise ValueError("No chunks provided.")

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        ids = []
        documents = []
        metadatas = []

        for index, chunk in enumerate(chunks):

            ids.append(f"{document_id}_{index}")

            documents.append(chunk["text"])

            metadatas.append({
                "document_id": document_id,
                "filename": filename,
                "page": chunk["page"],
                "chunk_index": chunk["chunk_index"]
            })

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(ids)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = Config.TOP_K
    ):
        """
        Search for similar document chunks.
        """

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if top_k <= 0:
            raise ValueError("Top K must be greater than zero.")

        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

    def delete_document(self, document_id: str):
        """
        Delete all chunks belonging to a document.
        """

        self.collection.delete(
            where={
                "document_id": document_id
            }
        )

    def get_document_count(self):
        """
        Return the total number of stored chunks.
        """

        return self.collection.count()