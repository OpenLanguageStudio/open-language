<!-- TEMPLATE: grammar article (reference style, no learning order)
     Gold exemplar: german/a1/grammar/articles/bestimmter-artikel.md
     The shape and every limit are in docs/reference/page-standard.md.
     Replace all {{PLACEHOLDERS}}; DELETE every template comment: no HTML
     comments may survive in the docs file (they leak into built HTML).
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
    keywords: "{{language}}, {{level_lc}}, grammar, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:title": "{{NATIVE_NAME}}: {{ENGLISH_TITLE}}"
    "property=og:description": "{{SAME_AS_DESCRIPTION}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---

({{label}})=
# {{ENGLISH_TITLE}}
<!-- English, sentence case, five words or fewer: "Definite articles".
     No level, no category, no number. NO blockquote subtitle. -->

{{LEAD: one or two sentences, 20 to 50 words: what the page covers in plain
words, using the main phrasing from keywords where it reads
naturally.}}

{{OPENING PARAGRAPH: 120 words or fewer: the one idea of the page in plain
language. Write every technical term in it as {term}`term`. Lead and opening
paragraph together aim for 180 words or fewer. One ol-examples box may follow
it, before the first H2.}}
<!-- Do not talk about the course or the page: no "you will learn", no "after
     this page", no "this article shows". Generic and instructional "you" is
     fine, and at A1 and A2 it is the default: "You use *dem* for a man or a
     thing", not "The speaker uses *dem* ..." (OL-W27). -->

:::{admonition} Prerequisites
:class: note
Before reading this article, make sure you are comfortable with:
- [{{Link text: the page's subject}}]({{#label}})
<!-- Every link has its own text: never [](...). A link to a
     page of another level is followed by that level as a badge:
     - [The passive](#b1-grammar-passiv) {level}`B1` -->
:::
<!-- CONDITIONAL: at most 3 links, true dependencies only. When in doubt, OMIT
     and use Related articles instead. -->

## {{FORM_SECTION: the question it answers, e.g. "The forms: *der*, *die*, *das*"}}
<!-- One to three H2s on how the structure is built, then one to three on when
     and why it is used, then an optional one on the structure learners confuse
     it with. Aim for five at most in all. Any section may take a subtitle in
     the language taught, straight under its heading:
     :::{subtitle} W-Fragen
     ::: A heading is 8 words or fewer, has no number
     and no closing punctuation, and puts words in the language taught in
     italics. Split one H2 with H3s only for parallel forms. -->

{{EXPLANATION: 1-3 sentences plain English; use a table for paradigms}}

| | Masculine | Feminine | Neuter | Plural |
|---|---|---|---|---|
| {{English row label}} | | | | |
<!-- A table of forms has at most 5 columns. Any other table has at most 3. -->

:::{ol-examples}
:presenters: {{presenter slug}}
{{Native sentence, roles/bold marking ONLY the teaching focus, e.g. Ich sehe {akk}`den` Turm.}}
: {{English translation}} {{(optional short note in parentheses)}}

{{Native sentence 2}}
: {{English translation 2}}
:::
<!-- At most 3 pairs per section. Definition list inside the ol-examples box, under its one
     :presenters: slug (the presenter who says every sentence in it):
     native = term, English = definition. No bullet lists for example pairs. -->

## {{USE_SECTION: e.g. "When to use *der*, *die*, *das*"}}

{{EXPLANATION}}

:::{note}
{{OPTIONAL: one nuance/contrast; prefer one admonition per section max (tip/note/warning)}}
:::

:::{admonition} Common mistakes
:class: caution

- *\*{{Wrong sentence}}* → {{Right sentence, the changed word in **bold**}}: {{one clause of reason, the word it explains linked}}.
:::
<!-- OPTIONAL: the mistakes actually made at this level, in the last body
     section or in the Summary. -->

:::{audio-examples}
:track: {{level_lc}}/grammar/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}

{{Native sentence 2}}
: {{English translation 2}}
:::
<!-- REQUIRED: at least one track in the body. A track closes the H2 or H3
     section it practises, as that section's last block. A track for the
     whole page closes the last body section, as here, just before Summary.
     Never write a "Hear it in practice" heading: the app labels every track.
     The block writes the track this page names (see
     templates/audio-examples-block.md): ordered plain-text pairs, best first,
     over-author ~12-18. -->

## Summary

:::{admonition} Key points
:class: note

- {{key point 1}}
- {{key point 2}}
- {{key point 3}}
:::

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
