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
     FRONT MATTER: 'related:' lists page paths without .md, from the root with
     a leading / or relative to this folder. The build draws them as the last
     section, grouped by kind: write no '## Related articles' section. Only
     pages the reader would not reach by the next-page link, and no other
     article of this subcategory. 'skills:' names one or two skill ids of the
     level page. 'tags:' comes from track-tags.yml. Leave a key out when the
     repository does not use it yet.
-->
---
related: ["{{/level/category/page: a page to read next, without .md}}"]
skills: ["{{skill-id: an id from the level page's skills, one or two}}"]
tags: ["{{tag: from track-tags.yml}}"]
myst:
  html_meta:
    description: "{{SEARCH_SNIPPET_160_CHARS_OR_FEWER}}"
    keywords: "{{language}}, {{level_lc}}, vocabulary, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---

# {{FIELD: e.g. "Family"}} {{PACK_NUMBER: as in the file name}}

{{LEAD: one or two sentences, 20 to 50 words: the field, using the main
phrasing from keywords at least once.}}

{{EXPLANATION: 40 to 120 words: what the words have in common and where they
come up together. Write every technical term in it as {term}`term`.}}

## The words

| Word | Notes |
|---|---|
| {stack}`{{word}} \| {{translation}}` | {{for a noun its gender and plural, for any other word its use}} |
<!-- One table of exactly 10 words, the words that come up together next to
     each other. Two columns: the stack role shows the translation beneath
     the word. -->

## {{OTHER_SECTION_HEADING_ENGLISH: e.g. "Words that look alike"}}

{{OPTIONAL: zero to two sections of this kind.}}

## Hear it in practice

:::{audio-examples}
:track: {{level_lc}}/topics/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- REQUIRED only when no body section ends in a track: every word of the
     pack appears in a sentence. A track may instead close the section it
     practises. The block writes the track this page names (see
     templates/audio-examples-block.md). -->

## Summary

{{What the field comes to, in a sentence or two.}}
