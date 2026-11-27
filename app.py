import uuid

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from config import Config

from backend.pdf_processor import extract_document
from backend.text_chunker import chunk_text
from backend.embeddings import EmbeddingService
from backend.vector_store import VectorStore
from backend.rag_pipeline import RAGPipeline


# Initialize Flask Application
app = Flask(__name__)

app.config["SECRET_KEY"] = Config.SECRET_KEY

app.config["MAX_CONTENT_LENGTH"] = Config.MAX_CONTENT_LENGTH


# Initialize Backend Services
embedding_service = EmbeddingService()

vector_store = VectorStore()

rag_pipeline = RAGPipeline()


# Allowed File Extensions
ALLOWED_EXTENSIONS = Config.ALLOWED_EXTENSIONS


def allowed_file(filename):

    extension = "." + filename.rsplit(".", 1)[-1].lower()

    return extension in ALLOWED_EXTENSIONS


# Home Route
@app.route("/")
def home():

    return render_template("index.html")


# Get Available Ollama Models
@app.route("/api/models", methods=["GET"])
def api_models():

    try:

        import ollama

        client = ollama.Client(
            host=Config.OLLAMA_BASE_URL
        )

        response = client.list()

        models = response.get("models", [])

        model_names = [
            model.model
            for model in models
            if "embed" not in model.model.lower()
        ]

        return jsonify({
            "models": model_names,
            "default": Config.CHAT_MODEL
        })

    except Exception:

        return jsonify({
            "models": [],
            "error": "Unable to connect to Ollama."
        }), 503


# Upload Document
@app.route("/upload", methods=["POST"])
def upload_document():

    if "file" not in request.files:

        return jsonify({
            "error": "No file selected."
        }), 400

    file = request.files["file"]

    if file.filename == "":

        return jsonify({
            "error": "Please select a file."
        }), 400

    if not allowed_file(file.filename):

        return jsonify({
            "error": "Only PDF, TXT and Markdown files are allowed."
        }), 400

    filename = secure_filename(file.filename)

    if not filename:

        return jsonify({
            "error": "Invalid filename."
        }), 400

    document_id = str(uuid.uuid4())

    filepath = Config.UPLOAD_FOLDER / (
        f"{document_id}_{filename}"
    )

    try:

        # Save Uploaded Document
        file.save(filepath)

        # Extract Document Text
        pages = extract_document(str(filepath))

        # Generate Text Chunks
        chunks = chunk_text(pages)

        if not chunks:

            raise ValueError(
                "No readable text found in the document."
            )

        # Extract Text from Chunks
        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        # Generate Embeddings
        embeddings = embedding_service.generate_embeddings(
            texts
        )

        # Store in ChromaDB
        chunk_count = vector_store.add_documents(
            chunks=chunks,
            embeddings=embeddings,
            document_id=document_id,
            filename=filename
        )

        return jsonify({

            "message": "Document uploaded successfully.",

            "document_id": document_id,

            "filename": filename,

            "chunks": chunk_count

        }), 201

    except Exception as error:

        filepath.unlink(missing_ok=True)

        return jsonify({
            "error": str(error)
        }), 500


# Chat API
@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    question = (data.get("question") or "").strip()

    model = (data.get("model") or "").strip()

    if not question:

        return jsonify({
            "error": "Please enter a question."
        }), 400

    try:

        result = rag_pipeline.ask_question(
            question=question,
            model=model or Config.CHAT_MODEL
        )

        return jsonify({

            "answer": result["answer"],

            "sources": result["sources"]

        })

    except Exception as error:

        return jsonify({
            "error": str(error)
        }), 500


# Get Uploaded Documents
@app.route("/api/documents", methods=["GET"])
def get_documents():

    try:

        results = vector_store.collection.get(
            include=["metadatas"]
        )

        documents = {}

        for metadata in results["metadatas"]:

            document_id = metadata["document_id"]

            if document_id not in documents:

                documents[document_id] = {
                    "document_id": document_id,
                    "filename": metadata["filename"],
                    "chunks": 0
                }

            documents[document_id]["chunks"] += 1

        return jsonify({
            "documents": list(documents.values())
        })

    except Exception as error:

        return jsonify({
            "error": str(error)
        }), 500


# Run Application
if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=Config.DEBUG
    )