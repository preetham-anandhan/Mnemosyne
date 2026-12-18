# Mnemosyne

A modular, context-aware personal AI assistant and Retrieval-Augmented Generation (RAG) framework built around the `ici` Python package. Mnemosyne combines an async Telegram personal assistant pipeline with a FastAPI document RAG web interface and Google Drive ingestion support.

---

## Features

- **Context-Aware Retrieval:** Indexes conversations and documents into ChromaDB with `all-MiniLM-L6-v2` embeddings for semantic search and RAG responses.
- **Modular Clean Architecture:** Interface-driven components (`ici/core/interfaces/`) for ingestors, preprocessors, embedders, vector stores, validators, prompt builders, generators, loggers, state managers, and chat history.
- **Telegram Ingestion and CLI (`main.py`):** Incremental direct-message ingestion via Telethon MTProto (`TelegramIngestor`), SQLite watermarking (`StateManager`), JSON chat history (`JSONChatHistoryManager`), and an interactive async CLI (`command_line_controller`).
- **Document RAG Web UI (`ici/web/app.py`):** FastAPI server with drag-and-drop `.txt`, `.pdf`, and `.docx` upload (`/upload`), semantic search (`/search`), and RAG Q&A (`/ask`).
- **Google Drive Integration (`ici/adapters/google_drive.py`):** OAuth2 Drive v3 adapter for listing and ingesting `.txt`, `.pdf`, and `.docx` files.
- **Flexible LLM Providers:** Supports OpenRouter, OpenAI, and local Ollama models configured in `config.yaml`.

---

## Tech Stack

- **Language and Runtime:** Python 3.10+, `asyncio`
- **Embeddings and Vector DB:** `sentence-transformers` (`all-MiniLM-L6-v2`), `torch`, `chromadb`, `faiss-cpu`, `numpy`
- **LLM Integrations:** `openai`, `langchain`, `langchain-openai`, `langchain-community`, `langchain-anthropic`, `langchain-ollama`, OpenRouter HTTP API
- **Data Sources and Parsing:** `telethon`, `google-api-python-client`, `google-auth-oauthlib`, `PyPDF2`, `python-docx`, `chardet`, `nltk`
- **Web Interface:** FastAPI, Uvicorn, Jinja2
- **Logging and Config:** PyYAML, `python-dotenv`, `logtail-python`
- **Testing:** `pytest`, `pytest-cov`, `pytest-asyncio`

---

## Project Structure

```text
Mnemosyne/
├── .env.example                  # Environment variable template
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE                       # MIT License
├── PROJECT_ANALYSIS.md           # Detailed architecture and pipeline guide
├── README.md
├── config.yaml                   # Central YAML configuration
├── install.bat / install.sh      # Automated clone and setup scripts
├── setup.bat / setup.sh          # Virtual environment and dependency setup
├── setup.py                      # Package definition (mnemosyne)
├── requirements.txt              # Python dependencies
├── pytest.ini                    # Pytest configuration
├── main.py                       # CLI entry point (prints Mnemosyne banner)
├── ici/
│   ├── adapters/                 # Telegram, Chroma, LangChain, OpenAI, CLI, Drive adapters
│   ├── core/                     # Interfaces, exceptions, VectorStore, RAGEngine, DocumentProcessor
│   ├── utils/                    # Config loader, env loader, SQLite StateManager, banner, text utils
│   └── web/                      # FastAPI document RAG server and HTML template
├── docs/                         # Specs, architecture diagrams (Mermaid), and examples
├── examples/                     # Example scripts for Telegram, chat, and vector search
├── test_data/                    # Sample .txt, .pdf, and .docx test files
└── tests/                        # Unit and adapter test suite
```

---

## Prerequisites

- Python 3.10 or higher
- Git
- API credentials depending on which mode you run:
  - **LLM Generator:** `GENERATOR_API_KEY` (OpenRouter / OpenAI API key, or local Ollama)
  - **Telegram CLI (`main.py`):** `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, `TELEGRAM_PHONE_NUMBER`, and optional `TELEGRAM_SESSION_STRING`

---

## Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/preetham-anandhan/Mnemosyne.git
cd Mnemosyne
```

### 2. Create a Virtual Environment and Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*(Alternatively, run `setup.bat` on Windows or `./setup.sh` on macOS/Linux.)*

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

- Windows (PowerShell): `Copy-Item .env.example .env`
- macOS / Linux: `cp .env.example .env`

| Variable | Purpose |
|---|---|
| `GENERATOR_API_KEY` | Primary API key for LLM generation (`config.yaml` and `RAGEngine`) |
| `TELEGRAM_API_ID` | Telegram API ID from `https://my.telegram.org/apps` |
| `TELEGRAM_API_HASH` | Telegram API hash |
| `TELEGRAM_PHONE_NUMBER` | Phone number with country code |
| `TELEGRAM_SESSION_STRING` | Telethon session string (generated on first run if omitted) |
| `INGESTION_HOST` | Optional Betterstack/Logtail ingestion host |
| `SOURCE_TOKEN` | Optional Betterstack/Logtail source token |

---

## Running the Application

### CLI Assistant (Telegram RAG)

```bash
python main.py
```

Available CLI commands: `help`, `health`, `exit`, `quit` (and `/new` / `/help` in conversation).

### Document RAG Web UI (FastAPI)

```bash
python -m ici.web.app
```

Open `http://localhost:8000` in your browser to upload `.txt`/`.pdf`/`.docx` files, search chunks, and ask questions.

---

## Changing the AI Model (`config.yaml`)

Update the `generator` block in `config.yaml` to switch between OpenRouter, OpenAI, or Ollama models:

```yaml
generator:
  api_key: $GENERATOR_API_KEY
  model: deepseek/deepseek-chat-v3-0324:free
  provider: openrouter
  type: langchain
  default_options:
    temperature: 0.7
    max_tokens: 1024
```

---

## Running Tests

```bash
pytest
```

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
