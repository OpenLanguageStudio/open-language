<!-- TEMPLATE: how-to article (a goal a learner meets in real situations)
     Gold exemplar: german/a1/how-to/shops-and-services/order-food-and-drink.md
     FILENAME MUST BE ENGLISH kebab-case (reusable across languages).
     The shape and every limit are in docs/reference/page-standard.md.
     Replace {{PLACEHOLDERS}}; DELETE every template comment: no HTML comments
     may survive in the docs file.
     LABEL: the line above the H1 is the page's label, its path with hyphens:
     a1/grammar/cases/dativ.md is (a1-grammar-cases-dativ)=. It never changes.
     Every link to a page names its label: [the dative](#a1-grammar-cases-dativ).
     RELATED ARTICLES: the last section lists by label the pages the reader
     would not reach by the next-page link, and no other article of this
     subcategory. FRONT MATTER: 'skills:' names one or two skill ids of the
     level page. 'tags:' comes from track-tags.yml. Leave a key out when the
     repository does not use it yet.
     'target-title:' is the goal in the language taught, one line. The build
     draws it with the H1 (under it, or above it as the eyebrow), so no sentence names the goal in the
     language taught ("German calls it ..."). A how-to article without it is
     warned about.
-->
---
target-title: "{{NATIVE_TITLE: the goal in the language taught}}"
skills: ["{{skill-id: an id from the level page's skills, one or two}}"]
tags: ["{{tag: from track-tags.yml}}"]
myst:
  html_meta:
    description: "{{SEARCH_SNIPPET_160_CHARS_OR_FEWER}}"
    keywords: "{{language}}, {{level_lc}}, how to, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:title": "{{ENGLISH_TITLE}}"
    "property=og:description": "{{SAME_AS_DESCRIPTION}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---

({{label}})=
# {{ENGLISH_TITLE}}
<!-- English, sentence case, five words or fewer. No level, no category, no
     number. The title finishes the phrase "How to ...", so it opens on a verb
     in its base form: "Order food and drink", "Introduce yourself", never
     "Ordering food and drink". -->

{{LEAD: one or two sentences, 20 to 50 words: what the page covers in plain
words, using the main phrasing from keywords where it reads
naturally. Open on the situation or an example, not "To <do something> in
{{language}}, ..." or "<Doing something> in {{language}} takes ..." (OL-W44).}}

{{OPTIONAL OPENING PARAGRAPH: 120 words or fewer: the one idea that organises the
page, such as "formal or informal decides the questions". It never previews the
sections below: explanation sits at the top of the section it explains. Link a
technical term to the article that covers it or write it as {term}`term` when
no article does. Lead and this paragraph together are 180 words or fewer.
Delete it when the lead is enough.}}
<!-- Do not talk about the course or the page. No "After this page you can
     ...", no "you will learn ...", no "Learn how to ..." either: any stock
     opener becomes the phrase every article starts with, which is the
     problem. Open on the CONTENT: the situation ("A cafe visit runs on a
     small, predictable script: ..."), the pattern ("A German
     self-introduction rests on four sentences: ..."), or the key word
     ("Weather talk costs almost nothing to learn: ... es"). Generic and instructional "you" is fine, and at A1 and A2 it is the
     default (OL-W27). -->
<!-- Vary the opening move between articles. Read two other articles in the
     category before writing this paragraph. -->

:::{admonition} Prerequisites
:class: note
Before reading this article, make sure you are comfortable with:
- [{{Link text: the page's subject}}]({{#label}})
<!-- Every link has its own text: never [](...). A link to a
     page of another level is followed by that level as a badge:
     - [The passive](#b1-grammar-passiv) {level}`B1` -->
:::
<!-- CONDITIONAL: at most 3 links, and only when the goal truly cannot be
     used without that grammar (e.g. Polite Requests needs Konjunktiv II).
     Otherwise link the grammar in the sentence that needs it. -->

:::{admonition} When to use it
:class: note
- [{{Scene page title}}](#{{scene-page-label}})
- [{{Scene page title}}](#{{scene-page-label}})
:::
<!-- A bullet list of links to the scene pages the goal arises in, and
     nothing else. It stands after the opening paragraph (and any
     Prerequisites), before the first H2. It is a notice, not a section:
     never write '## When to use it'. -->

## {{FUNCTION: what the learner does, e.g. "Giving the order"}}

{{OPTIONAL: one or two sentences that explain this section, just before its
table. Link what needs its own explanation to the article that should hold it,
in the sentence where it comes up, even when that article is not written yet.}}

| Phrase | Notes |
|---|---|
| {stack}`{{phrase}} \| {{translation}}` | {{register/usage note}} |
| {stack}`{{phrase}} \| {{translation}}` | {{register/usage note}} |

{{OPTIONAL: what the table cannot show, such as a form that changes, then an
example box.}}

:::{ol-examples}
:presenters: {{presenter slug}}
{{Native sentence}}
: {{English translation}}
:::

:::{culture-note}
{{OPTIONAL: 80 words or fewer, short and concrete. Wherever it fits in the
body, at most 3 on the page.}}
:::

:::{audio-examples}
:track: {{level_lc}}/how-to/{{track-name}}
:mode: examples
:presenters: {{presenter slug}}
:title: {{NATIVE_TRACK_TITLE}}
:title-en: {{ENGLISH_TRACK_TITLE}}

{{Native sentence 1}}
: {{English translation 1}}
:::
<!-- Each body section is one function of the goal: "Giving the order",
     "Asking about the food", "Understanding staff". It opens on its phrase
     table and closes on its track. Up to three sections like this one, with
     no H3s. There is no '## Key phrases' section: the phrases sit in the
     section of the function they serve.
     The heading is a compact noun phrase with no leading article and no
     possessive: "Understanding staff", not "Understanding the staff"
     (OL-W39).
     A phrase table has two columns, Phrase and Notes, so it fits a phone: the
     stack role shows the translation beneath the phrase. Inside a table write
     the separator as `\|`. A table earns its place through its Notes column.
     Phrases with nothing to note go in an ol-examples block instead, where
     they also play: a table whose Notes cells are all empty fails.
     Where the same phrases come formal and informal, show them in one tab set
     with an ol-examples block (or a table) in each tab:
     :::::{tab-set}
     ::::{tab-item} Formal (Sie)
     :::{ol-examples}
     ...
     :::
     ::::
     ::::{tab-item} Informal (du)
     ...
     ::::
     :::::
     TRACKS: ':mode: examples' with one presenter. Dialogues belong to the
     scene pages, never to a how-to article. A track closes the section it
     practises: it is the section's last block. A page with a formal and an
     informal track gives each its own section and ends each with its track.
     Never write a track's title as a heading: the block draws its own. Write
     no '## Culture note' section: use the culture-note directive. A track for
     the whole page closes the last body section, just before Summary. The
     page has at least one track in its body. Never write a "Hear it in
     practice" heading: the app labels every track. The block writes the track
     this page names (see templates/audio-examples-block.md). -->

## Summary

:::{admonition} Key points
:class: note

- {{key point 1}}
- {{key point 2}}
:::

:::{admonition} Common mistakes
:class: caution

- *\*{{Wrong sentence}}* → {{Right sentence, the changed word in **bold**}}: {{one clause of reason, the word it explains linked}}.
:::
<!-- Only mistakes that learners with the reader's language really make.
     Each item is one line (OL-W37): the wrong form after an asterisk, an
     arrow, the right form with the changed word in bold, a colon and one
     clause of reason: "- *\*Ich komme von England.* → Ich komme **aus**
     England: origin takes *aus*." A link to the article that explains the
     rule sits on the word the reason explains, never in brackets at the
     end. -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
