# Portfolio Notes

This project demonstrates practical AI application development:

- Converts business documents into a searchable knowledge base
- Separates retrieval, prompting, API, and UI layers
- Runs without paid APIs through deterministic fallback mode
- Supports optional OpenAI-compatible chat completion calls
- Includes tests, retrieval evaluation, Docker, and CI to show engineering discipline
- Maps well to education technology, consulting operations, and internal AI tooling roles

Suggested resume bullet:

> Built a source-grounded RAG assistant for study-abroad consulting using
> FastAPI, TF-IDF retrieval, optional LLM generation, and Streamlit UI; added
> retrieval evaluation, tests, Docker packaging, and GitHub Actions CI.

Interview talking points:

- Why retrieval quality should be measured separately from generation quality.
- How deterministic fallback mode makes demos and CI stable without exposing API keys.
- How the same service layer supports API, CLI, and UI entry points.
- How the project could be extended to private document ingestion with access control.
