<!-- TEMPLATE: topics article (one pack of a word field: about 20 nouns and
     verbs that come up together, such as die Familie, heiraten, besuchen,
     taught by association. The verb packs teach the verbs' forms.)
     Decision: docs/adr/0004-topics-category-and-vocabulary-series.md
     The title names the field, never a scene: "Family", "Food and drink 1".
     A scene title such as "At the beach" belongs to a Situation page,
     which sits in the same topics group (situations-article.md).
     A pack holds about 20 words, every table together: outside 15 to 25
     is a warning. When the level's words run out, fill it with the most
     frequent words of the field beyond the level's word list.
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
<!-- No lead: the title says what the pack is, so the page goes straight
     from the title to The words, with nothing between them. -->

## The words

### Nouns

| Singular | Plural |
|---|---|
| {stack}`{{noun with its article}} \| {{translation}}` | {stack}`{{plural with its article}} \| {{translation}}` |

### Verbs

| Infinitiv | Perfekt | Präteritum |
|---|---|---|
| {stack}`{{verb}} \| {{translation}}` | {{Perfekt}} | {{Präteritum}} |

### Adjectives

| Adjective | Example |
|---|---|
| {stack}`{{adjective}} \| {{translation}}` | {{Short sentence with the adjective marked: Heute ist es {adj}`warm`.}} |
<!-- The words holds Nouns, Verbs and Adjectives, in that order, one table
     under each, then the track. Nouns is required. A field with only
     nouns may leave out Verbs. Give Adjectives only where the field needs
     them (colours, weather, signs such as geöffnet, besetzt) and delete it
     otherwise. Nouns: both cells in
     the language taught with the translation stacked under it (die Familie
     "the family", die Familien "the families"). A form that does not exist
     leaves its cell empty (die Eltern has no everyday singular). Verbs: the
     word stacked on its translation, then its forms with no translation;
     no Präsens column, since the verb packs teach the present. Adjectives:
     the adjective stacked on its translation, then a short full sentence
     with the adjective marked by its role. Headers are plain. No Notes
     column. -->

:::{audio-examples}
:track: {{level_lc}}/topics/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}
:display: inline

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- The track, last under The words, straight after the last table. It
     always sets :display: inline, so its lines stand on the page. Never
     a "Hear it in practice" heading: the app labels the track. It runs 50
     lines or more, about three minutes (the published cut is shorter), and
     its sentences combine the field's words: Jeden Sommer besuche ich meine Eltern. Every word of the
     pack appears. Under 20 lines is a warning. The page has no other
     section: no Summary, no Key points. The block writes the track this page
     names (see templates/audio-examples-block.md). -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
