<!-- TEMPLATE: Situation page (one everyday scene, heard)
     Decisions: docs/adr/0002-situations-category.md,
     docs/adr/0006-situation-pages-in-topics.md
     WHERE: a Situation page is a page type inside Topics, not a category. It
     sits in the topics group its scene belongs to, beside the packs of that
     field: <level>/topics/<group>/<name>.md, such as
     a1/topics/people-and-relationships/at-a-party.md. List it in the group's
     index.md toctree. The how-to: list in the front matter is what marks the
     page as a Situation page: without it the page is checked as a word pack.
     FILENAME MUST BE ENGLISH kebab-case, from the title: at-a-party.md. It
     takes no running number.
     The shape and every limit are in docs/reference/page-standard.md.
     A situation SHOWS a how-to goal reached. It teaches nothing itself: no
     phrase tables, no examples boxes, no Key points, no Common mistakes.
     If a line needs explaining, the explanation belongs in the how-to article.
     Replace {{PLACEHOLDERS}}; DELETE every template comment: no HTML comments
     may survive in the docs file.
     LABEL: the line above the H1 is the page's label, its path with hyphens:
     a1/topics/people-and-relationships/at-a-party.md is
     (a1-topics-people-and-relationships-at-a-party)=. It never changes.
     Every link to a page names its label: [the dative](#a1-grammar-cases-dativ).
     RELATED ARTICLES: the last section lists by label the pages the reader
     would not reach by the next-page link, and no other article of this
     subcategory. FRONT MATTER: 'skills:' names one or two skill ids of the
     level page. 'tags:' comes from track-tags.yml. Leave a key out when the
     repository does not use it yet.
-->
---
how-to:
  - /{{level_lc}}/how-to/{{how-to-article}}.md
skills: ["{{skill-id: an id from the level page's skills, one or two}}"]
tags: ["{{tag: from track-tags.yml}}"]
myst:
  html_meta:
    description: "{{SEARCH_SNIPPET_160_CHARS_OR_FEWER}}"
    keywords: "{{language}}, {{level_lc}}, situations, {{PHRASINGS_A_LEARNER_WOULD_TYPE}}"
    "property=og:title": "{{ENGLISH_TITLE}}"
    "property=og:description": "{{SAME_AS_DESCRIPTION}}"
    "property=og:type": "article"
    author: "{{TITLE_FIELD_FROM_OPEN_LANGUAGE_YML}}"
---
<!-- how-to: ONE TO THREE how-to articles the scene puts to use, at this level
     or below. The list marks the page as a Situation page, and it is the only
     place the link is written: the build draws
     it under Related articles on this page AND lists this situation under
     Related articles on each how-to article named here. Never write those
     links by hand. Each how-to article named here drops its When to use it
     notice (ol validate says so). -->

({{label}})=
# {{ENGLISH_TITLE}}
<!-- The scene, in English, sentence case, five words or fewer: "At a party",
     "Paying at the checkout", "Checking in at a hotel". It is a scene, not a
     goal, so it does not finish "How to ...". No level, no category, no
     number. A scene may come back at a higher level with harder language:
     "Paying at the checkout" at A1, "The wrong change" at B1. -->

{{LEAD: one or two sentences, 20 to 50 words, setting the scene: who, where,
what is happening, and what the main presenter wants from it. Use the main
phrasing from keywords where it reads
naturally.}}
<!-- Do not talk about the course or the page, and do not explain any German
     here. Open on the scene: "Lina has just moved to Freiburg, and her new
     colleague Deniz has invited her to a birthday party where she knows
     nobody."
     There is no opening paragraph. -->

:::{audio-examples}
:track: {{level_lc}}/topics/{{track-name}}
:title: {{NATIVE_TITLE}}
:title-en: {{ENGLISH_TITLE}}
:mode: dialogue
:presenters: {{main presenter}}, {{other presenter}}

{{slug}}: {{Native line}}
: {{English translation}}
{{slug}}: {{Native line}}
: {{English translation}}

{{slug}}: {{Native line}}
: {{English translation}}
:::
<!-- REQUIRED. Mode dialogue (most scenes), correspondence (a written
     exchange: emails, letters) or passage (one voice: an announcement, a
     voicemail). Text messages are a dialogue.
     TRACK: a topics track of this level, named for the scene, without the
     group: a1/topics/at-a-party (ol validate warns about another address).
     A dialogue has 6 to 20 lines at A1 and A2, 6 to 24 at B1, 6 to 32
     at B2, 6 to 40 at C1 and C2. The first presenter listed is the person
     the scene follows: they speak the spoken title and appear on the right.
     A blank line ends an exchange.
     Write natural speech AT THE LEVEL: only the grammar and words of this
     level and of the how-to articles named in the front matter, so a learner
     who has read them follows every line. Keep the fillers real people use
     (na, also, ach so) and the small talk around the goal: a scene is more
     than its key phrases.
     The block follows the lead, before '## What to listen for', with no
     heading: the app labels the track. A second block is allowed for a
     second version of the SAME scene, such as the same exchange with Sie
     instead of du, straight after the first, its :title: naming the
     version. A different scene is its own page. -->

## What to listen for

- {{One line of the scene, quoted in italics, and what it does: *Und was machst du so?* keeps small talk going after the names.}}
- {{Another line}}
<!-- Two to four bullets, 30 words or fewer each. Point at what is in the
     scene: a reply that changes register, a filler, a question turned back,
     how the conversation ends. Never a grammar lesson: link that instead. -->

## Related articles

:::{related-articles}
{{label: a page to read next, one on each line}}
:::
