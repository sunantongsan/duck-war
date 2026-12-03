// Character-gram TF-IDF works with Thai script without requiring a network tokenizer.
function grams(value) {
  const normalized = value.normalize('NFC').toLowerCase().trim();
  const features = new Set();
  for (const token of normalized.split(/[^a-z\u0e01-\u0e4e]+/u).filter(Boolean)) {
    features.add('word:' + token);
    for (let pos = 0; pos + 3 <= token.length; pos++) features.add(token.slice(pos, pos + 3));
  }
  return features;
}
function trainFinder(corpus, lang) {
  const documents = corpus.map(story => grams([story[lang].title, story[lang].theme, story[lang].hint, ...story[lang].cues].join(' ')));
  const frequencies = new Map();
  for (const doc of documents) for (const f of doc) frequencies.set(f, (frequencies.get(f) || 0) + 1);
  return query => {
    const features = [...grams(query)];
    const weight = f => 1 + Math.log((1 + corpus.length) / (1 + (frequencies.get(f) || 0)));
    const total = features.reduce((sum, f) => sum + weight(f), 0);
    return documents.map((doc,i) => {
      const overlap = features.filter(f => doc.has(f));
      return { story:corpus[i], score:total ? overlap.reduce((s,f) => s + weight(f),0) / total : 0,
        exact:overlap.some(f => f.startsWith('word:')), hits:overlap.length };
    }).filter(m => m.score >= 0.13 && (m.exact || m.hits >= 3)).sort((a,b) => b.score - a.score);
  };
}
function passagePlan(story, lang, short) {
  return short ? story.short.slice() : story[lang].lines.map((_, i) => i);
}
if (typeof module !== 'undefined') module.exports = { trainFinder, passagePlan };
