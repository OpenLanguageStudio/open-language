<!-- TEMPLATE: writing article (one everyday scenario, in one register)
     One genre per article (email to your boss, vacation postcard, replying to
     an invitation). English kebab-case filename, numbered per register family
     (email-formal-1). English headings only.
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
    keywords: "{{language}}, {{level_lc}}, writing, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---

({{label}})=
# {{ENGLISH_TITLE: e.g. "Replying to an invitation"}}

{{LEAD: one or two sentences, 20 to 50 words: what the text type is, using the
main phrasing from keywords where it reads
naturally.}}

{{OPENING PARAGRAPH: 120 words or fewer: when the text is needed and the register it is
written in. Write every technical term in it as {term}`term`.}}

:::{admonition} Prerequisites
:class: note
Before reading this article, make sure you are comfortable with:
- [{{Link text: the page's subject}}]({{#label}})
<!-- Every link has its own text: never [](...). A link to a
     page of another level is followed by that level as a badge:
     - [The passive](#b1-grammar-passiv) {level}`B1` -->
:::
<!-- CONDITIONAL: at most 3 links, omit unless genuinely required. -->

## Building blocks

| Phrase | Notes |
|---|---|
| {stack}`{{frame with … for the learner's own words}} \| {{translation}}` | {{where it goes in the text, or what changes}} |
<!-- Four to six frames the learner reuses in their own text of this type,
     each with … where their own content goes: Seit … ist … kaputt, not
     Seit gestern ist die Heizung kaputt. Never the model text cut into rows:
     the track below already shows the whole text. Over six rows is a warning. -->

## Example: {{Situation, with a capital: "Accepting an invitation"}}

:::{scene}
{{One or two sentences, 50 words or fewer: who writes to whom, and why.}}
:::

{{A note of 60 words or fewer on why the text works.}}

:::{audio-examples}
:track: {{level_lc}}/writing/{{example-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}
:mode: passage
:display: inline
:presenters: {{presenter-slug}}

{{Model text line 1}}
{{Model text line 2}}

{{Model text, next paragraph}}
: {{Translation line 1}}
: {{Translation line 2}}

: {{Translation, next paragraph}}
:::
<!-- One to three "## Example: <Situation>" sections. Each is the scene, the
     note and then its track, in that order, and nothing else: no block quote,
     because the app draws the model text from the track. The track is a
     complete at-level model text of 60 words or more, read aloud. No H3s: the
     app labels the track. Each block writes its own track, so give each a
     name of its own in :track: (see templates/audio-examples-block.md).
     :display: inline draws the text on the page, since a letter or an email
     is read whole.
     :mode: passage keeps the text's line breaks on the page and in the audio,
     and a blank line inside the text or its translation is a paragraph break.
     The whole text is one example: all of its lines, then all of its
     translation. Never follow each paragraph with its own translation, which
     makes every paragraph an example of its own, drawn and played apart.
     Give the text to a presenter it suits where possible, and never to one
     whose profile it clashes with.
     An exchange of messages is :mode: correspondence, with one presenter for
     each writer and each message under its writer's slug:

     :mode: correspondence
     :presenters: emilia, roman

     emilia:
     {{First message}}
     : {{Its translation}}

     roman:
     {{The reply}}
     : {{Its translation}}
-->

## Summary

:::{admonition} Key points
:class: note

- {{key point}}
:::

:::{admonition} Common mistakes
:class: caution

- *\*{{Typical wrong form in this genre}}* → {{Right form, the changed word in **bold**}}: {{one clause of reason, the word it explains linked}}.
:::

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
