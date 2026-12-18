# Mnemosyne — Complete Project Analysis & Architecture Guide

This document provides a comprehensive, end-to-end technical analysis of the **Mnemosyne** repository (`mnemosyne` `v0.1.0`), built around the modular `ici` package.

---

## 1. Executive Summary & Dual-Track Architecture

The codebase contains **two distinct but coexisting RAG (Retrieval-Augmented Generation) tracks** inside the `ici` package:

1. **Track A — Modular ICI Framework (Telegram Personal Assistant & CLI)**
   - **Entry point**: `main.py` → `ici/adapters/controller/command_line.py` → `TelegramOrchestrator` (`ici/adapters/orchestrators/telegram_orchestrator.py`).
   - **Design**: Clean Architecture with abstract interfaces (`ici/core/interfaces/`), pluggable adapters (`ici/adapters/`), async-first execution, YAML-driven configuration (`config.yaml`), SQLite checkpointing (`StateManager`), JSON chat history (`JSONChatHistoryManager`), and structured JSON logging (`StructuredLogger`).
   - **Data Source**: Direct messages from Telegram fetched via Telethon (MTProto).

2. **Track B — Document RAG, FastAPI Web UI & Google Drive Extension**
   - **Entry points**: `ici/web/app.py` (FastAPI web server + `ici/web/templates/index.html`), `test_rag.py`, `test_ingestion.py`, `test_enhanced_ingestion.py`, `test_google_drive_integration.py`.
   - **Design**: Lightweight synchronous/web pipeline built directly in `ici/core/` (`VectorStore`, `DocumentProcessor`, `RAGEngine`, `scraper.py`), `ici/adapters/vector_store.py` (`VectorStoreAdapter`), `ici/adapters/google_drive.py` (`GoogleDriveAdapter`), `ici/utils/text_processor.py` (`TextPreprocessor`), and `ici/utils/file_utils.py`.
   - **Data Sources**: Local `.txt`, `.pdf`, `.docx` files (via web upload or directory ingestion) and Google Drive files.

---

## 2. Complete Repository & Folder Analysis

### 2.1 Root Directory

| File / Folder | Purpose |
| :--- | :--- |
| `main.py` | Primary CLI entry point. Sets `TOKENIZERS_PARALLELISM="false"`, suppresses warnings, prints the ASCII banner (`ici.utils.print_banner`), and runs `asyncio.run(command_line_controller())`. |
| `config.yaml` | Active central YAML configuration for embedders, LLM generator, Telegram ingestor, logger, orchestrator, pipeline, preprocessor, prompt builder, SQLite state manager, validator, ChromaDB, chat history manager, and user ID generator. Uses `$ENV_VAR` placeholders. |
| `config.yaml.bak` | Backup of `config.yaml` (identical except `prompt_builder.template` uses `"Your tone should be pleasent and friendly"`). |
| `.env.example` | Environment variable template for Telegram, LLM Generator, and Betterstack/Logtail credentials. *(No `.env` file is committed/present in the workspace.)* |
| `requirements.txt` | Core Python dependencies (`pyyaml`, `sentence-transformers`, `torch`, `faiss-cpu`, `telethon`, `chromadb`, `numpy`, `logtail-python`, `openai`, `langchain*`, `python-dotenv`, `pytest*`, `black`). |
| `setup.py` | Package definition (`name="mnemosyne"`, `version="0.1.0"`, `python_requires=">=3.8"`). |
| `install.sh`, `install.bat` | Experimental one-line installers for macOS/Linux and Windows. |
| `setup.sh`, `setup.bat` | Quick setup scripts that create virtual environments and install dependencies. |
| `pytest.ini` | Pytest configuration targeting `tests/` with coverage scoped to `ici`. |
| `README.md` | Project overview, setup instructions, and model switching guide (OpenAI, Anthropic, Ollama). |
| `CONTRIBUTING.md`, `LICENSE`, `changelog`, `troubleshoot.md` | Contribution guide, MIT License, spec changelog, and macOS C++ build troubleshooting. |
| `test_rag.py` | Standalone Track B test: adds a sample string to `VectorStore` and queries `RAGEngine`. |
| `test_ingestion.py` | Ingests `.txt` files from `test_data/` into `VectorStoreAdapter(use_persistent=True)` and runs similarity searches. |
| `test_enhanced_ingestion.py` | Generates `.pdf`, `.docx` (with tables), and `.txt` files in `test_data/documents/`, ingests them via `ingest_directory`, and tests retrieval. |
| `test_google_drive_integration.py` | Downloads `.txt`/`.pdf`/`.docx` files from Google Drive via `GoogleDriveAdapter`, processes them with `DocumentProcessor`, and queries `VectorStore`. |
| `test_data/` | Sample `.txt` files (`ml.txt`, `python.txt`, `vectors.txt`, `web.txt`) and `test_data/documents/` (`ai.pdf`, `data_science.docx`, `nlp.txt`). |
| `docs/` | Design docs (`functional-requirements.md`, `tech-specs.md`, `project_structure.md`), 10 Mermaid architecture diagrams (`docs/diagrams/*.mmd`), feature specs (`docs/features/`), and code/config examples (`docs/code-examples/`, `docs/config-examples/`). |
| `examples/` | 13 runnable example scripts for Telegram debugging, session generation, ingestion pipelines, chat, and basic/advanced vector store querying (`query_vectorstore_example.py`, `advanced_vector_query.py`). |
| `tests/` | Automated test suite (`tests/unit/` and `tests/adapters/`). |
| `.github/workflows/ci.yml` | Minimal CI workflow placeholder file. |

---

### 2.2 The `ici/` Package Breakdown

#### `ici/core/` — Interfaces, Exceptions & Track B Core
- **`ici/core/interfaces/`** (12 Abstract Base Classes defining the ICI contract):
  - `ingestor.py` (`Ingestor`), `preprocessor.py` (`Preprocessor`), `embedder.py` (`Embedder`), `vector_store.py` (`VectorStore`), `validator.py` (`Validator`), `prompt_builder.py` (`PromptBuilder`), `generator.py` (`Generator`), `orchestrator.py` (`Orchestrator`), `pipeline.py` (`IngestionPipeline`), `logger.py` (`Logger`), `chat_history_manager.py` (`ChatHistoryManager`), `user_id_generator.py` (`UserIDGenerator`).
- **`ici/core/exceptions/__init__.py`**: Custom exception hierarchy rooted at `ICIError` (`IngestionError`, `IngestorError`, `APIAuthenticationError`, `APIRateLimitError`, `DataFetchError`, `PreprocessorError`, `IngestionPipelineError`, `QueryError`, `ValidationError`, `EmbeddingError`, `VectorStoreError`, `PromptBuilderError`, `GenerationError`, `OrchestratorError`, `ConfigurationError`, `ComponentLoadError`, `LoggerError`, `ChatHistoryError`, `ChatIDError`, `ChatStorageError`, `UserIDError`).
- **Track B Core Modules**:
  - `ici/core/vector_store.py` (`VectorStore`): ChromaDB wrapper with cosine HNSW space (`collection_name="documents"`).
  - `ici/core/document_processor.py` (`DocumentProcessor`): Connects `TextPreprocessor` and `VectorStore`.
  - `ici/core/scraper.py` (`BaseDocumentScraper`, `TextFileScraper`, `PDFScraper`, `DocxScraper`, `DocumentScraperFactory`, `scrape_file`): Extracts text from `.txt`, `.pdf`, and `.docx` (including `.docx` tables) into `(content, DocumentMetadata)`.
  - `ici/core/rag_engine.py` (`RAGEngine`): Queries `VectorStore` and calls OpenRouter directly over HTTP (`requests.post`).

#### `ici/adapters/` — Concrete Component Implementations
- **`controller/command_line.py`**: Async CLI REPL (`command_line_controller()`), supporting `help`, `health`, `exit`, `quit`, and forwarding all other inputs to `TelegramOrchestrator.process_query(source="cli", user_id="admin", ...)`.
- **`ingestors/telegram.py` (`TelegramIngestor`)**: Connects to Telegram via Telethon MTProto (`StringSession`), fetches direct-message user dialogs (`dialog.is_user`), skips groups/channels and non-text messages, handles `FloodWaitError` and rate-limiting (`request_delay: 0.5`).
- **`preprocessors/telegram.py` (`TelegramPreprocessor`)**: Groups messages per conversation into time windows (`15` min), splits oversized groups into chunks (`max_messages_per_chunk: 10`, `include_overlap: true`), formats dialogue lines, and sanitizes metadata for ChromaDB.
- **`pipelines/telegram.py` (`TelegramIngestionPipeline`)**: Coordinates `StateManager` → `TelegramIngestor` → `TelegramPreprocessor` → `SentenceTransformerEmbedder` → `ChromaDBStore` in batches (`batch_size: 100`).
- **`embedders/sentence_transformer.py` (`SentenceTransformerEmbedder`)**: Generates 384-dimensional dense vectors via `sentence-transformers` (`all-MiniLM-L6-v2`).
- **`vector_stores/chroma.py` (`ChromaDBStore`)**: Concrete `VectorStore` implementation using `chromadb.PersistentClient` (or in-memory `chromadb.Client`) with pre-computed embeddings.
- **`validators/rule_based.py` (`RuleBasedValidator`)**: Validates request origin (`source == "cli"`).
- **`prompt_builders/basic_prompt_builder.py` (`BasicPromptBuilder`)**: Formats `{context}` and `{question}` templates with truncation and fallback/error templates.
- **`generators/`**:
  - `factory.py` (`create_generator`): Instantiates `OpenAIGenerator` or `LangchainGenerator` based on `generator.type` in `config.yaml`.
  - `langchain_generator.py` (`LangchainGenerator`): LangChain `LLMChain` wrapper supporting `openai`, `ollama`, and `openrouter` (with `ConversationBufferMemory` and exponential backoff retries).
  - `openai_generator.py` (`OpenAIGenerator`): Direct `AsyncOpenAI` client wrapper with exponential backoff retries.
- **`chat/json_chat_history_manager.py` (`JSONChatHistoryManager`)**: Persists per-user, per-chat JSON transcripts atomically on disk (default `./chats/<user_id>/<chat_id>.json`) with `asyncio.Lock`.
- **`user_id/default_user_id_generator.py` (`DefaultUserIDGenerator`)**: Standardizes IDs as `<source>:<identifier>` (e.g., `cli:admin`, `web:user-xxxxxxxx`).
- **`loggers/structured_logger.py` (`StructuredLogger`)**: Emits JSON-formatted logs with caller module/function/line info to console (colorized), rotating/file output (`./logs/structured_logger.log`), and optionally Betterstack/Logtail.
- **`orchestrators/telegram_orchestrator.py` (`TelegramOrchestrator`)**: Master coordinator for Track A initialization, auto-ingestion, `/new` & `/help` commands, validation, retrieval, prompt construction, generation, chat persistence, and health checks.
- **Track B Root Adapters**:
  - `ici/adapters/vector_store.py` (`VectorStoreAdapter`): Reads `vector_stores.chroma` from `config.yaml`, ingests `DocumentMetadata` + text using ChromaDB's built-in embedder.
  - `ici/adapters/google_drive.py` (`GoogleDriveAdapter`): OAuth2 Drive v3 adapter listing and downloading `.txt`, `.pdf`, `.docx` files.

#### `ici/utils/` — Shared Utilities
- `config.py`: Loads YAML (`ICI_CONFIG_PATH` or `config.yaml`) and recursively substitutes `$VAR` / `${VAR}` from `os.environ`.
- `load_env.py`: Loads `.env` into `os.environ` using `python-dotenv` (`override=True`).
- `state_manager.py` (`StateManager`): Thread-local SQLite persistence (`ingestor_state` table) tracking `last_timestamp` and JSON `additional_metadata` per ingestor.
- `component_loader.py`: Dynamic `importlib` class loading and instantiation utilities.
- `datetime_utils.py`: UTC-aware timestamp and ISO-8601 parsing helpers.
- `file_utils.py`: `ingest_file()` and `ingest_directory()` helpers for Track B (`scrape_file` → `VectorStoreAdapter`).
- `text_processor.py` (`TextPreprocessor`): NLTK-based text cleaning, stopword removal, lemmatization, overlapping sentence-boundary chunking (`split_into_chunks`), and `.txt`/`.docx`/`.pdf` extraction (`chardet`, `python-docx`, `PyPDF2`).
- `print_banner.py`: Prints the startup ASCII banner.

#### `ici/web/` — FastAPI Document RAG Web Interface
- `ici/web/app.py`: FastAPI server exposing:
  - `GET /`: Renders `ici/web/templates/index.html` (Tailwind CSS drag-and-drop uploader, Q&A chat box, and semantic search UI).
  - `POST /upload`: Saves uploaded files temporarily to `./uploads/`, extracts & cleans text via `TextPreprocessor.process_file()`, stores in `VectorStore`, then deletes the temp file.
  - `POST /search`: Queries `VectorStore.search(query, top_k=5)` and returns chunks + similarity scores.
  - `POST /ask`: Calls `RAGEngine.get_answer(question)` and returns `answer`, `sources`, and `relevant_docs`.

---

## 3. Tech Stack

| Layer | Technologies & Libraries |
| :--- | :--- |
| **Language & Runtime** | Python `3.10+` (`setup.py` specifies `>=3.8`, `README.md` specifies `>=3.10`), `asyncio` |
| **Configuration & Env** | PyYAML (`>=6.0`), `python-dotenv` (`>=1.0.1`) |
| **Embeddings** | `sentence-transformers` (`>=3.4.1`), PyTorch (`>=2.2.0` / `>=2.6.0`), HuggingFace `all-MiniLM-L6-v2` (384-dim); ChromaDB built-in ONNX `all-MiniLM-L6-v2` in Track B |
| **Vector Database** | ChromaDB (`>=0.6.3`) with SQLite metadata store + HNSW vector index (`faiss-cpu>=1.7.0` also listed in dependencies) |
| **State & History Storage** | SQLite3 (`StateManager` for ingestion watermarks); JSON files (`JSONChatHistoryManager` for conversation history) |
| **LLM Orchestration & APIs** | LangChain (`langchain>=0.3.21`, `langchain-openai>=0.1.0`, `langchain-community>=0.3.20`, `langchain-anthropic>=0.3.10`, `langchain-ollama>=0.3.0`), `openai>=1.68.0`, OpenRouter REST API (`requests`), Ollama |
| **Data Ingestion Sources** | `telethon` (`>=1.39.0`, MTProto Telegram API), Google Drive API v3 (`google-api-python-client`, `google-auth-oauthlib`), `PyPDF2`, `python-docx`, `chardet`, `nltk` |
| **Web UI** | FastAPI, Uvicorn, Jinja2, Tailwind CSS (CDN in `index.html`) |
| **Logging & Observability** | Python `logging` + JSON structured logs (`StructuredLogger`), optional Betterstack/Logtail (`logtail-python>=0.3.3`) |
| **Testing & Formatting** | `pytest` (`>=7.0.0`), `pytest-cov`, `pytest-asyncio`, `black`, `reportlab` (for test PDF generation) |

---

## 4. LLM API Keys & Secrets Management

All sensitive credentials are kept out of `config.yaml` via `$ENV_VAR` placeholders and resolved at runtime by `ici/utils/config.py` (`_process_env_vars`) or `python-dotenv`.

### 4.1 LLM / Generator API Keys

| Environment Variable / Key | Where It Is Read | Purpose & Behavior |
| :--- | :--- | :--- |
| **`GENERATOR_API_KEY`** | `.env` → `config.yaml` (`generator.api_key: $GENERATOR_API_KEY`) and directly via `os.getenv("GENERATOR_API_KEY")` in `RAGEngine` | **Primary LLM key** used by both tracks. In Track A (`config.yaml`), it authenticates `LangchainGenerator` with `provider: openrouter` and model `deepseek/deepseek-chat-v3-0324:free`. In Track B (`RAGEngine`), it authenticates direct HTTP calls to OpenRouter (`mistralai/mistral-7b-instruct`). |
| **`OPENAI_API_KEY`** | `LangchainGenerator._get_credentials()` & `OpenAIGenerator.initialize()` | Fallback environment variable if `generator.api_key` is unset in `config.yaml` when `provider: openai`. |
| **`OPENROUTER_API_KEY`** | `LangchainGenerator._get_credentials()` | Fallback environment variable if `generator.api_key` is unset in `config.yaml` when `provider: openrouter`. |
| **`ANTHROPIC_API_KEY`** | `LangchainGenerator._get_credentials()` | Fallback environment variable when `provider: anthropic`. *(Note: `_get_credentials()` checks this, and `README.md` documents `provider: anthropic`, though `LangchainGenerator.initialize()` / `generate()` currently only implement LLM instantiation branches for `openai`, `ollama`, and `openrouter`.)* |
| **Ollama (`base_url`)** | `config.yaml` (`generator.base_url`, defaults to `http://localhost:11434`) | Local/remote Ollama requires **no API key**; `_get_credentials()` returns the `base_url`. |

### 4.2 Other API Keys & Credentials

| Credential / Env Var | Component | Purpose |
| :--- | :--- | :--- |
| `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, `TELEGRAM_PHONE_NUMBER`, `TELEGRAM_SESSION_STRING` | `TelegramIngestor` (`config.yaml` `ingestors.telegram`) | Authenticates Telethon MTProto client against Telegram. On first login without a session string, `TelegramIngestor` prints the generated `TELEGRAM_SESSION_STRING` to stdout for saving into `.env`. |
| `SOURCE_TOKEN`, `INGESTION_HOST` | `StructuredLogger` (`config.yaml` `loggers.structured_logger`) | Optional Betterstack/Logtail remote log shipping (disabled by default: `use_betterstack: false`). |
| `credentials.json`, `token.json` | `GoogleDriveAdapter` (`ici/adapters/google_drive.py`) | Google OAuth2 client secrets and cached user token for `drive.readonly` scope. |

---

## 5. Ingestion Pipeline & How the Vector Database Is Stored

Because the repository has two tracks, there are **two distinct ChromaDB storage pipelines** in the codebase:

```mermaid
flowchart TD
    subgraph TrackA["Track A: Telegram Ingestion Pipeline (TelegramIngestionPipeline)"]
        T1["SQLite StateManager\n(./db/sql/ingestor_state.db)\nCheck last_timestamp"] --> T2["TelegramIngestor (Telethon)\nFetch DMs only (is_user)\nFull or incremental since last_timestamp"]
        T2 --> T3["TelegramPreprocessor\n1. Sort chronologically\n2. Group per chat (15-min window)\n3. Split into chunks (max 10 msgs, 1 msg overlap)\n4. Format 'Sender: text' + sanitize metadata"]
        T3 --> T4["SentenceTransformerEmbedder\nall-MiniLM-L6-v2 -> 384-d float vectors"]
        T4 --> T5["ChromaDBStore\n./db/vector/chroma_db\nCollection: 'telegram_messages'\nStores pre-computed embeddings + text + metadata"]
        T5 --> T6["Update SQLite StateManager\nwith latest batch timestamp"]
    end

    subgraph TrackB["Track B: Document / Web / GDrive Pipeline"]
        B1["Local Files / FastAPI /upload / GoogleDriveAdapter"] --> B2["TextPreprocessor or scraper.py\nExtract .txt/.pdf/.docx + clean text"]
        B2 --> B3["VectorStore (./chroma/, collection: 'documents', cosine)\nOR VectorStoreAdapter (./db/vector/chroma_db)"]
        B3 --> B4["ChromaDB Built-in ONNX Embedder\nAuto-embeds raw document text (384-d) & indexes in HNSW"]
    end
```

### 5.1 Track A — Telegram Storage Pipeline (`TelegramIngestionPipeline`)

1. **Incremental State Check (`StateManager`)**:
   - Opens a thread-local SQLite connection to `./db/sql/ingestor_state.db` (`ingestor_state` table: `ingestor_id`, `last_timestamp`, `additional_metadata`).
   - If `last_timestamp == 0`, calls `TelegramIngestor.fetch_full_data()`; otherwise calls `fetch_new_data(since=last_datetime)`.
2. **Data Extraction (`TelegramIngestor`)**:
   - Connects via `TelegramClient(StringSession(...), api_id, api_hash)`.
   - Calls `get_dialogs(limit=100)` and filters strictly for `dialog.is_user` (1-on-1 direct messages; groups and channels are ignored).
   - Fetches up to `limit=100` messages per conversation, skipping messages without text, and sleeps `request_delay` (`0.5s`) between requests.
3. **Batching & Time-Window Chunking (`TelegramPreprocessor`)**:
   - `TelegramIngestionPipeline` processes fetched messages in batches of `batch_size: 100`.
   - `_group_messages_by_time()` sorts messages by ISO `date` and groups messages per `conversation_id` into contiguous windows where consecutive messages are at most `time_window_minutes: 15` apart.
   - `_create_chunks()` splits any window exceeding `max_messages_per_chunk: 10` into sub-chunks. Because `include_overlap: true`, each subsequent chunk prepends 1 overlapping message (`message_group[i-1]`) from the previous chunk. *(Note: `chunk_size: 512` is read from `config.yaml`, though chunking currently operates by message count rather than character/token length.)*
   - `_format_conversation()` turns each chunk into a dialogue block (`Sender: text`, with consecutive messages by the same sender indented by two spaces).
   - `_create_metadata()` attaches `source`, `source_id`, `chat_id`, `chat_name`, `timestamp_start`, `timestamp_end`, `date_start`, `date_end`, `message_ids`, `message_count`, `is_chunked`, and `participants`, then `_sanitize_metadata()` flattens lists/sets to comma-separated strings, dicts to JSON strings, and `None` to `""` to satisfy ChromaDB scalar metadata constraints.
4. **Vector Embedding (`SentenceTransformerEmbedder`)**:
   - Loads `all-MiniLM-L6-v2` on `cuda` (if available) or `cpu`.
   - Calls `embed(text)` → `self._model.encode(text, convert_to_numpy=True).tolist()` producing a **384-dimensional** float vector.
5. **ChromaDB Persistence (`ChromaDBStore`)**:
   - Reads `vector_stores.chroma` from `config.yaml`: `persist_directory: ./db/vector/chroma_db`, `collection_name: telegram_messages`.
   - Instantiates `chromadb.PersistentClient(path=persist_directory)` and gets/creates the collection **without** a ChromaDB embedding function (because embeddings are pre-computed).
   - Calls `self._collection.add(embeddings=vectors, documents=texts, metadatas=metadatas, ids=ids)` using newly generated UUIDv4 IDs.
   - ChromaDB persists metadata/documents in SQLite (`chroma.sqlite3`) and vector embeddings in an HNSW index on disk.
6. **Checkpoint Commit**:
   - Updates `StateManager` with the maximum message timestamp in each batch and final `chats_processed` / `total_messages_processed`.

### 5.2 Track B — Document & Web Storage Pipeline (`VectorStore` & `VectorStoreAdapter`)

- **`ici/core/vector_store.py` (`VectorStore`)** — used by `ici/web/app.py`, `DocumentProcessor`, `test_rag.py`, and `test_google_drive_integration.py`:
  - Initializes `chromadb.Client(Settings(allow_reset=True, is_persistent=True))`, which persists to `./chroma/` by default (the active `chroma/` folder in this workspace contains 10 embeddings in collection `documents`).
  - Creates/opens collection `"documents"` with `metadata={"hnsw:space": "cosine"}`.
  - Extracts text from `.txt` (with `chardet` encoding detection), `.pdf` (`PyPDF2`), or `.docx` (`python-docx`) via `TextPreprocessor.process_file()` (lowercased, stripped of special characters except `.,!?-`, whitespace-normalized, stopwords/lemmatization disabled).
  - Calls `collection.add(documents=[text], metadatas=[{"source": ...}], ids=[str(hash(text))])` **without** pre-computed vectors—ChromaDB automatically embeds the text with its built-in ONNX `all-MiniLM-L6-v2` model (384 dimensions).
  - *Note*: `TextPreprocessor` implements `split_into_chunks(chunk_size=1000, overlap=100)`, but `process_file()` passes `chunk_size=None`, so uploaded documents are stored as single whole-document entries unless chunked manually.
- **`ici/adapters/vector_store.py` (`VectorStoreAdapter`)** — used by `ici/utils/file_utils.py`, `test_ingestion.py`, and `test_enhanced_ingestion.py`:
  - Uses `ici/core/scraper.py` (`TextFileScraper`, `PDFScraper`, `DocxScraper` — which also extracts `.docx` tables) to produce `(content, DocumentMetadata)`.
  - Persists to `config.yaml`'s `vector_stores.chroma.persist_directory` (`./db/vector/chroma_db`) and `collection_name` (`telegram_messages`) when `use_persistent=True`.
  - Computes `ids=[str(hash(content + metadata.file_path))]` and also relies on ChromaDB's default embedding function.

---

## 6. How Retrieval Works

### 6.1 Track A — `TelegramOrchestrator._search_documents`

1. **Query Reception & Validation**:
   - `command_line_controller()` calls `orchestrator.process_query(source="cli", user_id="admin", query=user_input, additional_info={"session_id": "cli-session"})`.
   - `DefaultUserIDGenerator` standardizes the user ID (`cli:admin`).
   - `JSONChatHistoryManager` ensures an active chat exists and appends the user's message.
   - `RuleBasedValidator` verifies `context.get("source") == "cli"`. (Queries from non-`"cli"` sources are rejected with `error_messages.validation_failed`.)
2. **Query Vectorization**:
   - Calls `query_vector, _ = await self._embedder.embed(query)` using `all-MiniLM-L6-v2` to produce a 384-d vector.
3. **HNSW Similarity Search (`ChromaDBStore.search`)**:
   - Over-fetches `num_results = top_k * 2` (`5 * 2 = 10` per `config.yaml`) via:
     ```python
     self._collection.query(
         query_embeddings=[query_vector],
         n_results=num_results,
         where=filters  # currently None
     )
     ```
   - Returns dicts with `{"text": ..., "metadata": ..., "score": results["distances"][0][i]}`.
4. **Threshold Filtering & Top-K Truncation**:
   - If `similarity_threshold > 0` (`0.7` in `config.yaml`), filters `doc.get('score', 0) >= self._similarity_threshold` and slices `[:top_k]` (`5`).
   - **Codebase Quirk to Note**: `ChromaDBStore` places ChromaDB's raw L2 `distance` (where *smaller* = closer match) into the `'score'` field, whereas `TelegramOrchestrator` filters with `score >= 0.7` (expecting higher-is-better similarity). Consequently, very close matches with `distance < 0.7` can be filtered out when `similarity_threshold` is `0.7`.

### 6.2 Track B — `VectorStore.search` & `VectorStoreAdapter.search_similar`

- **`VectorStore.search(query, top_k=3)`** (used by `RAGEngine` and `/search` with `top_k=5`):
  - Passes raw text directly to ChromaDB: `self.collection.query(query_texts=[query], n_results=top_k)`.
  - ChromaDB embeds the query with its default ONNX `all-MiniLM-L6-v2` model and computes **cosine distance** against the HNSW index (`hnsw:space: cosine`).
  - Converts each distance into similarity via `similarity = 1 - distance` and returns `[{'content': doc, 'metadata': metadata, 'similarity': 1 - distance}, ...]`.
- **`VectorStoreAdapter.search_similar(query, n_results=5)`**:
  - Calls `self.collection.query(query_texts=[query], n_results=n_results, include=["metadatas", "documents", "distances"])` and returns flattened `documents`, `metadatas`, and `distances` lists.

---

## 7. How Similar Chunks Are Sent With the Query to the LLM

```mermaid
sequenceDiagram
    participant U as User (CLI / Web)
    participant O as Orchestrator / RAGEngine
    participant V as ChromaDB (VectorStore)
    participant P as PromptBuilder / Formatter
    participant L as LLM (OpenRouter / OpenAI / Ollama)

    U->>O: Submit query
    O->>V: Similarity search (query vector / text, top_k)
    V-->>O: Top-K relevant chunks + metadata
    O->>P: Combine chunks (+ chat history in Track A) + query
    P-->>O: Formatted prompt / chat messages
    O->>L: Send prompt/messages + generation options (temp, max_tokens, top_p)
    L-->>O: Generated answer
    O-->>U: Return response (+ sources in Track B)
```

### 7.1 Track A — `TelegramOrchestrator` → `BasicPromptBuilder` → `LangchainGenerator` / `OpenAIGenerator`

1. **Fetch & Format Chat History**:
   - Retrieves up to `default_message_limit` (`20`) messages from `JSONChatHistoryManager.get_messages(chat_id)`. *(Note: the current user query was already appended prior to retrieval, so it appears in `chat_messages`.)*
   - `_format_chat_history()` skips `SYSTEM` messages and formats remaining turns as:
     ```text
     USER: <message>

     ASSISTANT: <message>
     ```
2. **Format Retrieved Chunks**:
   - `_format_documents()` extracts `"text"` (or `"content"`) from each retrieved chunk and joins them with `"\n\n"`.
3. **Merge Chat History & Document Context (`_build_chat_prompt`)**:
   - Combines both into a single `combined_context` string:
     ```text
     Chat history:
     {chat_context}

     Relevant information:
     {doc_context}
     ```
     *(Or only the non-empty section if one is empty.)*
4. **Apply Prompt Template (`BasicPromptBuilder.build_prompt`)**:
   - Passes `[{"text": combined_context}]` and `query` to `BasicPromptBuilder`, which interpolates `config.yaml`'s `prompt_builder.template`:
     ```text
     Context:
     {context}

     Question: {question}

     Your response should be conversational and helpful. Remember to continue from any previous conversation if relevant.
     ```
   - *(Note: `BasicPromptBuilder` falls back to `fallback_template` (`"Answer based on general knowledge: {question}"`) if `documents` is empty, though `_build_chat_prompt` always wraps `combined_context` in a 1-element list `[{"text": combined_context}]`. `max_context_length` truncation is supported in `BasicPromptBuilder` but not passed by `TelegramOrchestrator`.)*
5. **Send to LLM (`Generator.generate`)**:
   - `TelegramOrchestrator._generate_response` passes the rendered prompt string and `orchestrator.generation_options` (`max_tokens: 1024`, `temperature: 0.7`) to `self._generator.generate(prompt, generation_options)`.
   - **`LangchainGenerator`** (active via `generator.type: langchain` in `config.yaml`):
     - Wraps the prompt in LangChain's `PromptTemplate`:
       ```text
       System: You are a helpful assistant.

       Human: {prompt}

       Assistant:
       ```
     - Invokes `chain.ainvoke({"prompt": prompt})` asynchronously against OpenRouter (`https://openrouter.ai/api/v1`, model `deepseek/deepseek-chat-v3-0324:free`) via `ChatOpenAI`, retrying up to `max_retries: 3` times with exponential backoff (`1s`, `2s`, `4s`).
     - *(Note: When `generation_options` is passed, `openai`/`ollama` create a temporary stateless `LLMChain` without `ConversationBufferMemory`, whereas the `openrouter` branch reassigns `self._llm` and falls through to `self._chain`, which includes `ConversationBufferMemory(k=5)`.)*
   - **`OpenAIGenerator`** (alternative via `generator.type: openai`):
     - Sends `messages=[{"role": "user", "content": prompt}]` to `AsyncOpenAI.chat.completions.create(...)` with `timeout=30` and exponential backoff retries on `RateLimitError`, `APITimeoutError`, and `5xx` `APIError`.
6. **Persist & Return**:
   - Stores the assistant response in `JSONChatHistoryManager`, auto-generates a chat title (first 50 chars of first user message) on the first turn, and prints/returns the answer.

### 7.2 Track B — `RAGEngine.get_answer` (`ici/core/rag_engine.py`)

1. **Retrieve Top-K Chunks**:
   - Calls `docs = self.vector_store.search(question, top_k=3)`.
   - If `docs` is empty, returns immediately without calling the LLM:
     `"I don't have any documents to answer your question. Please upload some documents first."`
2. **Format Context with Source Attribution**:
   - Concatenates each retrieved chunk alongside its `source` filename metadata:
     ```python
     context = "\n\n".join([
         f"Document: {doc['metadata']['source']}\n{doc['content']}"
         for doc in docs
     ])
     ```
3. **Construct Chat Completions Payload & Call OpenRouter**:
   - Builds a strict grounded RAG `messages` array:
     - **`system`**: Instructs the model to answer accurately based *only* on the provided context, be clear and well-structured, include relevant quotes/references, and state when the context lacks enough information.
     - **`user`**: `f"Context:\n{context}\n\nQuestion: {question}"`.
   - Sends an HTTP `POST` (`timeout=30`) to `https://openrouter.ai/api/v1/chat/completions` with:
     - `Authorization: Bearer {self.api_key}` (`GENERATOR_API_KEY`)
     - `HTTP-Referer: http://localhost:8000`
     - JSON body: `model: "mistralai/mistral-7b-instruct"`, `messages`, `max_tokens: 1024`, `temperature: 0.7`, `top_p: 0.7`.
4. **Return Structured Result**:
   - Extracts `choices[0].message.content.strip()` and returns:
     ```python
     {
         "answer": answer,
         "sources": [doc["metadata"]["source"] for doc in docs],
         "relevant_docs": docs
     }
     ```
   - In `ici/web/app.py` (`POST /ask`), this JSON is returned to the browser frontend, which renders the assistant message and source filenames below it.

---

## 8. Notable Implementation Gaps & Quirks Observed

1. **Distance vs. Similarity Threshold Mismatch**: `ChromaDBStore.search` returns raw ChromaDB `distances` under the `"score"` key, while `TelegramOrchestrator._search_documents` filters with `doc.get('score', 0) >= self._similarity_threshold` (`0.7`).
2. **Config Key Lookup in `SentenceTransformerEmbedder`**: `SentenceTransformerEmbedder.initialize()` calls `get_component_config("embedder", ...)` (singular), whereas `config.yaml` defines `embedders.sentence_transformer` (plural), so it silently falls back to the hardcoded `"all-MiniLM-L6-v2"` default and auto-detects `cuda`/`cpu`.
3. **Anthropic Config Gap**: `README.md` and `LangchainGenerator._get_credentials()` support `provider: anthropic`, and `langchain-anthropic` is in `requirements.txt`, but `LangchainGenerator.initialize()`, `generate()`, `set_model()`, and `set_default_options()` do not have `elif self._provider == "anthropic":` blocks.
4. **Whole-File Storage in Track B**: `TextPreprocessor.split_into_chunks()` is implemented in `ici/utils/text_processor.py`, but `TextPreprocessor.process_file()` sets `chunk_size=None`, storing each uploaded file as one whole document in ChromaDB.
5. **Dual ChromaDB Directories**: Track A (and `VectorStoreAdapter`) uses `./db/vector/chroma_db` (`telegram_messages` collection), whereas Track B's `VectorStore` uses `./chroma/` (`documents` collection).
6. **Hardcoded Paths in Chat/User Adapters**: `JSONChatHistoryManager` defaults to `./chats` and `DefaultUserIDGenerator` hardcodes `source_types` in `__init__` rather than reading `chat_history_manager.json` and `user_id_generator.default` from `config.yaml`.
