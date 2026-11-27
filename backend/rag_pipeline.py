import ollama

from config import Config
from backend.embeddings import EmbeddingService
from backend.vector_store import VectorStore


class RAGPipeline:

    def __init__(self):

        self.client = ollama.Client(
            host=Config.OLLAMA_BASE_URL
        )

        self.chat_model = Config.CHAT_MODEL

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

    def retrieve_context(self, question: str):
        """
        Retrieve relevant document chunks.
        """

        # Generate question embedding
        query_embedding = (
            self.embedding_service.generate_embedding(question)
        )

        # Search relevant chunks
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=Config.TOP_K
        )

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        retrieved_chunks = []

        for document, metadata, distance in zip(
            documents,
            metadatas,
            distances
        ):

            retrieved_chunks.append({
                "text": document,
                "document_id": metadata["document_id"],
                "page": metadata["page"],
                "distance": distance
            })

        return retrieved_chunks

    def build_prompt(
        self,
        question: str,
        retrieved_chunks: list[dict]
    ):
        """
        Build a prompt using retrieved document context.
        """

        context = ""

        for index, chunk in enumerate(retrieved_chunks, start=1):

            context += (
                f"\n[Source {index}]\n"
                f"Document: {chunk['document_id']}\n"
                f"Page: {chunk['page']}\n"
                f"Content: {chunk['text']}\n"
            )

        prompt = f"""
You are a helpful AI assistant that answers questions
based on the provided document context.

Follow these rules:

1. Answer using only the provided context.
2. Do not invent information.
3. If the answer is not available in the context,
   clearly say that you cannot find the answer
   in the uploaded documents.
4. Keep answers clear and easy to understand.
5. Mention relevant source pages when possible.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

ANSWER:
"""

        return prompt

    def generate_answer(
        self,
        prompt: str,
        model: str = None
    ):
        """
        Generate an answer using Ollama.
        """

        try:

            response = self.client.chat(
                model=model or self.chat_model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            return response["message"]["content"]

        except Exception as error:

            raise RuntimeError(
                f"Answer generation failed: {error}"
            ) from error

    def ask_question(
        self,
        question: str,
        model: str = None
    ):
        """
        Complete RAG question-answering process.
        """

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve relevant chunks
        retrieved_chunks = self.retrieve_context(question)

        # Step 2: Check whether relevant context exists
        if not retrieved_chunks:
            return {
                "answer": (
                    "I could not find relevant information "
                    "in the uploaded documents."
                ),
                "sources": []
            }

        # Step 3: Build prompt
        prompt = self.build_prompt(
            question,
            retrieved_chunks
        )

        # Step 4: Generate answer
        answer = self.generate_answer(
            prompt,
            model=model
        )

        # Step 5: Prepare source information
        sources = []

        for chunk in retrieved_chunks:

            sources.append({
                "document_id": chunk["document_id"],
                "page": chunk["page"],
                "distance": chunk["distance"]
            })

        return {
            "answer": answer,
            "sources": sources
        }