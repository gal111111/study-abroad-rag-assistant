# Evaluation

The evaluation command checks retrieval quality before generation. Each case in
`app/demo/retrieval_cases.json` defines:

- `question`: user-style question
- `expected_source`: knowledge section expected in top results, or `null` for an unmatched query
- `expected_terms`: important terms that should be present in retrieved context

Run:

```bash
python -m app.cli eval --require-all
```

Current sample result:

```text
Cases: 8
Hits: 8
Hit rate: 1.000
Average matched terms: 2.375
```

The bundled cases cover English and Traditional Chinese source retrieval plus
one query that should return no sources.
