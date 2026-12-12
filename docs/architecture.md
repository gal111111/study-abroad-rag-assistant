# Architecture

This project is intentionally small enough to read in one sitting, but it keeps
the same boundaries used in production AI applications.

## Runtime Flow

1. `app.ingest` loads Markdown files and opt-in PDFs from `KNOWLEDGE_BASE_PATH`.
2. `app.chunking` splits long sections or individual PDF pages into stable overlapping chunks.
3. `app.retrieval` builds word and Han bigram TF-IDF indexes. Each bigram
   uses the maximum frequency across the original and OpenCC's hk2s and s2hk variants.
   The browser reads the same document vectors. The source stays in its original script.
4. `app.rag` orchestrates retrieval and answer generation.
5. `app.llm` calls an OpenAI-compatible API when configured, otherwise returns
   a deterministic source-grounded answer.
6. `app.api`, `app.cli`, and `app.streamlit_app` expose the same service through
   API, command line, and demo UI surfaces.

## Design Choices

- TF-IDF is used instead of a vector database so the demo runs locally without
  paid services.
- The optional LLM integration is isolated from retrieval, so tests can run
  without secrets.
- Source chunks are returned with every answer to make the system auditable.
- Evaluation cases live in `app/demo/retrieval_cases.json` to make retrieval quality
  visible in CI.

## Production Extensions

- Replace TF-IDF with embeddings plus a vector store.
- Add DOCX ingestion for consulting documents.
- Store chat logs and user feedback for retrieval quality monitoring.
- Add role-based access control before connecting private student records.
- Add multilingual response control for English, Cantonese, and Mandarin.
