<!-- TEMPLATE: topics article (one pack of a word field: mostly nouns that
     share a theme and come up together, such as plate, fork and knife)
     Decision: docs/adr/0004-topics-category-and-vocabulary-series.md
     The title names the field, never a scene: "Family 1", "Food and drink 1".
     A scene title such as "At the beach" belongs to a situation article.
     A pack holds exactly 10 words. When the level's words run out, fill it
     with the most frequent words of the field beyond the level's word list.
     Packs stand alone and are read in any order.
     FILE NAME: English kebab-case with the pack number: family-1, family-2.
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
# {{FIELD: e.g. "Family"}} {{PACK_NUMBER: as in the file name}}

{{LEAD: one sentence, 8 to 30 words, saying what the pack is: the field,
using the main phrasing from keywords. No opening paragraph follows it.}}

## The words

| {{WORD_HEADER: e.g. "Wort"}} | {{FORM_HEADER: e.g. "Plural"}} |
|---|---|
| {stack}`{{word}} \| {{translation}}` | {{form: for a noun its plural}} |
<!-- One table of exactly 10 words, the words that come up together next to
     each other. The first column holds the word, a noun with its article, and
     its translation beneath it, written with the stack role, and only the first
     column carries a translation. Up to three more columns hold the word's
     forms, each under a header. No Notes column. -->

:::{audio-examples}
:track: {{level_lc}}/topics/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- The track stands directly under the table, inside The words, and The words
     holds nothing else. Every word of the pack appears in a sentence. The page
     has no other section: no Summary, no Key points. The block writes the track
     this page names (see templates/audio-examples-block.md). -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
