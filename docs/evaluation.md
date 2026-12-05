# Evaluation

The evaluation command checks retrieval quality before generation. Each case in
`app/demo/retrieval_cases.json` defines:

- `question`: user-style question
- `expected_source`: knowledge section that should appear in top results
- `expected_terms`: important terms that should be present in retrieved context

Run:

```bash
python -m app.cli eval
```

Current sample result:

```text
Cases: 5
Hits: 5
Hit rate: 1.000
Average matched terms: 3.000
```

This keeps the demo honest: answer fluency is not enough if the right source is
not retrieved first.
