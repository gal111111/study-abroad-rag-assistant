import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { searchIndex } = require('../demo/search.js');
const html = readFileSync(new URL('../dist/index.html', import.meta.url), 'utf8');
const snapshot = JSON.parse(html.match(/<script type="application\/json" id="index-data">(.+?)<\/script>/s)[1]);
const cases = JSON.parse(readFileSync(new URL('../app/demo/retrieval_cases.json', import.meta.url), 'utf8'));
for (const test of cases) {
  const results = searchIndex(test.question, snapshot, 4);
  if (test.expected_source === null) assert.deepEqual(results, [], test.id);
  else {
    const first = results.at(0);
    assert.equal(first?.title, test.expected_source, test.id);
    for (const term of test.expected_terms ?? []) {
      assert.ok(first.content.toLowerCase().includes(term.toLowerCase()), test.id + ': ' + term);
    }
  }
}
console.log(`Passed ${cases.length} browser demo retrieval cases`);
