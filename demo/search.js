"use strict";

function tfidf(text, index, analyze) {
  const counts = new Map();
  for (const term of analyze(text)) {
    if (!Object.hasOwn(index.vocabulary, term)) continue;
    const id = index.vocabulary[term];
    counts.set(id, (counts.get(id) || 0) + 1);
  }
  let squares = 0;
  for (const [id, count] of counts) {
    const weighted = count * index.idf[id];
    counts.set(id, weighted);
    squares += weighted * weighted;
  }
  const norm = Math.sqrt(squares);
  return [...counts].map(([id, weight]) => [id, weight / norm]);
}

function similarities(query, index) {
  return index.vectors.map(row => query.reduce((sum, [id, weight]) => sum + weight * (row[id] || 0), 0));
}

function searchIndex(text, index, limit = 3) {
  const stop = new Set(index.stopWords);
  const words = query => {
    const tokens = (query.toLowerCase().match(/[\p{L}\p{N}_]{2,}/gu) || []).filter(token => !stop.has(token));
    return [...tokens, ...tokens.slice(1).map((next, i) => tokens[i] + " " + next)];
  };
  const han = query => (query.match(/[\u3400-\u4dbf\u4e00-\u9fff]+/g) || [])
    .flatMap(run => [...run].slice(1).map((next, i) => run[i] + next));
  const wordQuery = tfidf(text, index.words, words);
  let scores = similarities(wordQuery, index.words);
  const hanQuery = index.han ? tfidf(text, index.han, han) : [];
  if (hanQuery.length) {
    const hanScores = similarities(hanQuery, index.han);
    scores = wordQuery.length ? scores.map((score, i) => score * 0.25 + hanScores[i] * 0.75) : hanScores;
  }
  return index.sources
    .map((source, i) => ({ ...source, score: scores[i] }))
    .filter(source => source.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit);
}

if (typeof module !== "undefined") module.exports = { searchIndex };

if (typeof document !== "undefined") {
  const index = JSON.parse(document.querySelector("#index-data").textContent);
  const form = document.querySelector("#search-form");
  const input = document.querySelector("#question");
  const status = document.querySelector("#status");
  const results = document.querySelector("#results");

  function showResults(question) {
    results.replaceChildren();
    const sources = searchIndex(question, index);
    const chinese = /[\u3400-\u9fff]/.test(question);
    status.textContent = sources.length
      ? (chinese ? `找到 ${sources.length} 段相關來源` : `Found ${sources.length} matching passages`)
      : (chinese ? "示範知識庫沒有相關來源。" : "No matching passage in the sample knowledge base.");
    for (const [i, source] of sources.entries()) {
      const article = document.createElement("article");
      const title = document.createElement("h3");
      title.textContent = `[${i + 1}] ${source.title}`;
      const passage = document.createElement("p");
      passage.textContent = source.content;
      const meta = document.createElement("small");
      meta.textContent = `${source.source} · match ${source.score.toFixed(3)}`;
      article.append(title, passage, meta);
      results.append(article);
    }
  }

  form.addEventListener("submit", event => {
    event.preventDefault();
    if (input.value.trim()) showResults(input.value.trim());
  });
  for (const button of document.querySelectorAll("[data-question]")) {
    button.addEventListener("click", () => {
      input.value = button.dataset.question;
      showResults(input.value);
    });
  }
}
