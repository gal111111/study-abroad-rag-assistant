# Deployment Notes

## Local API

```bash
python -m venv .venv
source .venv/bin/activate
make install
make api
```

Open `http://127.0.0.1:8000/docs` for Swagger UI.

## Docker

```bash
docker build -t study-abroad-rag-assistant .
docker run -p 8000:8000 study-abroad-rag-assistant
```

## Environment Variables

The service runs without secrets. Optional LLM mode uses:

```bash
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1
KNOWLEDGE_BASE_PATH=app/demo/knowledge_base.md
```

Keep real API keys in `.env`; `.env` is ignored by git.

## Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected fields:

- `status`: service status
- `chunks`: loaded knowledge chunks
- `llm_configured`: whether an API key is configured
