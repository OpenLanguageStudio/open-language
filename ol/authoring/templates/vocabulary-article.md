<!-- TEMPLATE: vocabulary article (one pack of a series: words that share one
     rule of the language, such as regular verbs or dative prepositions)
     Decision: docs/adr/0004-topics-category-and-vocabulary-series.md
     A pack holds 10 words, in frequency order, and a series runs on across
     levels: the A2 pack continues where A1 stops. When the level's words run
     out, fill the pack with the most frequent words beyond the level's word
     list that follow the rule. A word may be in many series, never twice in
     one. A closed set (a set of prepositions) holds the whole set, however
     many, and its title gives no ranks: "Accusative prepositions".
     FILE NAME: English kebab-case, the series and the pack number, never the
     ranks: regular-verbs-1, regular-verbs-2.
     VERB PACKS teach the whole verb, past included: the track runs about six
     lines a verb, so about 60 lines for 10 verbs.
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
<!-- No lead: the title says what the pack is, so the page goes straight
     from the title to The words, with nothing between them. -->

## The words

| {{WORD_HEADER: e.g. "Infinitiv"}} | {{FORM_HEADER: e.g. "Perfekt"}} | {{FORM_HEADER: e.g. "Präteritum"}} |
|---|---|---|
| {stack}`{{word}} \| {{translation}}` | {{form}} | {{form}} |
<!-- One table of 10 words, in frequency order, then the track, and
     nothing else in the section. A cell may end with a superscript digit
     (¹) explained by a short paragraph straight under the table that
     starts with the same digit. The first column holds the word with its translation beneath
     it, written with the stack role. Up to three more columns, each under a
     plain header with no translation in it:
     - VERBS: Infinitiv | Perfekt | Präteritum (machen | hat gemacht |
       machte), Perfekt first because spoken German uses it most. A series
       whose point shows in the present (irregular, separable verbs) puts
       Präsens after Infinitiv (nehmen | nimmt | hat genommen | nahm).
       Verb headers are the terms the grammar pages use; every other table's
       headers are in the reader's language.
     - PREPOSITIONS: Preposition | Example, the example a full sentence with
       the preposition marked by its role: Der Hund läuft {prep}`durch` den
       Garten.
     - ADJECTIVES: Adjective | Example, the example a short full sentence
       with the adjective marked by its role: Die Wohnung ist sehr
       {adj}`groß`.
     A column of words stacks a translation in every cell, a column of forms
     or examples in none. A cell is left empty where its form does not exist.
     No Notes column. -->

:::{audio-examples}
:track: {{level_lc}}/vocabulary/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}
:display: inline

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- The track, last under The words, straight after the table. It always
     sets :display: inline, so its lines stand on the page. Never a
     "Hear it in practice" heading: the app labels the track. It runs long
     on purpose, 40 to 60 lines or more (the published cut is shorter): a verb gets about six lines in
     pronoun order, ich, du, er/sie/es, a plural form, ihr, then the
     Perfekt; a preposition 40 to 50 lines in table order; an adjective about
     four lines, after the verb and before a noun. Every word of the pack
     appears and every line makes the rule heard. Under 20 lines is a
     warning. The page has no other section: no Summary, no Key points. The
     block writes the track this page names (see
     templates/audio-examples-block.md). -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
