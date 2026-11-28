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

# {{SERIES: e.g. "Regular verbs"}}: {{RANKS: "Top 10" for pack 1, "11 to 20" for pack 2}}

{{LEAD: one or two sentences, 20 to 50 words: the series and its rule, using
the main phrasing from keywords at least once.}}

{{EXPLANATION: 40 to 120 words: the rule these words share, and what the
track makes the learner hear. Write every technical term in it as
{term}`term`.}}

## The words

| Word | Notes |
|---|---|
| {stack}`{{word}} \| {{translation}}` | {{the forms the rule needs: for a verb its changed present form and its past}} |
<!-- One table of exactly 10 words, in frequency order. Two columns: the stack
     role shows the translation beneath the word. -->

## {{OTHER_SECTION_HEADING_ENGLISH: e.g. "Words that look alike"}}

{{OPTIONAL: zero to two sections of this kind.}}

## Hear it in practice

:::{audio-examples}
:track: {{level_lc}}/vocabulary/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- REQUIRED only when no body section ends in a track: every word of the
     pack appears, and every line makes the learner hear the rule. A verb
     gets a present line or two and a past line. A track may instead close
     the section it practises. The block writes the track this page names (see
     templates/audio-examples-block.md). -->

## Summary

{{The rule the pack drills, in a sentence or two.}}
