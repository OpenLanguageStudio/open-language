# Authoring rules

The rules an article in a language repository follows that neither `ol validate` nor the review rubric holds. Read it with [the page standard](page-standard.md), which holds the shape of every page and how each rule is checked, and with the template for the article's category open. It applies to every language.

## Where the rules live

| Where | What it holds |
|---|---|
| `ol validate`, run by `ol check` | Every rule a script can measure. An article that fails it is not done. The limits are in `ol/authoring/specs.yml`. Each check has a code, and a page bends one finding with a comment naming it: see [Linting](linting.md). |
| [The page standard](page-standard.md) | The shape of every page, each rule with its check. |
| [Components](components.md) | How to write each part a page is built from: inline roles, notices, tables, tabs, cards. The kitchen-sink elements a page never uses, and why. |
| The templates, listed by `ol templates` | That shape as a starting point for each page type. Bend a template where the article needs it, such as tables with a little prose for adjective endings. The checks still apply. |
| `ol/authoring/review-rubric.yml` | The questions that need a reader: level, correctness, teaching value and plain language. |
| This page | Everything else. |

A rule is written in one of these places and nowhere else.

## A language repository

A language repository's `AGENTS.md` links this page and does not restate it. It adds only what one language needs: its set of Sphinx roles, its curriculum order, and the articles it holds up as the model for each category. It never contradicts a rule here.

## Categories

Each level has up to five categories, each a directory directly under the level: `how-to`, `grammar`, `writing`, `vocabulary` and `topics`. There are no others. A Situation page is a page type inside Topics, not a category: it sits in a topics group next to the packs of its field (ADR 6). `ol validate` checks the menu these make (see `CONTEXT.md`, Menu).

## Sections

A language repository may hold a section beside the levels, such as the citizenship test pages (ADR 7). It declares each one in `open-language.yml`, by its directory, with the title the sidebar shows:

```yaml
sections:
  citizenship:
    title: Citizenship test
    closing_sections: [Questions]
```

The root toctree lists `<section>/index` after the levels and before the Glossary and Contributing, in the order the sections are declared. The section index has the title as its H1, `menu_style: group` in its front matter, prose, and a hidden toctree of its group indexes with a card for each. Each group holds the pages, `<section>/<group>/<name>.md`. A section page is a topics page: a word pack, or a Situation page when its front matter has `how-to:`. It is read as B1 wherever a level matters and takes no running number. Its label is `(<section>-<name>)=`, a group index's `(<section>-<group>-index)=` and the section index's `(<section>-index)=`. Its track is addressed `<section>/topics/<name>`. `closing_sections` is optional: the headings a word pack of the section may close with, after `## The words` and before Related articles, each at most once, such as the catalogue questions under a citizenship test page (ADR 8). A section page needs no `skills:`, since the skills on a level page describe that level; skills it names are checked as on a B1 page.

Code that needs to know about sections reads them through `ol.sections`: `declared` gives each section's title by its directory, `closing_sections` the headings a section's pages may close with, `read_workspace` all of these at once as `open-language.yml` gives them, `config_problems` what is wrong with the key, `section_of` the section a page belongs to, `level_of` the level a page counts as, `as_level_path` a section page's path as the topics path it is checked as, `page_label` and `track_address` the label and track address a section page takes, and `is_section_label` whether a label has a section page's shape. `ol.authoring.labels.is_page_label` says whether a link's label may name a wanted page, at a level or in a section.

## File names

- The file name of a published article never changes. Links depend on it. A track does not: its `:track:` gives its own name.
- Grammar file names are in the language being taught, such as `bestimmter-artikel`. Every other file name, and every directory that groups articles, is in English.

## Shape by category

[The page standard](page-standard.md) gives the sections of each category and their limits. This section holds what a writer needs beyond them.

**Grammar.** Grammar at B levels adds depth, such as exceptions and register, rather than more topics.

**How to.** A goal a learner meets in real situations. Its title finishes the phrase "How to ...", so it opens on a verb in its base form, such as "Order food and drink". `target-title:` names the goal in the language taught, `target-title: Sich vorstellen`, and the build draws it under the title, so no sentence says "German calls it ...". The lead states the goal itself, what is said and to whom, without talking about the page (OL-W27). A second paragraph is optional: it states the one idea that organises the page, such as "formal or informal decides the questions", and never previews the sections below. The scene pages the goal arises in are linked in the When to use it notice, `:::{admonition} When to use it` with `:class: note`, after the opening paragraph and before the first H2: a bullet list of links and nothing else. Each body section is one function of the goal, such as "Giving the order", "Asking about the food" or "Understanding staff". It opens on its phrase table and closes on its track, and there is no Key phrases section. Explanation sits at the top of the section it explains, just before its table or examples. A how-to track is `:mode: examples` with one presenter: dialogues belong to the scene pages. Once a situation names the article, its situations are listed under Related articles and When to use it is removed. The articles are read in any order, so an article names what it truly depends on in its Prerequisites, and nothing else.

**Situation pages.** One everyday scene, heard: the people, the place and what they say. A Situation page shows a how-to goal reached and teaches nothing itself, so it has no phrase tables and no explanation. It lives in the topics group its scene belongs to, `<level>/topics/<group>/<name>.md`, such as `a1/topics/people-and-relationships/at-a-party.md`. Its file name is the scene in English and takes no running number. Its front matter names the one to three how-to articles it puts to use (`how-to:`), at its level or below, and the build links both ways from there. That list is also what marks the page as a Situation page: a page under `topics/` with `how-to:` is checked as a Situation page, and one without it as a word pack. Its track is addressed like every topics track, `<level>/topics/<name>`, without the group: `:track: a1/topics/at-a-party`. Most are dialogues. A dialogue has 6 to 20 lines at A1 and A2, 6 to 24 at B1, 6 to 32 at B2, and 6 to 40 at C1 and C2, so a higher level's scenes can run at a natural pace: a dispute, a negotiation, a debate. Keep to the language of the level and of the linked how-to articles, so a learner who has read them can follow every line. A scene may come back at a higher level with harder language.

**Vocabulary.** One pack of a series: words that share one rule of the language, such as regular verbs, verbs that take the dative or the dative prepositions (ADR 4). A series runs in frequency order and continues across levels, so the first A2 pack picks up where A1 stops. The title is the series and its ranks, "Regular verbs: Top 10", then "Regular verbs: 11 to 20", with the word "to" and never a dash. The file name carries the pack number, never the ranks: `regular-verbs-1`, `regular-verbs-2`. A closed set, such as the dative prepositions, holds the whole set and gives no ranks: "Dative prepositions". A word may be in many series, never twice in one. A verb pack teaches the whole verb, past included: about six lines a verb, so a verb track runs about 60 lines. Every line of a track makes the learner hear the rule. The title's ranks are not counted toward its five words; code reads the name before them with `ol.authoring.packs.without_ranks`.

**A pack page is minimal.** A vocabulary or topics pack is a way to read its words and hear them. Its page is the title, `## The words` and the related articles. The title says what the pack is, so the page has no lead: `## The words` follows the title straight away, and any prose between them fails. The page has no explanation paragraph, no other section, no Summary and no key points. `## The words` holds the table and then the track, and nothing else. The table's first column holds the word with its translation stacked. Up to three more columns hold the word's forms, or an example sentence, each under a plain header, with no Notes column. A column of words (a plural) stacks its translation too, and a cell stays empty where a form does not exist. A verb table is Infinitiv, Perfekt and Präteritum: *machen*, *hat gemacht*, *machte*. Separable and irregular verbs add Präsens after the infinitive. Prepositions are Preposition and Example, the example a full sentence with the preposition marked. Adjectives are Adjective and Example, the example a short full sentence with the adjective marked.

**Topics.** One word field: about 20 nouns and verbs that come up together, taught by association. `## The words` holds `### Nouns` (Singular and Plural, both stacked on their translations) and `### Verbs` (Infinitiv, Perfekt, Präteritum), one table each. A field that needs adjectives, such as colours, weather or signs (*geöffnet*, *besetzt*), adds `### Adjectives` after them: Adjective and Example, as in an adjective pack. The order is Nouns, Verbs, Adjectives, and Nouns always comes first. The title names the field, never a scene: "Family", "Food and drink 1". A scene title such as "At the beach" belongs to a situation. Packs are numbered per topic (`family-1`) and each stands alone.

**How many words a pack holds.** A series pack holds 10 words, and a topics pack about 20, every table together. When the level's words run out before a pack is full, fill it with the most frequent fitting words from beyond the level's word list. A closed set holds the whole set (5, 7, 9), and the closed sets are listed under `closed_sets` in `specs.yml`. Counts are warnings, never errors.

**Writing.** One everyday scenario, in one register. There is no "The task" section, and no heading starts "Model text:". A levels cover emails, short messages and postcards. B levels add formal text types. A model text is written in flowing sentences to be read aloud, and it reaches its length with content, never filler.

The page runs Opening, Building blocks, the Example sections, Summary and Related articles. `## Building blocks` comes before the first example: a `Phrase | Notes` phrase table of the 4 to 6 frames a learner reuses in their own text of this type, with … where their own content goes (*Seit … ist … kaputt*, not *Seit gestern ist die Heizung kaputt*). It is never the model text cut into rows, and over 6 rows is warned about. Each example opens on a `:::{scene}` of one or two sentences, 50 words or fewer, on who writes to whom and why, then a note of 60 words or fewer on why the text works, then the track. The app draws the model text from the track, so the page holds no block quote of it. An exchange of messages is `:mode: correspondence`.

## Phrase tables

A table of phrases earns its place through its Notes column. Phrases with nothing to note go in an `ol-examples` block, which also makes them playable, and a table whose Notes cells are all empty fails. A table of phrases has two columns, `Phrase` and `Notes`, and no table has a column for the translation. A phone has no room for three. Each phrase uses the `stack` role, which shows the translation beneath the phrase:

```markdown
| Phrase | Notes |
|---|---|
| {stack}`Guten Morgen \| Good morning` | Used until about noon. |
```

Write the separator as `\|` inside a table, because a table splits a cell at every pipe. Outside a table write ` | `. See the README for the role's details.

Any table, on any page, may carry a note on one of its cells. End the cell with a superscript digit, typed as the character (¹ ² ³), and put one short paragraph per note directly under the table, starting with the same digit: `¹ *Sich freuen auf* is for something still to come.` Every digit needs its note and every note its digit, and nothing stands between the table and its notes. Never use footnotes (`[^1]`) or the `sup` role.

## Tracks

The app labels every track, so no page has a heading for one.

1. No heading, H2 or H3, on any page is titled "Hear it in practice". `ol validate` fails the page, even a page in the baseline.
2. A track closes the section it practises. In grammar and how-to, a body section may end in its audio block, or in two of them: a page with a formal and an informal track gives each its own section and puts the track at the end of it, rather than stacking the tracks at the end of the page. A track that practises the whole page closes the last body section, just before the Summary. A grammar or how-to page has at least one track in its body.
3. In a vocabulary or topics pack, `## The words` holds the table or tables, each with its notes if it has any, and then the track, and nothing else. A pack's track always sets `:display: inline`, so its lines are drawn on the page under the table, and `ol validate` fails one that does not. A situation's track is not a pack's, and keeps the default.
4. In writing, each `## Example: <Situation>` is its `:::{scene}`, the note on why the text works, and its track, in that order. The audio block is the section's last block, and the app draws the model text from it, so no block quote repeats the text.
5. In a Situation page, the scene's dialogue, correspondence or passage block follows the lead, after the retired how-to-links box where a page still has one, and stands before `## What to listen for`.

A track written by an `examples` or `pairs` block carries 12 to 30 examples, about 20 for a 70 second track. A vocabulary or topics pack's track has no maximum and runs long on purpose, 40 to 60 lines or more: under 20 is a warning. Each half of a pair counts as one example. A `dialogue`, `passage` or `correspondence` block has no example count, so a text-message exchange of three to five examples is a whole track.

The audio block draws its own title. No heading repeats a track's `:title:` or `:title-en:`, so a track's title never appears in the sidebar or the page contents.

## Presenters

A page never names a presenter. Every audio block that writes its track names its presenters with `:presenters:`, and every `ol-examples` box names its one presenter the same way, or its two in a box with `:mode: dialogue`. A block may say how its examples are shown with `:display:`: `sheet`, the default, keeps them in the player, and `inline` draws them on the page under the block's head. Use `inline` for a text the learner reads whole, such as the letter or email of a writing article, and on every vocabulary or topics pack's track, where it is required.

The language being taught decides the examples. Give each track to the presenters it suits where possible, and never write a first-person line that clashes with what a presenter's profile says (`OL-W30`): an engineer does not say he doesn't understand computers. A line the profile doesn't mention is fine. Profiles are short on purpose, and nobody extends one to fit an example: a presenter may say *Ich füttere meine Katze mit Garnelen* without a cat in their profile.

1. At the start of each authoring run, read the presenters' profiles from the app.
2. Pick the presenters each block and box needs, preferring those the track suits, and check that no first-person line clashes with their profile.
3. A sentence that marks the gender of whoever says it, such as *Ich bin Krankenschwester*, needs a presenter it fits.

## The glossary

Link to an article before the glossary. The glossary holds grammar jargon and terms of the language taught that a general reader would not know, such as *dative* or *separable verb*. Everyday words, such as "question word", "noun" or "plural", are not on the term list and need no link. The first use of a listed term is linked by a link, in the same sentence, to the article that covers it. Only when no article covers it is it written as `{term}`. The lead holds no links at all, so a term in it is linked at its first use in the body, which starts after the lead. A grammar word that is not on the list may keep a `{term}` link, which opens its entry in place.

The glossary is the Glossary page, `glossary.md`. An entry sits in a `{glossary}` directive, with the term's name in the language taught after ` : ` when the language needs it, and an indented definition:

```markdown
:::{glossary}
Dative : Dativ
  The case of the indirect object, the person something is given to. *Example: dem Kind, to the child.*
:::
```

The page shows it as **Dative** (Dativ). An article links it with ``{term}`dative` ``, and with ``{term}`dative case <dative>` `` when it writes another form. An entry may hold several term lines, and each then resolves.

A language repository lists its own terms in `glossary-terms.yml`, next to `open-language.yml`, in the format the shared `ol/authoring/glossary-terms.yml` describes. A term on a list also matches with an `-s`. Name any other form under `forms`.

## Dashes

An en dash (–) appears in three places only: between the two halves of a title pair, as a dialogue dash inside a sentence in the language being taught, and as a placeholder in an empty table cell.

## Index pages

- A grammar index lists its articles in a logical order: the noun system, then verbs, sentence structure, modifiers and anything else.
- A how-to index never says to work through its articles in order: they are read in any order.
- A category index opens with one to three sentences before its first H2. It may then give an overview in H2 sections, with prose, examples, tables, admonitions and a Summary, and end with its toctree under a `:caption:`, such as the cases index giving the article in each case before listing one page per case.

## Heading subtitles

A heading gets a subtitle in the other language only when it is a word of the language taught, or a grammar term a learner would search for: *sein* takes "be", Separable verbs takes *Trennbare Verben*. A descriptive heading, such as "What a case does", gets none.

## Frontmatter

Write `html_meta.description` for the snippet a search engine shows under the title. On a how-to article, write `target-title:`, the goal in the language taught. Any other article may have one too.

On a level page, write the skills once under `skills:` in the front matter, each with an `id`, a `kind` of `know` or `can`, and a `text`. Draw them with `:::{skills} know` and `:::{skills} can` under the two sections, and write no list beside them. On an article, name one or two of the level's skill ids under `skills:`.

## Related articles

End the page with `## Related articles`, holding only the `related-articles` directive, which lists the pages by label, one on each line:

```markdown
## Related articles

:::{related-articles}
a1-grammar-verbs-sein-und-haben
a1-how-to-choose-between-du-and-sie
:::
```

The build draws the list grouped by kind of page. Write no `:::{situations}` or `:::{how-to-links}` box: the links they drew are drawn there too, and the directive may be empty on a page that has only those. `related:` in the front matter is retired. A how-to article keeps `## When to use it` until a Situation page names it, wherever in topics that page sits, and then the situations replace the section. A label that names no page stops the build.

Keep Related articles short: a few close neighbours. The main way pages connect is a link in the text, at the point where the reader needs it, and every link has its own text: `[the dative](#a1-grammar-cases-dativ)`, never `[](…)`.

Write as if every article the page needs exists. When something needs its own explanation, link to the article that should hold it, with an ordinary link to the label it will have: its intended path with hyphens, `#<level>-<category>-<file-name>`. It is a wanted page:

- The source never changes. Add no marker or TODO. Until the page exists the build shows the link's text as plain text, and the first build after the page is written turns it into a live link, with no edit to the linking page.
- A wanted link fails nothing, but a missing page close to one that exists is a broken link, an error with "did you mean …?". Check the path against the pages that exist before you write it.
- `ol wanted` lists every wanted page with the pages that link to it, worked out from the source on every run (`--format json` for a machine). `ol check` prints the list in its own section.
- Use a wanted link for depth only. The page teaches its goal fully without it.
- Reviewers triage each wanted link before merge. Accepted, the page is queued for writing. Dropped, the writer removes the link. So every wanted link left on the main branch is a commissioned page.

A common mistake whose rule another article explains links to it on the word its reason explains: `*\*Ich komme von England.* → Ich komme **aus** England: [origin](…) takes *aus*.`

Link only pages a reader would not reach by the next-page link, and link no other article of the article's own subcategory.

## Tags

When the repository has `track-tags.yml`, give every audio block that writes a track a `:tags:` option and the article a `tags:` list in its front matter, each tag exactly as the file lists it under `grammar:` or `themes:`. A `:duplicate:` block needs no tags.
