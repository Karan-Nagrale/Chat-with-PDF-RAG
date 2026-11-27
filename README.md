# Chat with PDF using RAG

A document question-answering application that allows users to upload PDF, TXT, and Markdown files and ask questions about their content using Retrieval-Augmented Generation (RAG).

The application uses Flask for the backend, Ollama for local language model inference and embeddings, and ChromaDB for vector storage and semantic retrieval.

## Features

- **Document Upload:** Upload PDF, TXT, and Markdown files.
- **Text Extraction:** Extract readable text from uploaded documents.
- **Text Chunking:** Divide documents into smaller overlapping chunks for better retrieval.
- **Embedding Generation:** Generate document embeddings using Ollama.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Semantic Search:** Retrieve relevant document chunks based on user questions.
- **AI-Powered Answers:** Generate context-aware answers using a locally running LLM.
- **Source Information:** Return relevant source information with generated answers.
- **Model Selection:** Retrieve available Ollama chat models.
- **Persistent Storage:** Store document embeddings locally using ChromaDB.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Backend framework and REST APIs |
| Ollama | Local LLM inference and embedding generation |
| Llama 3.2 | Chat model |
| Nomic Embed Text | Embedding model |
| ChromaDB | Vector database |
| PyPDF | PDF text extraction |
| HTML, CSS, JavaScript | Frontend |

## Project Structure

```text
Chat-with-PDF-RAG/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── backend/
│   ├── __init__.py
│   ├── pdf_processor.py
│   ├── text_chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── rag_pipeline.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── uploads/
└── chroma_store/
```

## How It Works

The application follows a Retrieval-Augmented Generation (RAG) workflow:

1. **Document Upload:** The user uploads a document.
2. **Text Extraction:** The backend extracts readable text from the document.
3. **Text Chunking:** The extracted text is divided into smaller overlapping chunks.
4. **Embedding Generation:** Ollama converts each chunk into a numerical vector representation.
5. **Vector Storage:** ChromaDB stores the embeddings along with document metadata.
6. **Question Processing:** The user submits a question.
7. **Semantic Retrieval:** The question is converted into an embedding, and ChromaDB retrieves relevant document chunks.
8. **Answer Generation:** The retrieved context is passed to the LLM through Ollama to generate an answer.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Karan-Nagrale/Chat-with-PDF-RAG.git
```

```bash
cd Chat-with-PDF-RAG
```

### 2. Create a Virtual Environment

```bash
python -m venv env
```

Activate it on Windows PowerShell:

```powershell
.\env\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and Configure Ollama

Install Ollama from:

https://ollama.com/

Pull the required models:

```bash
ollama pull llama3.2
```

```bash
ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the application.

### 5. Configure Environment Variables

Create a `.env` file in the root directory using `.env.example` as a reference.

Configure the following variables:

```env
SECRET_KEY=your-secret-key
DEBUG=True

OLLAMA_BASE_URL=http://localhost:11434

CHAT_MODEL=llama3.2
EMBEDDING_MODEL=nomic-embed-text

CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K=3

COLLECTION_NAME=documents
```

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Load the application homepage |
| GET | `/api/models` | Retrieve available Ollama chat models |
| POST | `/upload` | Upload and process a document |
| POST | `/chat` | Ask questions about uploaded documents |
| GET | `/api/documents` | Retrieve uploaded document information |

## Configuration

The application uses configurable parameters:

- `CHUNK_SIZE`: Number of characters in each text chunk.
- `CHUNK_OVERLAP`: Number of overlapping characters between chunks.
- `TOP_K`: Number of relevant chunks retrieved for a question.
- `CHAT_MODEL`: Ollama model used to generate answers.
- `EMBEDDING_MODEL`: Ollama model used to generate embeddings.

## Current Limitations

- Scanned PDFs without selectable text are not supported because OCR is not currently implemented.
- Ollama must be installed and running locally.
- Answer quality depends on document content, retrieval relevance, and the selected language model.

## Future Improvements

- Add OCR support for scanned PDFs.
- Add document deletion functionality.
- Improve retrieval using hybrid search and reranking.
- Add conversation history.
- Improve error handling and input validation.
- Add automated testing.

## Author

**Karan Nagrale**

- GitHub: https://github.com/Karan-Nagrale


