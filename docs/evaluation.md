# Evaluation

The evaluation command checks retrieval quality before generation. Each case in
`app/demo/retrieval_cases.json` defines:

- `question`: user-style question
- `expected_source`: knowledge section expected in top results, or `null` for an unmatched query
- `expected_terms`: important terms that should be present in retrieved context

Run:

```bash
python -m app.cli eval --top-k 1 --require-all
```

Current sample result:

```text
Cases: 14
Hits: 14
Hit rate: 1.000
Average matched terms: 1.786
```

The sample covers English, both Chinese scripts and two unsupported queries.
Five short Simplified Chinese queries returned no matches on the v0.2.0 sample.
With OpenCC, all five rank the original Traditional Chinese passage first.
Run `python -m scripts.build_browser_demo` and `node scripts/check_browser_demo.mjs`
to check the same titles and expected terms in the offline index. This small
regression suite measures the bundled sample only. Separate generated PDFs in
`tests/test_pdf.py` check page numbers, repeated passages, skipped blank pages,
mixed folders, errors, browser export and the MCP transport.
