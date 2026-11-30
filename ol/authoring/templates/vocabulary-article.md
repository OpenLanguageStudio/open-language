<!-- TEMPLATE: vocabulary article (one pack of a series: words that share one
     rule of the language, such as regular verbs or dative prepositions)
     Decision: docs/adr/0004-topics-category-and-vocabulary-series.md
     A pack holds exactly 10 words, in frequency order, and a series runs on
     across levels: the A2 pack continues where A1 stops. When the level's
     words run out, fill the pack with the most frequent words beyond the
     level's word list that follow the rule. A word may be in many series,
     never twice in one. A closed set (a set of prepositions) holds the whole
     set and its title gives no ranks: "Dative prepositions".
     FILE NAME: English kebab-case, the series and the pack number, never the
     ranks: regular-verbs-1, regular-verbs-2.
     VERB PACKS teach the whole verb: each verb's lines give present forms and
     the past, so the track runs about three lines a verb.
     The shape and every limit are in docs/reference/page-standard.md.
     Replace {{PLACEHOLDERS}}; DELETE every template comment.
     LABEL: the line above the H1 is the page's label, its path with hyphens:
     a1/grammar/cases/dativ.md is (a1-grammar-cases-dativ)=. It never changes.
     Every link to a page names its label: [the dative](#a1-grammar-cases-dativ).
     RELATED ARTICLES: the last section lists by label the pages the reader
     would not reach by the next-page link, and no other article of this
     subcategory. FRONT MATTER: 'skills:' names one or two skill ids of the
     level page. 'tags:' comes from track-tags.yml. Leave a key out when the
     repository does not use it yet.
-->
---
skills: ["{{skill-id: an id from the level page's skills, one or two}}"]
tags: ["{{tag: from track-tags.yml}}"]
myst:
  html_meta:
    description: "{{SEARCH_SNIPPET_160_CHARS_OR_FEWER}}"
    keywords: "{{language}}, {{level_lc}}, vocabulary, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---

({{label}})=
# {{SERIES: e.g. "Regular verbs"}}: {{RANKS: "Top 10" for pack 1, "11 to 20" for pack 2}}

{{LEAD: one sentence, 8 to 30 words, saying what the pack is: the series
and its rule, using the main phrasing from keywords. Every pack of the series
repeats it, so keep it short: "The ten most common regular verbs: verbs that
keep the same vowel in every form of the present tense." No explanation
paragraph follows it.}}

## The words

| {{WORD_HEADER: e.g. "Infinitiv"}} | {{FORM_HEADER: e.g. "Präsens"}} | {{FORM_HEADER: e.g. "Präteritum"}} | {{FORM_HEADER: e.g. "Perfekt"}} |
|---|---|---|---|
| {stack}`{{word}} \| {{translation}}` | {{form}} | {{form}} | {{form}} |
<!-- One table of exactly 10 words, in frequency order. The first column holds
     the word with its translation beneath it, written with the stack role, and
     only the first column carries a translation. The other columns, up to
     three, hold the word's forms, each under a header: for verbs the textbook
     layout, Infinitiv | Präsens | Präteritum | Perfekt (nehmen | nimmt | nahm |
     hat genommen). A table may have fewer columns. No Notes column. -->

:::{audio-examples}
:track: {{level_lc}}/vocabulary/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- The track stands directly under the table, inside The words, and The words
     holds nothing else. Every word of the pack appears, and every line makes
     the learner hear the rule. A verb gets a present line or two and a past
     line. The page has no other section: no Summary, no Key points. The block
     writes the track this page names (see templates/audio-examples-block.md). -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
