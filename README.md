# Study Abroad RAG Assistant

Search English and Traditional Chinese Markdown and return the original source
passages. Run it in a browser, from a terminal, or as a local MCP tool for an AI client.

**[Try the browser demo](https://gal111111.github.io/study-abroad-rag-assistant/)** ·
**[Connect an MCP client](docs/mcp.md)** · **[Download the offline demo](https://github.com/gal111111/study-abroad-rag-assistant/releases/latest)**

## Highlights

- RAG pipeline with document loading, chunking, English and Traditional Chinese lexical retrieval, and grounded answers
- Local MCP v2 tool for retrieving passages with their filenames and section titles
- FastAPI service with `/ask`, `/search`, and `/health` endpoints
- Streamlit demo UI for interactive question answering
- CLI for batch testing and quick local usage
- Optional OpenAI-compatible LLM call when `OPENAI_API_KEY` is configured
- Deterministic fallback answer generator when no API key is available
- Retrieval evaluation set for measuring source hit rate
- Sample study-abroad knowledge base included
- Unit tests, Dockerfile, GitHub Actions CI, and clear project structure

## Demo Questions

The browser demo uses the bundled knowledge base and reruns the same TF-IDF
retrieval entirely on the device. It displays matching excerpts and which
document they came from. For an offline copy, build it from this checkout and
open the resulting `dist/index.html` in a browser:

```bash
python -m scripts.build_browser_demo
```

Run the setup under [Quick Start](#quick-start) once to install the build dependencies.

To build a portable copy from your own Markdown folder:

```bash
python -m scripts.build_browser_demo --knowledge-base ./my-markdown --output ./my-search.html
```

The HTML contains the source passages in full. Keep exports from private documents
local and share copies only with people who can read the original files.

Try these after starting the app:

- What documents are usually required for a UK master's application?
- 香港碩士申請要準備甚麼文件？
- How should a student choose between Hong Kong and the UK?
- What should consultants check before recommending a school list?
- How does the service pipeline handle follow-up after consultation?

## Architecture

```mermaid
flowchart LR
    A["Knowledge files"] --> B["Document loader"]
    B --> C["Text chunker"]
    C --> D["TF-IDF vector index"]
    E["User question"] --> F["Retriever"]
    D --> F
    F --> G["Prompt builder"]
    G --> H{"LLM key available?"}
    H -->|Yes| I["OpenAI-compatible chat API"]
    H -->|No| J["Deterministic fallback answer"]
    I --> K["Grounded answer + citations"]
    J --> K
```

## Project Structure

```text
study-abroad-rag-assistant/
├── app/
│   ├── api.py              # FastAPI application
│   ├── chunking.py         # Text chunking utilities
│   ├── config.py           # Runtime settings
│   ├── ingest.py           # Knowledge base loader
│   ├── llm.py              # Optional LLM client + fallback generator
│   ├── rag.py              # Main RAG service orchestration
│   ├── retrieval.py        # TF-IDF vector retrieval
│   ├── schemas.py          # Pydantic models
│   ├── cli.py              # Command-line interface
│   └── streamlit_app.py    # Demo UI
├── app/demo/               # Sample knowledge and retrieval cases
├── tests/                  # Unit tests
├── docs/                   # Extra notes and screenshots
├── Makefile
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Quick Start

### 1. Create environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,ui]"
```

Or use Make:

```bash
make install
make test
make eval
```

### 2. Ask from CLI

```bash
python -m app.cli ask "What documents are required for a UK master's application?"
```

Batch demo questions:

```bash
python -m app.cli batch scripts/demo_questions.txt --no-llm
```

### 3. Run API

```bash
uvicorn app.api:app --reload
```

Then open:

- API docs: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>
- Architecture notes: [docs/architecture.md](docs/architecture.md)
- Evaluation notes: [docs/evaluation.md](docs/evaluation.md)

Example request:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"How should I prepare for a Hong Kong master application?","top_k":4}'
```

### 4. Run Streamlit UI

```bash
streamlit run app/streamlit_app.py
```

## Retrieval Evaluation

The assistant returns an empty source list and skips the optional LLM call when no
knowledge base passage has a positive lexical match. A positive score signals
word overlap, so verify the underlying source before acting on time-sensitive guidance.

The repository includes a small evaluation set in `app/demo/retrieval_cases.json`.
It checks whether the expected source appears in the top retrieved chunks.

```bash
python -m app.cli eval
```

Example output:

```text
Retrieval evaluation
Cases: 5
Hits: 5
Hit rate: 1.000
```

## Optional LLM Integration

The project works without an API key. If `OPENAI_API_KEY` is present, the answer
generator will call an OpenAI-compatible chat completion endpoint.

```bash
cp .env.example .env
```

Then fill in the optional key locally. Optional endpoint override:

```bash
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

No secret is required for tests or local demo mode.

## Docker

```bash
docker build -t study-abroad-rag-assistant .
docker run -p 8000:8000 study-abroad-rag-assistant
```

## Testing

```bash
pytest
ruff check .
python -m app.cli eval
```

## Why This Project Matters

Many education consulting workflows depend on scattered internal documents:
admission requirements, country comparison notes, service process checklists,
visa reminders, and follow-up scripts. This project demonstrates how a small AI
application can turn those materials into a usable assistant while keeping
answers grounded in retrieved sources.

## Tech Stack

- Python, FastAPI, Pydantic
- scikit-learn TF-IDF retrieval
- Streamlit demo UI
- Optional OpenAI-compatible LLM integration
- Pytest, Ruff, Docker, GitHub Actions

## Portfolio Value

This project is framed for AI application developer, backend developer, and
education-technology roles. It demonstrates API design, retrieval pipelines,
source-grounded generation, local-first development without mandatory secrets,
and CI-backed engineering hygiene.

## Roadmap

- Add persistent vector store support
- Add PDF/DOCX ingestion
- Add evaluation set for retrieval quality
- Add user feedback logging
- Add multilingual answer mode for English, Cantonese, and Mandarin

## License

MIT
