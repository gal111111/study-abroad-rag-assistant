# API Examples

Start the server:

```bash
uvicorn app.api:app --reload
```

Ask a question:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What documents are required for a UK master application?",
    "top_k": 4,
    "use_llm": false
  }'
```

Search only:

```bash
curl "http://127.0.0.1:8000/search?query=Hong%20Kong%20application%20documents&top_k=3"
```

Health:

```bash
curl http://127.0.0.1:8000/health
```

Run retrieval evaluation:

```bash
python -m app.cli eval
```

Batch questions:

```bash
python -m app.cli batch scripts/demo_questions.txt --no-llm
```
