# Changelog

## [Unreleased]

<!-- scriv-insert-here -->

## [0.50.0] - 2027-01-02

### Added

- `ol validate` reads French. In a repository with `language_code: fr`, it warns about a line of French that misses the no-break space (U+00A0) French writes before `?`, `!`, `:` and `;`, after `«` and before `»` (`OL-S109`). It reads track and `ol-examples` sentence lines, `fr` role spans and the phrase side of `stack` pairs, never a translation or the English prose. The narrow no-break space U+202F passes too. No other language is checked, so nothing that passed on 0.49.0 fails.
- OL-W41 reads the French joining words *et* and *ou* (not *où*).
- `M.`, `MM.`, `p. ex.`, `c.-à-d.`, `env.` and `av. J.-C.` are in `sentence_abbreviations`, so none of them ends a sentence.

### Fixed

- A sentence in the language taught that ends inside French guillemets, as in `Il dit : « Oui. » Puis il part.`, now ends at the `»`, and a sentence that opens with `«` and its no-break space is found. Before, both sentences were read as one. A sentence may also start with an accented capital such as `É` in the prose checks.

## [0.49.0] - 2026-12-28

### Changed

- Tested with sphinx-daisyui 0.6.1.
- The review rubric's cast check (`cast-consistent`) now compares examples with the cast profiles and relationships in the app (`/api/presenters/`), not with entries in a language repository's settings. The cast is kept in the app for every language. A `voices:` block in `open-language.yml` is no longer needed. The engine never read it, so removing it changes nothing in a build or in `ol validate`.

## [0.48.1] - 2026-12-28

### Fixed

- `ol validate` no longer reports OL-S37 for a `for-readers` block between the opening paragraph and the first H2. Its text is read as part of the opening.

## [0.48.0] - 2026-12-27

### Added

- `for-readers`, a block for text written for readers of one reading language, such as a note that German *sein* is both Spanish *ser* and *estar*. A build with `-D language=<code>` for a language the block names shows its content in its place; every other build, the English one included, leaves it out. `ol validate` accepts it on every page. A language repository loads it with `"ol.docs.for_readers"` in its `extensions`. See "For readers of one language" in `docs/reference/components.md`.

## [0.47.0] - 2026-12-27

### Changed

- A grammar section's examples limit (OL-S51) counts a tab set as its largest tab, because a reader sees one tab at a time. Formal and informal tabs may now each show three examples.

- `ol validate` fails a keyword that appears nowhere on the page (OL-W29). The page's text, tables, boxes and `target-title:` count; front matter and comments do not. Vocabulary packs and topics packs stay exempt.
- `ol validate` fails a `property=og:description` that differs from the page's `description` (OL-F23), and holds index pages, the glossary and the other front pages to the 160-character description limit (OL-F5), not only articles.
- `ol validate` warns about an examples box sentence that no track on the same page gives, said by the box's presenter (OL-W21). Bend it where the sentence is box-only on purpose.

### Removed

- The licence line in the footer of every page of the HTML build. The footer is the theme's own again; the site that publishes the coursebooks states the licence of the text and of the audio recordings.

### Fixed

- `ol validate` lists a language repository's pages once per run instead of once or more for every page it checks, and never looks inside `.git`, `.venv`, `_build` or any other folder whose name starts with `.` or `_`. On a repository of several hundred pages the run takes seconds instead of many minutes.

## [0.46.0] - 2026-12-27

### Added

- OL-W42: "matters" as a verb ("three things matter", "the word that matters", "matters most") is replaced by the reason. `ol validate` reports it as an error in English prose. The noun ("a separate matter") and the negation ("it does not matter which") pass.
- OL-W43: a sentence does not announce how many sentences, phrases, questions, steps or things something takes before naming them ("takes one calm sentence", "needs three things"). `ol validate` reports "takes", "needs" or "means" followed by such a count as an error in English prose. A description of part of a model text ("His own news takes four sentences", "The apology is one sentence") passes.
- OL-W44: `ol validate` warns when a page's first sentence has the opening many pages share, "To <do something> in <language>, …" or "<Doing something> in <language> takes …". A warning never fails a page.

Content that passed before can fail now on OL-W42 and OL-W43. The glossary template and a test article no longer use "matters", and the how-to template asks for a lead that opens on the situation or an example.

## [0.45.0] - 2026-12-26

### Added

- `ol validate` warns about a track or `ol-examples` box with a sentence longer than its level allows (`OL-A25`): 13 words at A1, 16 at A2 and 20 at B1, set under `track_sentence_max_words` in `specs.yml`. B2 has no ceiling. Dialogue presenter slugs and translations are not counted. It is a warning, so no page fails on it.
- `ol validate` reports, as information, a page whose track words are less than 95% on the word list for its level, the lists below it, or the page's own stacked phrases (`OL-A26`). A language repository opts in by adding `wordlists/<level>.txt`, one word and its forms a line; without a list for the page's level nothing is reported. See "The language the learner hears" in `docs/reference/page-standard.md`.

## [0.44.0] - 2026-12-26

### Added

- OL-W41: no comma before "and" or "or" (German *und*, *oder*; Spanish *y*, *e*, *o*, *u*) where it joins two clauses: "My head hurts and my back hurts", not "My head hurts, and my back hurts". A comma that ends a list of three or more stays, and so does the German comma that closes an inserted clause (*Er sagte, dass er kommt, und ging.*). `ol validate` reports it as an error in prose, example boxes and track lines, in English and in the language taught, when the comma is the first since the start of the sentence and follows more than one word. Content that passed before can fail now. The templates and test articles no longer use the comma.

## [0.43.0] - 2026-12-26

### Added

- A section in `open-language.yml` may name the headings its word packs close with, after `## The words` and before Related articles: `closing_sections: [Questions]` (ADR 8). A citizenship test page's `## Questions` then passes OL-S41 without a bend. A page of a section no longer needs `skills:` (OL-F16). Skills it does name are still checked.

### Changed

- OL-W27 now forbids prose that talks about the course or the page ("you will learn", "after this page", "this article shows"), not the word "you". Generic and instructional "you" is fine, and at A1 and A2 it is the default. The warning on "you" in the lead paragraph is gone. A stock opener in the lead and a heading that addresses the reader are still errors. The how-to, grammar and Situation templates, the review rubric, the writing rules and the authoring rules say the same.

- OL-S33, a lead paragraph that uses none of the phrasings in `html_meta.keywords`, is a warning instead of an error. OL-W29 still requires every keyword somewhere on the page.

- OL-S1 leaves a pack title's ranks out of its word count: "Common verbs with *sein*: 11 to 20" counts as four words. The name before the ranks is still held to five words.

- A writing article may hold one to three `## Example: <Situation>` sections, up from two. The writing template and the page standard say the same.

- One format for a common mistake, in the page standard, the components reference, the authoring rules, the grammar, how-to and writing templates, the review rubric and OL-W37: the wrong form in italics after an asterisk, an arrow, the right form with the changed word in bold, a colon and one clause of reason, with a link on the word the reason explains: `*\*Ich komme von England.* → Ich komme **aus** England: origin takes *aus*.` No check changes.

### Fixed

- OL-I5 reads every toctree on an index, so a Situation page listed in a topics group's second toctree is no longer reported as an orphan. The check that keeps a page's previous and next pages out of Related articles reads them all too.

## [0.42.0] - 2026-12-25

### Added

- Check OL-A24: an `audio-examples` block opens and closes with colons, `:::{audio-examples}` and `:::`. A block fenced with backticks, `` ```{audio-examples} ``, or with tildes, draws on the page, but a track is read only from a block fenced with colons, so it was never extracted, had no audio, and no check reported it. A page that passed under 0.41.0 with such a block now fails.

## [0.41.0] - 2026-12-25

### Added

- Check OL-C48: a directive inside another opens with fewer colons than the one around it, such as `:::{audio-examples}` inside `::::{note}`. With the same number, `:::{note}` around `:::{audio-examples}`, the note ends at the box's closing fence, the box's track disappears from the page and from track extraction, and the rest of the page is misread. Until now nothing named the cause.
- Check OL-A23: an `audio-examples` block stands at the top level of the page, never inside a note, a tab or any other block. A track is read only from the top level, so a block inside another, even one fenced correctly, was never extracted and no check reported it. A page that passed under 0.40.1 with a nested block now fails.

## [0.40.1] - 2026-12-24

### Changed

- OL-W27 allows a page's own title phrase in its prose. English How to titles are second-person phrases, such as *Say how you feel*, and the lead reuses the title as the page's keyword. On that page, "To say how you feel in English, ..." and "Saying how you feel ..." no longer raise the lead paragraph warning. Any other "you" in the lead, such as "You can say ...", is still flagged.

## [0.40.0] - 2026-12-24

### Added

- Check OL-S108: every row of a pipe table has one cell for each column of its header. The Markdown parser fills a short row with empty cells and drops the cells past the header, so a missing or extra `|` used to move a row's forms into the wrong columns without any error. A cell is left empty, `| |`, where its form does not exist, and a `|` inside a cell is written `\|`. A table that passed under 0.39.5 with a row of the wrong length now fails.

### Fixed

- A page's label is found when a bend comment, such as `<!-- OL-S1 bent: reason -->`, stands between the label and the title. Related articles (OL-L8) no longer reports such a page's label as the label of no page, and OL-L1 no longer reports the page as having no label. A comment over several lines counts as well. Text between the label and the title, on a line of its own or after a comment, still leaves the title without one.

## [0.39.5] - 2026-12-24

### Fixed

- `ol wanted`, and the wanted pages `ol check` reports, no longer list a link to a section of another page as a wanted page. Every `(label)=` target in the tree counts as existing, the ones above a section heading as well as the one above a page's title, as the build already treats them. A missing label close to a section's label is now reported as a typo for it. A target inside a code block is not counted.

## [0.39.4] - 2026-12-23

### Changed

- A change to the package is now recorded as a file in `changelog.d/` instead of a line under `## [Unreleased]` in `CHANGELOG.md`, so two pull requests no longer edit the same file. The release pull request collects the files into the new version's section.
- A Situation page's dialogue may be longer at higher levels: 6 to 20 lines at A1 and A2, as before, 6 to 24 at B1, 6 to 32 at B2, and 6 to 40 at C1 and C2. The level comes from the page's path. A page with no level in its path keeps 6 to 20. The error for a dialogue outside its range now names the level.

## [0.39.3] - 2026-12-21

### Changed

- Writing rule OL-W29 no longer applies to word packs. A vocabulary pack, or a topics pack (a page under `topics/` without `how-to:`), may list keywords that do not appear on the page: they are what a learner searches for, such as "german reflexive verbs", and a pack has no prose to hold them. A Situation page and every other page type keep the rule. The page standard says the same. Content valid under 0.39.2 stays valid.

## [0.39.2] - 2026-12-21

### Changed

- The development environment allows sphinx-daisyui 0.6 (`sphinx-daisyui>=0.6,<0.7`) and moves to 0.6.0

## [0.39.1] - 2026-12-17

### Fixed

- A section index needs `menu_style: group` in its front matter, so the sidebar draws the section as a top-level group like a level rather than as a plain collapsible entry. `ol check` fails a section index without it with `menu: a section index needs 'menu_style: group' in its front matter`. `ol templates section-index.md` is the section index template, and carries it.

### Added

- Writing rule OL-W40: translations are direct. An English translation renders the target-language words as closely as natural English allows, never a different word or phrase chosen as more usual in English.

## [0.39.0] - 2026-12-17

### Added

- Sections beside the levels (ADR 7). A language repository declares them in `open-language.yml`, each by its directory with the title the sidebar shows: `sections: {citizenship: {title: Citizenship test}}`. The engine holds nothing specific to any one section.
- The root toctree may list `<section>/index` after the levels and before the Glossary and Contributing, in the order the sections are declared, and the sidebar shows each below B2 and above the Glossary. A Glossary or Contributing entry above a section fails with `menu: top-level page 'glossary' comes before 'citizenship/index': move it below the last section`. A section index has the section's title as its H1, prose, and a hidden toctree of its group indexes with a card for each. Its opening may be longer than a category index's three sentences. A directory the root toctree lists that is not declared is a menu error that says how to declare it, and so is a `sections:` key that is not a mapping of names to titles.
- Every page under a declared section is checked as a topics page: a word pack, or a Situation page when it has `how-to:`. Wherever a check needs a level, a section page counts as B1. It needs no running number in its file name (`OL-S87` does not apply).
- `ol check`, `ol validate` and `ol wanted` read the pages of every declared section. A section page is labelled `<section>-<name>`, a group index `<section>-<group>-index` and the section index `<section>-index`, and a link to a section label no page has yet is a wanted page.
- A section page's track is addressed `<section>/topics/<name>`, such as `citizenship/topics/elections`. Any other address is warned about (`OL-A22`).
- The docs build builds a section like any directory, and Related articles groups its pages with the topics pages.

A repository that declares no section is checked as before. Content valid under 0.38.0 stays valid.

## [0.38.0] - 2026-12-17

### Changed

- The Glossary page is `glossary.md`, at the address `glossary/`. The root toctree lists `glossary` where it listed `terminology`, below the levels. A Coursebook that still has `terminology.md` fails with `menu: terminology.md is now glossary.md: rename the file, keep its label, and list glossary in the toctree of index.md`.
- The page keeps the label it was first written with: a Coursebook whose page carries `(terminology-page)=` keeps it, so every link to the page and the `term` role keep working. A new Coursebook's page gets `glossary-page`. `ol templates glossary.md` is the template.
- The checks, templates, references, the README and `CONTEXT.md` name the file `glossary.md`.

Content valid under 0.37.0 fails until `terminology.md` is renamed `glossary.md` and `terminology` becomes `glossary` in the toctree of `index.md`.

## [0.37.0] - 2026-12-16

### Changed

- The glossary page is the Glossary. The H1 of `terminology.md` is "Glossary", and a page still titled "Terminology" fails with `menu: the H1 of terminology.md is 'Glossary' (found 'Terminology')`. The file name, the page's address and its `terminology-page` label are unchanged, so links to it and the `term` role keep working.
- The root toctree lists the Glossary and Contributing below the levels: `how_to_use`, then `a1/index` to `b2/index`, then `terminology` and `contributing`. A Glossary or Contributing entry above a level fails with `menu: top-level page 'terminology' comes before 'a1/index': move it below the last level`, and a missing one is told to go below the levels. How to use stays above them.
- The Introduction and Glossary templates, the How to use and Contributing templates, the page standard, the authoring and component references, the README and `CONTEXT.md` say so. Check messages and code summaries call the page the Glossary page.

Content valid under 0.36.0 fails until two edits are made: retitle `terminology.md` to `# Glossary`, and move `terminology` (and `contributing`, when the Coursebook has it) below the last level in the toctree of `index.md`.

## [0.36.0] - 2026-12-15

### Changed

- Under a theme that draws an eyebrow, the short line above a page's title (`html_theme = "daisyui"`, sphinx-daisyui 0.5.0 or later), the HTML build shows `target-title:` as the page's eyebrow, above the H1, and draws no subtitle under it. The eyebrow carries the title's language as its `lang` attribute (`de` under an English H1, `en` under an H1 in the language taught): the theme writes it without one, and the build adds it when the page is written. A page that sets `eyebrow:` in its front matter keeps its own, and its `target-title:` stays the subtitle under the H1. The subtitle is still added to every doctree and only the HTML writer leaves it out, so HTML and LaTeX builds can share one doctree directory. LaTeX and every other theme draw the subtitle under the H1 as before.
- `ol_target_title_eyebrow` in `conf.py` overrides the choice: `True` always uses the eyebrow in HTML, `False` never does, and `None` (the default) uses it when the theme is daisyui.
- The page standard, the writing rules, the how-to template and `CONTEXT.md` say where the title in the other language is drawn.

Content valid under 0.35.0 stays valid: no page changes.

## [0.35.0] - 2026-12-15

### Changed

- `how_to_use.md` and `contributing.md` are optional top-level pages. A Coursebook without either one passes `ol check`, and the toctree of `index.md` doesn't list it. A Coursebook that has one is checked as before: it has its H1 and prose, and the root toctree lists it in the order how_to_use, terminology, contributing, above the levels. `index.md` and `terminology.md` are still required.
- The root toctree may not list an optional page that is missing: `menu: 'contributing' has no page contributing.md: remove it`.
- The Introduction, How to use and Contributing templates, the page standard, the README and `CONTEXT.md` say the two pages are optional.

The Introduction page's checks are unchanged. Content valid under 0.34.0 stays valid.

## [0.34.0] - 2026-12-14

### Changed

- A Situation page is a page type inside Topics, not a category (ADR 6). It sits in the topics group of its scene, `<level>/topics/<group>/<name>.md`, beside the packs of that field, and its `how-to:` front matter marks it: `ol validate` checks a page under `topics/` with `how-to:` against the Situation rules, and one without it as a word pack. A Situation page needs no running number in its file name. A page under `topics/` with `## What to listen for` and no `how-to:` fails with `OL-F11`, which names the missing list. `ol validate --type situations` still checks any page as one.
- A Situation's track is a topics track of its level, `<level>/topics/<name>`, without the group, as every topics track is: `:track: a1/topics/at-a-party`. Another level or category is warned about (`OL-A21`).
- The build finds Situation pages by their front matter anywhere under `topics/`. A how-to article lists every Situation page naming it under Related articles, ordered by level, then by the group's place in the level's topics index, then by the page's place in the group's index. Related articles keeps Situation pages in a group of their own, Situations, after How to, apart from the topics packs beside them.
- A link to a missing label that names its level is a typo only for a label of the same level. `[...](#a1-topics-at-the-doctors)` beside an A2 page labelled `a2-topics-at-the-doctors` is a wanted A1 page, not a broken link (`OL-L6`), in `ol validate`, `ol wanted` and the build.
- A how-to article named by a Situation page in any topics group drops its When to use it notice (`OL-S100`), as it did for a page under `situations/`.
- The Situation page template, the level index, Introduction and category index templates, the authoring rules, the page standard, the README and `CONTEXT.md` describe Situation pages in topics. ADR 2 notes that ADR 6 supersedes its category and track address.

### Removed

- The `situations` category. A level lists five categories, how-to, grammar, writing, vocabulary and topics, and a page under `<level>/situations/` fails with `OL-S84`, which says where Situation pages live. A `situations/` directory is a menu error, like any other unknown category directory.
## [0.33.0] - 2026-12-14

### Added

- Table notes, on every page type. A table cell may end with a superscript digit typed as the character (¹ ² ³), and the table is then followed directly by one short paragraph per note, each starting with the same digit: `¹ *Sich freuen auf* is for something still to come.`
- `OL-C46`: a cell that ends in a superscript digit has its note under the table.
- `OL-C47`: a note starts with a digit that ends a cell of the table straight above it, once. A note with anything between it and its table, a note with no matching cell and a second note for one digit fail.
- `OL-A20`: every `audio-examples` block on a vocabulary or topics pack sets `:display: inline`, so the track's lines are drawn on the page under the table. The vocabulary and topics templates set it, and `specs.yml` records it as `track_display: inline` for both. A situation's track keeps the default.

### Changed

- `OL-S71` accepts a table's notes between the table and the track in a vocabulary or topics pack's `## The words`, and `OL-C26` accepts them under a table in a tab. Any other block there still fails.
- The components page, the page standard, the authoring rules, the README and the audio block template describe table notes and the inline pack track. `OL-C3` is unchanged: footnotes (`[^1]`) still fail, and the `sub` and `sup` roles are still not components.

A vocabulary or topics pack whose track has no `:display: inline` was valid under 0.32.0 and now fails `OL-A20`: add the option to its `audio-examples` block.

## [0.32.0] - 2026-12-14

### Changed

- Writing rule `OL-W29` now counts a table cell, in the header or the body, as a keyword being on the page, on every page type. Each phrase in `html_meta.keywords` appears in a body sentence or a table cell. A vocabulary page has no prose, only its table and its track, so its keywords appear in the table. The page standard says the same.

### Removed

- The `ol validate` finding `OL-W29: the keyword '...' appears only in a table cell`. A keyword found only in a table cell was the only case it reported, so no check is left for a script to run. A keyword that appears nowhere on the page is still left to review, as before.

No valid content becomes invalid: a page that passed 0.31.1 still passes, and a page whose keyword appears only in a table cell now passes too.

## [0.31.1] - 2026-12-14

### Changed

- Writing rule `OL-W30` now reads: give tracks to the presenters they suit where possible, and never write a first-person line that clashes with what a presenter's profile says. A line the profile doesn't mention is fine, and nobody extends a profile to fit an example. Gendered forms still fit the speaker. The authoring rules, the audio-examples block and writing templates, and ADR 0001 say the same, and no longer ask authors to add details to a presenter's profile to make a line fit.

No check changes: content valid under 0.31.0 stays valid.

## [0.31.0] - 2026-12-06

### Added

- The `audio-examples` block takes a `:display:` option that says how a Coursebook page shows its examples. `sheet`, the default when the option is absent or empty, keeps them in the player and draws nothing on the page, as every block does today. `inline` draws them on the page directly under the block's head. A `:duplicate:` block may carry it too, since it says how this block shows and not what the track holds.
- A `:display:` that is neither `sheet` nor `inline` is refused as `unknown_display`, which `ol validate` reports under `OL-A2` like every other refusal. `Block.display` gives the value, and the Sphinx directive accepts the option.
- The writing template sets `:display: inline` on its track, since a letter or an email is read whole. The README, the authoring rules, the page standard and the block template describe the option.

### Fixed

- The writing template's track wrote each paragraph followed by its own translation, which makes every paragraph an example of its own, drawn and played apart. It now writes the whole text, then its whole translation, with a blank line between paragraphs, so the text is one example. A writing page written from the 0.30.0 template should be rewritten in this shape.

No valid content becomes invalid: a block without `:display:` reads as before.

## [0.30.0] - 2026-12-05

### Changed: checks that can fail content that passed 0.29.0 (breaking)

- A writing article runs Opening, `## Building blocks`, the `## Example: ...` sections, Summary and Related articles. Building blocks now comes before the first example, and a page with it after the examples fails as out of order (`OL-S45`).
- Each `## Example: ...` section of a writing article opens on a `:::{scene}`, then holds the note on why the text works, then the track (`OL-S105`).
- No page holds a block quote (`OL-C6`). The app draws a writing article's model text from its track, so the quote showed the text twice. In a writing article the message points at `:::{scene}`.

### Added

- The `scene` directive: one or two sentences, 50 words or fewer, on who writes to whom and why, or who is where. It has no title and no options, and holds its sentences and nothing else (`OL-C43` to `OL-C45`). It opens each Example of a writing article, and a situation article may set its scene with one before a track. Anywhere else it fails (`OL-C10`, `OL-S106`). The site draws it in italics, in the muted text colour, behind a thin rule in the border colour, so it reads as neither body text nor a notice.
- `## Building blocks` over 6 phrases is warned about (`OL-S107`): it holds the 4 to 6 frames a learner reuses, with … for their own content, not the model text cut into rows.

### Changed

- The writing template follows the new shape: Building blocks first, a scene, the note and the track in each example, and an example of `:mode: correspondence` for an exchange of messages. The page standard, the authoring rules and the components reference describe the same shape, and the components reference has an entry for the scene.

## [0.29.0] - 2026-12-04

### Added

- Every finding of `ol validate` starts with a code: a writing rule's ID where the check enforces one, as before (`OL-W26`), and otherwise the check's own code (`OL-S1` for a title over the word limit). The codes are in `ol/authoring/codes.yml`, in families for audio tracks (`OL-A`), bends (`OL-B`), components (`OL-C`), front matter (`OL-F`), the glossary (`OL-G`), index pages (`OL-I`), links (`OL-L`) and article structure (`OL-S`). `ol validate --list-codes` lists every code with its severity and summary, then the writing rules.
- A page bends any check by its code, `<!-- OL-S1 bent: reason -->`, not only a writing rule. A bend on a line of its own directly above a line of text bends that line only. A bend anywhere else bends the whole page, as before.
- A bend that hides no finding is warned about as stale (`OL-B4`).
- Every finding marks a line: a title finding the H1, a front matter finding its key, a block finding the block's first line, a finding about the whole page line 1.
- `ol validate --format gcc` prints every finding as `path:line:col: severity: CODE message`, and `--format json` as a JSON list, for editors and CI. The summary goes to standard error in both.
- `ol lsp`, a language server that publishes the findings of a page when it is opened or saved, with quick fixes that write the bend on the line or on the page. It needs the new `lsp` extra, `open-language[lsp]`.
- `docs/reference/linting.md` documents the codes, the bends and the editor setup, with a VS Code task and problem matcher for a language repository.

### Changed

- Every finding's message starts with its code, so a script that matched a message from its first word now finds the code there.
- The findings for an em dash, a stock phrase, a disclosure line, a hand-written navigation link and the line of an examples box give the line in the file. Before, they counted from the end of the front matter.
- The findings across pages (a track written twice) and the site menu's errors on a page can be bent like any other.
- The list of bends at the end of `ol validate` is headed "Bends", since it lists bends of any check.

## [0.28.0] - 2026-12-04

### Changed: checks that can fail content that passed 0.27.0 (breaking)

- A phrase table in any body section of a how-to article has two columns, `Phrase` and `Notes`. Before, only tables under `## Key phrases` were held to two.

### Changed

- When to use it on a how-to article is a titled notice, `:::{admonition} When to use it` with `:class: note`, after the opening paragraph and any Prerequisites, before the first H2. It holds a bullet list of links to the scene pages the goal arises in. Out of that place it fails, and any other category refuses the title as before. The old `## When to use it` section still passes, with a warning that points at the notice, and a how-to article no longer needs either.
- A how-to article no longer needs `## Key phrases`. Each body section is one function of the goal, opened by its phrase table and closed by its track. A page that still has `## Key phrases` passes as before.
- A how-to track in any mode other than `examples` is warned about: how-to tracks are `:mode: examples` with one presenter, and dialogues belong to the scene pages.
- The how-to template follows the new shape and names `german/a1/how-to/shops-and-services/order-food-and-drink.md` as its exemplar. Its Common mistakes name the rule that is broken, then give a short example, with any link inside the sentence. The page standard, the authoring rules, the components reference and ADR 2 describe the same shape.

### Added

- Writing rule OL-W39: headings are compact noun phrases, with no leading article and no possessive, and never name anyone.

## [0.27.0] - 2026-12-03

### Changed: checks that can fail content that passed 0.26.0 (breaking)

- No page has a heading titled "Hear it in practice", at H2 or H3, in any category. The app labels every track itself, so the heading fails with "'Hear it in practice' is no longer a heading: the app labels every track. Put the track at the end of the section it practises." This error fails a page even when the page is in the validate baseline.
- A vocabulary or topics pack is the title, `## The words` holding the table or tables followed by the track, and Related articles. The track closes `## The words`, after the last table, and nothing else stands in the section. A pack whose `## The words` does not end in its track fails. The pack track's length rules are unchanged.
- A grammar or how-to page needs a track in its body. A track closes the section it practises, and a track for the whole page closes the last body section, just before the Summary.
- Each `## Example: <Situation>` in a writing article ends in its track: the model text, the note, then the audio block. An Example section that does not end in an audio block fails, and a writing article has no H3s.
- A situation's dialogue, correspondence or passage block follows the lead, after the retired how-to-links box where a page still has one, and stands before `## What to listen for`. A situation has no H3s.

### Changed

- A grammar or how-to page no longer falls back on a `## Hear it in practice` section when no body section ends in a track, a writing Example no longer needs `### Hear it in practice`, and a situation no longer needs `## Hear it in practice`. The "has no H3 audio section" error is gone.
- The templates, the review rubric, the page standard, the authoring rules (whose `## Hear it in practice` section is now `## Tracks`) and the components reference describe where each track goes. ADR 2 and ADR 4 carry an amendment.

### Added

- Writing rules OL-W34 to OL-W38: no side topics and one home per topic, prose never re-reads a table, every reference names its target, a common mistake names the rule it breaks, and a heading subtitle only under a word of the language taught or a grammar term.

## [0.26.0] - 2026-12-02

### Changed: checks that can fail content that passed 0.25.0 (breaking)

- The lead holds no links. A link to another page of the Coursebook, written or wanted, or a `{term}`, `{ref}` or `{doc}` role in an article's first paragraph fails with "the lead holds no links: link the term at its first use in the body". A link off the site is not a page link and passes.
- The first-use rule for glossary terms reads the body after the lead. A term the lead uses is linked at its first use after it, often in the opening paragraph. Before, a term linked in the lead needed no second link.
- A category index whose shown toctree follows H2 sections puts the toctree at the end of the page, with a `:caption:` that names the list of articles.

### Changed

- A category index counts its opening sentences only before its first H2, or before its toctree when that comes first, and still holds one to three. After them it may give an overview in H2 sections, of prose, examples, tables and admonitions, a Summary among them. Before, every paragraph before the toctree counted, so an overview failed.
- A role mark written inside a word, such as the ending in ``ein{akk}`en` ``, draws flush with the letters beside it. The build gives a mark with a letter or digit straight before or after it the class `ol-mark--glued`, and the stylesheet draws it without horizontal padding or margin, so the word no longer reads as two. A mark set off by spaces or punctuation keeps its padding.
- The page standard, the authoring rules and the components reference describe the index overview and the lead without links, and say a heading subtitle goes only under a word of the language taught or a grammar term a learner would search for, never under a descriptive heading such as "What a case does".

- The page title's subtitle follows the rule of a heading's subtitle: it is in the other language from the H1. An H1 that opens on a word in the language taught, in italics or with a role, such as `# *sein* & *haben*`, gets an English subtitle from `target-title:`, drawn with `lang="en"`. Any other H1 gets one in the language taught, as before. The page standard, the components reference, writing rule OL-W7 and the glossary say so, and the check on `target-title:` names it the title in the other language.

## [0.25.0] - 2026-11-30

### Changed: checks that can fail content that passed 0.24.0 (breaking)

- The H3s under a topics pack's `## The words` run in the order Nouns, Verbs, Adjectives, and once The words splits into H3s, `### Nouns` comes first. A pack with Verbs above Nouns, or with H3s but no Nouns, fails. A single table with no H3 still passes.

### Changed

- A topics pack may hold a third table, `### Adjectives`, after Nouns and Verbs, where the field needs adjectives: colours, weather, signs such as *geöffnet* and *besetzt*. It takes the adjective pack's shape, `Adjective | Example`, the example a short full sentence with the adjective marked by its role. Its rows count toward the pack's words, so the 15 to 25 band covers every table together. Before, an `### Adjectives` H3 failed with "its H3s are Nouns, Verbs".
- The topics template, the page standard, the authoring rules and ADR 4 describe the Adjectives table.

## [0.24.0] - 2026-11-30

### Changed: checks that can fail content that passed 0.23.0 (breaking)

- A vocabulary or topics pack has no lead. Its page goes straight from the title to `## The words`, and any paragraph or other block between them fails.

### Changed

- A pack page no longer needs a lead paragraph, and a title followed straight by `## The words` no longer fails "H1 is immediately followed by a heading". The lead's word and sentence counts and the rule that the lead uses a keyword no longer apply to packs. Every other category keeps its lead and opening paragraph.
- The vocabulary template, the page standard, the authoring rules and ADR 4 give adjective tables as `Adjective | Example`: a short full sentence with the adjective marked by its role, such as ``Die Wohnung ist sehr {adj}`groß`.`` A table with an `Opposite` column still passes and still counts each row as two words, but it is no longer the documented shape.
- The vocabulary and topics templates and the review rubric drop the lead.

## [0.23.0] - 2026-11-30

### Changed: checks that can fail content that passed 0.22.0 (breaking)

- A vocabulary or topics pack's sections are `## The words`, `## Hear it in practice` and `## Related articles`. The words holds the word table and nothing else, and Hear it in practice holds the track and nothing else. A pack whose track stands under its table in The words fails.
- A column of a word table stacks a translation in every filled cell or in none. A column that stacks some cells and not others fails.

### Changed

- A topics pack may split The words into `### Nouns` and `### Verbs`, one table under each.
- Pack counts are warnings, never errors. A series pack of other than 10 words is warned about, and a topics pack outside 15 to 25, nouns and verbs together. A closed set's count is not checked. A row with an `Opposite` column is two words.
- A pack's track has no maximum. Under 20 lines is a warning. The 12 to 30 count of other tracks is unchanged.
- A word table may stack a translation in a column after the first: a noun's plural, an adjective's opposite. A cell is left empty where a form does not exist, and a column may hold an example sentence with a marking role.
- A heading the templates name, such as Hear it in practice, is never read as the language taught, so its "in" no longer asks for italics.
- The vocabulary and topics templates, the page standard, the authoring rules and ADR 4 give the agreed layouts: verbs as `Infinitiv | Perfekt | Präteritum`, with Präsens after the infinitive only for separable and irregular verbs, nouns as `Singular | Plural`, prepositions as `Preposition | Example` and adjectives as `Adjective | Opposite`. Topics are about 20 nouns and verbs taught by association, and verb tracks run about six lines a verb.

## [0.22.0] - 2026-11-30

### Added

- An inline `ol-examples` box may hold one short dialogue instead of single sentences, where one sentence cannot show the point. `:mode: dialogue` and `:presenters:` with two slugs open it, and each of its 2 to 4 lines starts with its presenter's slug and a colon, as in a `dialogue` track. Marking roles work as in any box. The box carries the class `ol-examples-dialogue` as well, and each line keeps its presenter, so a line plays the recording of the same sentence said by the same presenter in a track on the page.
- `ol validate` and the build fail a dialogue box that does not name two presenters, has fewer than 2 lines or more than 4, has a line without a listed presenter's slug, or leaves a presenter silent. `:mode:` on an `ol-examples` box takes only `examples` and `dialogue`.
- `ol.blocks.Box` reads an `ol-examples` box's mode, presenters and lines, and lists its problems.

## [0.21.0] - 2026-11-30

### Changed: checks that can fail content that passed 0.20.0 (breaking)

- Every page has a label on the line above its title, `(a1-grammar-cases-dativ)=`: its path when first written, with hyphens, plus `-page` for a page at the top of the repository (ADR 5). A page without one fails, and the message gives the label.
- A link to a page names its label, `[the dative](#a1-grammar-cases-dativ)`. A link by path fails, and the message gives the label to use. A wanted page is a link to a page-shaped label no page has yet.
- `related:` in the front matter is retired and fails, in `ol validate` and the build. `## Related articles` is the page's own last section and holds only the `related-articles` directive, one label on each line. A label no page has, or the page's own, stops the build.
- The retired `situations` and `how-to-links` boxes fail on a page with the `related-articles` directive.

### Added

- `ol migrate` moves a language repository to labels, label links, the `related-articles` directive and the `subtitle` directive in one pass. `--dry-run` reports without writing. A second run changes nothing, and anything it cannot move is printed as a line to check.
- The `subtitle` directive gives an H2 or H3 a subtitle in the other language, drawn like the page title's and pulled up under its heading, with the language set for a screen reader. A heading that opens on a word in the language taught gets an English subtitle.
- A marking role may carry a note, ``{verb}`möchte <conjugated, second place>` ``. The word becomes a button that shows the note in a popover. Other builders draw the word alone, and the PDF gives the note as a footnote.
- The role named by the language's code, ``{de}`möchten` ``, marks words in the language taught inside English prose, with their language and in italics.
- An inline `ol-examples` box may stand after the opening paragraph, before the first H2.
- `CONTEXT.md` defines title, subtitle, lead, opening paragraph, label and Related articles.

### Changed

- The counts of the page standard are warnings: words in the lead and opening paragraph, H2s, H3s, free notices and important notices. Every other check is unchanged.
- A track may close any H2 or H3 section except the top of the page, the Summary and Related articles (OL-W9).
- A section may hold several notices. The limit of one free notice for each section is removed.
- Common mistakes is optional in a grammar article, and may stand in the Summary or the last body section.
- The Summary holds Key points and at most one notice of each other kind.
- OL-W10 is retired: a heading may repeat a track's title.
- The explanation paragraph is called the opening paragraph, in messages and the docs, and has no minimum length.
- `ol wanted --format json` keys each wanted page by `label`.
- The templates carry the label line and the Related articles section.

## [0.20.0] - 2026-11-29

### Added

- A sixth category, `topics` (ADR 4). A topics pack holds the words of one field, mainly nouns, titled by the field and numbered per topic: "Family 1", `family-1`. It has its own template, `topics-article.md`, the same page and word-table rules as a vocabulary pack, and the sidebar name Topics. A level lists it after vocabulary, and Related articles groups topics pages after vocabulary pages.
- A pack of other than 10 words is warned about, in vocabulary and topics. The error for a pack under 10 or over 20 words stays.
- `closed_sets` under `vocabulary` in `specs.yml` lists the series learned whole: `accusative-prepositions`, `dative-prepositions` and `two-way-prepositions`. A pack of a closed set holds the whole set, so only the maximum of 20 words applies to it, and its title gives no ranks.
- A pack title may carry its ranks or its pack number. A vocabulary pack gives the ranks its pack number stands for, "Regular verbs: Top 10" for `regular-verbs-1` and "Regular verbs: 11 to 20" for `regular-verbs-2`. A topics pack, and a closed set from its second pack, may end in its pack number. Ranks or a number that do not match the file name fail, and any other number in a title still fails.

### Changed: checks that can fail content that passed 0.19.0 (breaking)

- A vocabulary or topics pack page is minimal (ADR 4): the title, a lead of one sentence, `## The words` and Related articles. The lead is one sentence of 8 to 30 words, in place of one or two of 20 to 50, and an explanation paragraph after it fails. `## Summary` is no longer required, and a Summary, Hear it in practice or any other section fails.
- `## The words` holds the word table and, directly under it, its track, and nothing else.
- The word table has one to four columns. The first holds the word with its stacked translation, and a stack role in any other column fails. The other columns hold the word's forms under their own headers, such as `Infinitiv | Präsens | Präteritum | Perfekt`, and the Notes column is no longer required.

### Changed

- The vocabulary and topics templates, the authoring rules, the page standard and the review rubric describe the minimal pack page.
- Vocabulary packs are series: words that share one rule of the language, in frequency order, continuing across levels (ADR 4). `vocabulary-article.md`, the authoring rules, the page standard and the review rubric say so. Theme packs move to `topics`.
- The authoring rules drop "a theme that cannot fill a pack with words at its level waits for a higher level". A pack that runs short is filled from beyond the level's word list.

## [0.19.0] - 2026-11-27

### Changed: checks that can fail content that passed 0.18.0 (breaking)

- A keyword in `html_meta.keywords` that appears only in a table cell, and nowhere else on the page, fails (OL-W29). Say it in a sentence.
- A line of prose that discloses how the audio or the cast was made, such as "AI voices" or "fictional presenters", fails (OL-W31). The app says so.
- When `open-language.yml` sets `register_tabs:`, as in `register_tabs: [Formal (Sie), Informal (du)]`, a tab set whose labels name a register uses exactly those labels in that order (OL-W8). The finding cites the language's own rule that narrows OL-W8, such as DE-W1, when it has one.

### Added

- Every finding that enforces a writing rule starts with the rule's ID, as in `OL-W26: em dash on line 12`. Tagged so far: OL-W3, OL-W7, OL-W8, OL-W9, OL-W10, OL-W11, OL-W13, OL-W17, OL-W23, OL-W24, OL-W26, OL-W27, OL-W29, OL-W31 and OL-W32. The IDs are read from `docs/reference/writing-rules.md`, which now ships inside the package, and from the language repository's `standards/writing-<code>.md`. A check that cites an ID neither file defines raises, and a test fails.
- A page may bend a writing rule with `<!-- OL-W8 bent: reason -->`. The rule's findings on that page are dropped, bending a global rule also bends the language rules that narrow it, and `ol validate` and `ol check` list every bend at the end of their output. A bend of an undefined rule, or with no reason, fails. The build removes bend comments, and any other HTML comment still fails.
- `ol review-tier --pr N` works out the content review a pull request into a language repository needs: trivial, small or full, from its diff and its author's GitHub user id. With `--post` it sets the commit status `content-review` on the head commit, success for trivial and pending otherwise, and writes a comment saying in words what is needed.
- `ol review-status --pr N --verdict pass|fail --tier small|full --report FILE --model M` posts a review's verdict as the `content-review` status on the head commit and the report as a comment. It refuses a review below the tier needed, a stale `--sha`, and a full review by the writer's model.
- `docs/reference/content-review.md` describes the tiers, their limits and the workflow a language repository runs.

### Changed

- The messages for em dashes and hand-written navigation links use a colon where they had a spaced hyphen.

## [0.18.0] - 2026-11-26

### Changed: three rules that can fail content that passed 0.17.0 (breaking)

- A phrase table whose Notes cells are all empty fails. Phrases with nothing to note go in an `ol-examples` block, where they also play. A cell with only a dash counts as empty. The word table of a vocabulary article is exempt.
- A heading whose text is a track's `:title:` or `:title-en:` fails. The audio block draws its own title, and a track's title stays out of the sidebar and the page contents.
- In a how-to article, `## Hear it in practice` takes no H3s. The rule that an H3 there names its track is removed from grammar and how-to: a track now closes the section it practises (below). Situations keep their H3s for two versions of one scene.

### Added

- `target-title:` in an article's front matter holds the goal or topic in the language taught, one line of text. The build draws it straight under the H1 as `<p class="ol-target-title" lang="…">`, and in the PDF as a subtitle. It is not a heading, so no contents list names it. A how-to article without it is warned about. Any article may have one.
- The `culture-note` directive, `:::{culture-note}`, draws a notice titled "Culture note", of class `ol-culture-note`, in a violet no other notice uses, on the site and in the PDF. It may stand anywhere in the body of a how-to, grammar or writing article. It holds 80 words or fewer, an article has at most 3, it takes no title or options, it holds no other notice, and it does not count toward the free notices. A `## Culture note` heading is warned about, pointing to the directive.
- A track may close any body section of a grammar, how-to or vocabulary article: one or more audio blocks as the section's last blocks. `## Hear it in practice` is required only when no body section ends in a track. A track in the middle of a section fails.
- Wanted pages. A link in the text to a page that does not exist yet fails nothing: the build draws its text as `<span class="ol-wanted">` and logs it, and `ol validate` reports it as information. The source never changes: once the page is written, the next build draws a live link with no edit to the linking page. A link names a page when its path ends in `.md`, or has no file suffix and holds a `/`. The new `ol wanted` command lists each wanted page with the pages that link to it, `ol wanted --format json` writes the same list as JSON, and `ol check` prints it in its own section and still passes. `related:` stays strict: an entry that names no page still stops the build.
- A missing page close to a page that exists is a broken link, not a wanted page: an error in `ol validate` and a build warning, "broken link to X, did you mean Y?". Close means a page in the same directory whose file name is one letter away (two for a name of six letters or more), or a page of the same file name in another directory, `index` aside. `ol wanted` leaves these out.
- Every link has its own text. A link with empty text, `[](…)`, to a page not written yet is an error in `ol validate` and a build warning. One to a page that exists is warned about in `ol validate`.
- The first use of a listed term is also linked when its sentence links to an article of the Coursebook, the article that covers the term. The text of a link to an article is itself a linked use. The docs put an article link before the glossary.
- A common mistake may end with a link to the article that explains it, "(learn more in [Text](…))", which may name a wanted page.
- `ol/docs/_static/page-parts.css` styles the target-language title, the culture note and wanted pages, and the site stylesheet imports it.

### Changed

- A Prerequisites or hand-written Related articles link with its own text is no longer an error: links in those lists follow the same rule as every other link. The templates and docs write every link with its own text.
- The explanation paragraph is optional in a how-to article. When present it states the one idea that organises the page and never previews the sections below. Grammar, writing and vocabulary still need it.
- The shared term list, `ol/authoring/glossary-terms.yml`, holds grammar jargon only. Removed: adjective, future tense, noun, past tense, plural, present tense, question word, singular, tense, verb and word order. A `{term}` link to one of them still resolves where the glossary has an entry.
- The how-to template carries `target-title:`, an optional second paragraph, a culture note and a track at the end of a body section, and marks Hear it in practice as needed only when no section ends in a track. The page standard, the components page, the authoring rules, `specs.yml` and the review rubric describe the new frame. The page standard and the authoring rules describe wanted pages, and that reviewers triage each one before merge: accept it, and the page is queued, or drop the link.

## [0.17.0] - 2026-11-25

### Changed: Related articles are written in front matter (breaking for mixed pages)

A page that has both `related:` and a hand-written `## Related articles` section, or `related:` and a `situations` or `how-to-links` box, now fails `ol validate`, and the build warns about the first. The two boxes are retired: where a page has Related articles drawn from the front matter, a box draws nothing. A page that keeps only its hand-written section, or only a box, passes with a warning to move to `related:`. See ADR 3.

- A how-to article that a situation names no longer carries the box or `## When to use it`: the situations are listed under Related articles. A situation no longer needs `:::{how-to-links}`. A how-to article no situation names keeps `## When to use it`.
- The article templates carry `related:`, `skills:` and `tags:` and no Related articles section or box.

### Added

- `related:` in an article's front matter lists page paths without `.md`, relative to the page's folder or from the root with a leading `/`. The build draws them as the last section, Related articles, with a group for each kind of page in the order how to, situations, grammar, writing, vocabulary, and "More" for the rest. A page of another level is followed by its level badge. An entry that names no page, ends in `.md` or is not a string stops the build. `ol validate` checks each entry exists, is not the page itself, and follows the rules for Related articles: no neighbour in the toctree of a flat category, no article of the same subcategory.
- The links the Situations and How to boxes drew are drawn in the same section: a how-to article links the situations that name it, and a situation links the how-to articles it names.
- `skills:` in a level page's front matter lists the level's skills, each with an `id`, a `kind` of `know` or `can`, and a `text`, drawn by the new `:::{skills} know` and `:::{skills} can` directives under the page's two sections. The limits on bullets apply to the texts. A level page with hand-written bullets passes with a warning to move them into `skills:`.
- `skills:` in an article's front matter names one or two skill ids of its level page. `ol validate` reports an unknown id and a list of more than two, and warns about an article with none.
- `track-tags.yml` at a repository's root lists the allowed tags under `grammar:` and `themes:`. When it exists, every block that writes a track needs `:tags:` from the list, and an article's `tags:` front matter must be a list from it. An article with no `tags:` is warned about. A `:duplicate:` block needs no tags.

## [0.16.0] - 2026-11-23

### Added: Situations, a fifth category

A situation article is one everyday scene, heard: a conversation at a party, at the checkout, at a hotel desk. It shows a how-to goal reached and teaches nothing itself (ADR 2). A level lists its categories in the order how-to, situations, grammar, writing, vocabulary, and the sidebar names the new one Situations.

- `situations-article.md` is its template, and `specs.yml` holds its rules under `types.situations`. A situation has a lead that sets the scene, the `:::{how-to-links}` box, `## Hear it in practice` with one `dialogue`, `correspondence` or `passage` block (or two, each under an H3, for two versions of one scene), `## What to listen for` with two to four bullets, and optional Related articles. It has no tables, examples boxes or titled notices. A dialogue has 6 to 20 lines.
- A situation names the one to three how-to articles it puts to use in its front matter, under `how-to:`, at its level or below. `ol validate` checks each one exists.
- A how-to article that a situation names carries `:::{situations}` after its explanation in place of `## When to use it`. A how-to article no situation names keeps the section, so content that passed 0.15.0 still passes.
- The Introduction shows a card for each category the first level has, rather than exactly four.
- The review rubric gains `situation-at-level`.

- The directives `situations` and `how-to-links` draw the two boxes from the situations' front matter, each as a titled list of page links with the level badge after a page of another level. The Situations box lists situations by level, then in the order of the level's `situations/index`. A how-to article is written again when the situations naming it change, so a new situation shows on the pages it names without a fresh build. A box that would link nothing warns. `ol.docs.audio_examples` loads them, so a language repository's `conf.py` needs no change.
- `link-boxes.css` styles both boxes in the violet accent, in light and dark mode. The shared stylesheet imports it. An app that draws the pages in its own theme links it next to `marks.css`.

## [0.15.0] - 2026-11-21

### Changed: the Introduction has no button (breaking)

The "Start with A1" button under the Introduction's lead is withdrawn. A page has no buttons: `button-ref` is no longer a component, so `ol validate` reports it on any page, the Introduction included. Before a language repository pins this version, delete the `button-ref` block from its `index.md`. The Introduction's template, the page standard and the components page follow.

## [0.14.0] - 2026-11-17

### Changed: every block names its presenters, and has a mode (breaking)

Content that passed 0.13.0 fails this version until it is moved. Before a language repository pins it:

- Give every `audio-examples` block that writes its track `:presenters:`, the slug of the presenter who says it, or several slugs separated by commas. A duplicate block takes none.
- Replace `:multiline:` with `:mode: passage`. `:multiline:` is withdrawn and is now an unknown option.
- Rewrite every `:::{div} ol-examples` box as `:::{ol-examples}` with `:presenters: <slug>` on the line under it. sphinx-design's `div` refuses options it does not know, so the box is now a directive of its own, `ol-examples`, which `ol.docs.audio_examples` loads. It is still drawn as a `div` of class `ol-examples`.
- Remove `presenter:` from front matter. The field and its check are withdrawn: a page never names a presenter.

A block's `:mode:` says how its examples are read and spoken: `examples` (the default), `pairs`, `dialogue`, `passage` or `correspondence`. The README describes each one's body and how many presenters it takes. The reader gives the app `Block.mode`, `Block.presenters` in the order listed, and for each example `Example.presenter` and `Example.group`. `Block.multiline` is gone. `PageExamples.read` gives each example its box's presenter. The new refusals are `unknown_mode`, `missing_presenters`, `bad_presenters`, `bad_pair`, `presenter_not_listed` and `presenter_silent`. `sentence_twice` now applies to `examples` blocks only. `unknown_presenter` is defined for the app to report, and listed in `Refusal.APP_ONLY`. The template, the samples, the README, `CONTEXT.md` and the authoring rules follow, and ADR 1 records the design.

## [0.13.0] - 2026-11-15

### Added: the level role, drawn in the level's colour

``{level}`B1` `` draws a level as a small badge in that level's colour, the colour of the level's album covers: A1 #eeb849 and B1 #79b3a8 with dark text, A2 #a4563a and B2 #496695 with light text. The colours are defined once, in `ol/levels.py` (`LEVEL_COLOURS`), and the role writes them on the badge, so the badge has its colour wherever the HTML is drawn. A level other than A1 to B2 is a build warning. `ol.authoring.menu.LEVELS` now comes from `ol.levels`.

### Added: `marks.css`, the role styles on their own

The grammar marks and the level badge moved out of `stylesheet.css` into `ol/docs/_static/marks.css`, which `stylesheet.css` imports. A site that draws a coursebook in its own theme links `marks.css` alone and gets the marks without the Sphinx theme's styles. Its dark colours apply under any `html[data-theme]` ending in `dark`. The unused `.ol-level-a1` to `.ol-level-b2` classes and their `--level-*` variables are gone.

### Added: the components a page is built from

`ol validate` now holds every page to [the components](docs/reference/components.md) and the Components section of the page standard:

- Only the listed directives and roles. The roles are `stack`, `term`, `level`, `bdg-light` and the language repository's marking roles, read from `custom_roles` in its `conf.py`. How to use and Contributing may also use the interface roles, such as `kbd`, and are now checked too.
- Card grids only on index pages and the Introduction, the button only on the Introduction, the glossary only on Terminology, tabs only in grammar and how-to articles, a block quote only in writing articles, and no toctree in an article.
- No footnotes, struck-through text, highlighted spans, abbreviations or paragraphs of bold text alone, such as `**Examples:**`.
- Notices: `note`, `tip`, `important` and `warning`, and an `admonition` only as Prerequisites (`note`), Common mistakes (`caution`) or Key points (`note`). An article holds at most 3 free notices, 1 per H2 section and 1 `important`. A free notice is 60 words or fewer, and no notice holds another.
- No collapsible, an element that opens and closes on a click: no `dropdown` directive, no notice with `:class: dropdown` and no `<details>`, anywhere on a page. This replaces the check that only Hear it in practice was never collapsed.
- A level badge follows a link to a page of another level and names that level. A register badge holds `informal`, `formal` or `colloquial`, in a Notes cell.
- A tab set: one per article, 2 or 3 tabs with labels of 3 words or fewer, every tab holding a phrase table or every tab an example block, and nothing else.
- A card grid is `::::{grid} 1 1 2 2` with `:gutter: 3`, and each card links a page with `:link-type: doc`, takes that page's title, has no header, footer or picture, and holds one sentence of 15 words or fewer.
- Related articles and Prerequisites write each link with empty text, `- [](/a1/grammar/cases/akkusativ.md)`, followed by ``{level}`A1` `` when it goes to another level.

### Changed: the Introduction, level pages and category indexes show cards

- The Introduction has a primary button under its lead, "Start with A1", linking the first level's page. Its Levels and Categories sections are card grids: one card per level, its sentence 20 words or fewer, and four category cards, 25 words or fewer.
- A level page hides its toctree, which `ol validate`'s menu check now requires, and adds `## Categories` before Additional reading: a card per category, linking the toctree's pages in its order.
- A category index whose toctree lists subcategories hides it and shows a card per subcategory in the same order. A flat category index and a subcategory index show their toctree and have no cards.

The templates from `ol templates` show the new shapes.

This is a breaking change. Pages written to the old shapes, with named Related articles links, collapsibles or an unlisted directive or role, now fail `ol validate`. Run `ol validate --write-baseline` once on adopting this version to cover them until they are rewritten. The menu errors for a level toctree that is not hidden are not covered by the baseline.

## [0.12.0] - 2026-11-09

### Changed: the Concepts category is now How to

The category directory `concepts/` is now `how-to/`, and its index's H1 and sidebar name is "How to". `ol validate`, `ol templates` and the menu checks use the new name everywhere: a level index lists `how-to/index` first, and the Introduction's Categories list starts with `[How to](a1/how-to/index.md)`. The article template is now `how-to-article.md`.

A how-to title finishes the phrase "How to ...", so it opens on a verb in its base form, such as "Order food and drink" or "Introduce yourself". `ol validate` reports a title whose first word ends in -ing, such as "Ordering food and drink", or is a word that cannot be a verb, such as "The" or "Your". The five-word limit still applies.

How-to articles are read in any order. The category is no longer marked as ordered, and the templates and the page standard no longer ask its index to describe a suggested sequence.

This is a breaking change. A repository with a `concepts/` directory now fails `ol validate` until the directory is renamed `how-to/`, its index's H1 is "How to", its tracks are renamed to match and the level indexes and Introduction link the new paths.

### Added: the licence notice in every page's footer

Every page of a coursebook built with the shared layout now ends with: "Text © Open Language, licensed under CC BY-SA 4.0. Audio recordings are not covered by this licence: all rights reserved, no use for AI training." CC BY-SA 4.0 links to the licence. A language repository gets it by keeping `ol/docs/_templates` on its `templates_path`, as the language repositories already do. A JSON build carries only each page's body, so a site serving one draws its own notice.

### Added: the shared term list

`ol/authoring/glossary-terms.yml` now lists the grammar terms a coursebook in any language needs, such as `noun`, `verb` and `subject`. Every listed term must have an entry on a language repository's Terminology page, and the first use of each in an article's prose must link to it. Language-specific terms stay on the repository's own `glossary-terms.yml`.

This is a breaking change. A repository whose Terminology page lacks those entries, or whose article uses a listed term with no link, now fails `ol validate`. Add the entries and links, or on adopting this version run `ol validate --write-baseline` once, and the baseline covers those pages until they are fixed.

### Changed: no table has a translation column

`ol validate` now reports an error on a table of any category when a header cell holds `English`, `Translation` or `Meaning` as a whole word, in any position, such as `Core meaning`. Before, this fired only when another header named the language taught or a word such as `Word` or `Phrase`, so tables such as `Formal | Informal | English` passed. The translation goes under its phrase with the `stack` role, and anything else goes in a Notes column.

A header cell after the first may no longer be empty either, so a translation cannot sit in an unnamed column, as in `Singular | | Plural | |`. The first cell of a table of forms in grammar may still be empty.

A language repository adds the words its own headers use under `translation_headers` in `open-language.yml`, for example `translation_headers: [Bedeutung]`.

This is a breaking change. A page with such a column now fails `ol validate` until the column is gone, or until the page is in the baseline.

## [0.11.0] - 2026-11-02

### Changed: articles in a subcategory do not link each other

`ol validate` now reports an error when Related articles links another article of the same subcategory, a directory below a category such as `a1/grammar/articles/`. The directory already says the two belong together, and the subcategory's index links them all. Remove the link, and leave the section out if nothing remains. An article may still link articles outside its subcategory, and its own subcategory's index. In a subcategory this rule covers the toctree neighbour check, which now applies to flat category directories only, such as `b1/grammar/` or `a1/concepts/`. Pages that link this way now fail until the link is removed.

## [0.10.0] - 2026-11-01

### Changed: a term linked in the lead counts for the explanation

A term linked in the lead paragraph no longer has to be linked again in the explanation paragraph, so the same term is not linked twice two paragraphs apart. A term whose first use is in the explanation is still linked there. The "first use of the term" error now covers this case, and the separate "the explanation paragraph uses the term" error is gone.

### Added: a heading for each track under Hear it in practice

In grammar and concepts, a `## Hear it in practice` section with more than one audio block may put each block under its own H3 naming the track, so on-this-page reaches it. `ol validate` accepts these H3s when the section has several blocks, every block has an H3 and each H3 holds one block. They count towards the limit of 6 H3. The review rubric gains `track-heading`, which asks whether each H3 names its track. Vocabulary and writing are unchanged.

## [0.9.0] - 2026-11-01

### Added: paragraphs in a `:multiline:` block

A blank line inside a `:multiline:` example is now a paragraph break, in the text and in its translation, and it is kept on the page and in `Example.sentence` and `Example.translation` as one empty line. A blank line after the translation still ends the example when the next line is text, so every block that was valid before reads exactly as it did. A blank line between a text and its translation is allowed and means nothing. Blocks without `:multiline:` are unchanged.

## [0.8.2] - 2026-11-01

### Changed: the render check opens every built page

`ol check` now opens every page of the built site at a 360 pixel viewport, not a sample of articles, including the search and index pages Sphinx generates. A table or code block scrolling inside its own box still does not count. The check adds about a minute to a site of 230 pages. The `render.articles_per_type` setting in `specs.yml` is gone, and `ol.authoring.render.built_pages` replaces `sample_pages`.

## [0.8.1] - 2026-11-01

### Fixed: a link's text is not a use of a term

`ol validate` counted a listed term in a link's text as its first use, and asked for the `term` role there, where a link cannot hold one. The usual case is a Related articles entry that names another page, such as `[A1 > Grammar > The verb sein](/a1/grammar/sein.md)`. The text of a link is now exempt, and the page standard says so.

## [0.8.0] - 2026-11-01

### Changed: `ol check` holds every page to the page standard

`docs/reference/page-standard.md` sets the shape of every page, and every rule it tags V, M or B now has its check. This breaks most existing pages. On adopting this version, run `ol validate --write-baseline` once, and the baseline covers them until they are migrated. Menu errors are never baselined.

- `ol validate` now reads the top-level `index.md` and `terminology.md` as well as the level directories.
- Articles: lead and explanation lengths, the place of Prerequisites, title and heading limits, table columns and headers, an error on a column for the language taught next to one for its translation, sentence and paragraph limits, and the sections of each category in order. Article sections are declared under `sections` in `specs.yml`, which replaces `required_headings`.
- Level overview and Introduction pages are checked part by part. A category index opens with one to three sentences, and every index page removes the on-this-page navigation.
- These were warnings and are now errors: an `html_meta.description` over 160 characters, a heading that addresses the reader, and a Related articles link to a toctree neighbour.
- Grammar articles hold the Common mistakes admonition in the last body section, not in Summary.
- The menu step fails a `:numbered:` toctree on any page, a root toctree that is not hidden, and a category index whose H1 or sidebar title is not the bare category name.

### Added: the glossary

The Terminology page is now the glossary, written in `{glossary}` directives, and Sphinx's `term` role links to it. A technical term is any word on `ol/authoring/glossary-terms.yml`, which ships empty, or on a language repository's own `glossary-terms.yml`. `ol validate` fails a listed term with no entry or with two, an entry that is not one sentence and one example, and an article whose first use of a listed term is not linked. A build fails on a `{term}` the glossary does not hold. A glossary entry's name in the language taught, written `Noun : Nomen`, shows in brackets after the term.

### Added: the render check

`ol check` opens every top-level and index page and a sample of articles at a 360 pixel viewport after the build, and fails if a page scrolls sideways. A table or code block scrolling inside its own box does not count. A language repository needs the new `render` extra, `open-language[render]`, and a Chrome on the machine or Playwright's Chromium. `--skip-build` skips this step too.

### Changed: the templates follow the standard

Every template now has the standard's shape, and there is a new `vocabulary-article.md`. The stylesheet wraps a long word in a heading or the next-page link, so these no longer push a page wider than a phone.

## [0.7.0] - 2026-11-01

### Added: a page's plain examples can be read and spoken

`ol-examples` blocks stay as they are written, and these additions let them be heard:

- A page can name who speaks its `ol-examples` blocks with `presenter:` in its front matter, a presenter's slug. `ol validate` fails a value that is not a slug.
- `ol.docs.page_examples.PageExamples.read(doctree)` reads a built page's blocks into `ol.blocks.Example` values, as the reader sees each sentence: roles and emphasis gone, typographic quotation marks in. A block holding anything but sentences and translations gives none.
- `ol.blocks.BlockReader.spoken(text)` gives a sentence from a page's Markdown with its roles and emphasis removed.

### Changed: a sentence given twice in an `ol-examples` block fails

This breaks a page that repeats a sentence within one block, compared as it is spoken. `ol validate` names the block and the sentence. Remove one of the two.

## [0.6.0] - 2026-11-01

### Added: the `stack` role shows a phrase with its translation beneath

`ol.docs.roles` now provides the `stack` role: ``{stack}`Guten Morgen | Good morning` ``. It works in a table cell, a list item and a paragraph, and renders in the html, dirhtml and json builders. Phrase tables can drop the translation column: `| German | English | Notes |` becomes `| Phrase | Notes |`, so they fit a phone. Inside a Markdown table write the separator as `\|`. A text without ` | ` shows unstacked and warns with the page and line. The shared stylesheet styles the new `ol-stack` classes. The concepts and writing templates and the authoring rules use two-column phrase tables.

## [0.5.0] - 2026-10-20

### Changed: every language repository has the same top-level pages

This breaks language repositories with other top-level pages, or without one of these. The menu check now holds the top level to exactly four pages, in this menu order (#21):

| File | H1 |
|---|---|
| `index.md` | Introduction |
| `how_to_use.md` | How to use |
| `terminology.md` | Terminology |
| `contributing.md` | Contributing |

- Each page exists, has exactly that H1, and has at least one paragraph of prose below it.
- Any other `.md` at the top level fails. `README.md` and `AGENTS.md` are still never read as pages.
- The root toctree lists `how_to_use`, `terminology` and `contributing` in that order, then the levels. Any other top-level entry fails, and so does a missing one.

`ol templates` adds one template for each page: `introduction.md`, `how-to-use.md`, `terminology.md` and `contributing.md`. A new language starts from them.

To bring a repository into line, give each of the four pages its H1 and a paragraph of prose, list them in order in `index.md`, and move the content of any other top-level page into one of them.

## [0.4.0] - 2026-10-20

### Changed: every language repository builds the same menu

This breaks language repositories whose menu differs. `ol validate` without files, and so `ol check`, now checks the site menu, the toctrees of the top-level `index.md` and of each level index (#18):

- The top-level `index.md` is the Introduction page: its H1 is "Introduction". Its toctree lists the other top-level pages (`how_to_use`, `terminology`, `contributing`, ...) in any order, then the levels. No top-level page comes after a level.
- The levels are `a1/index`, `a2/index`, `b1/index` and `b2/index`, in that order. There are no levels above B2, so a `c1/` or `c2/` directory fails. Every level directory has an `index.md` listed in the menu, and a level index marked `orphan: true` fails.
- Each level index lists only `concepts/index`, `grammar/index`, `writing/index` and `vocabulary/index`, in that order. A level may leave a category out. Any other category directory under a level, such as `topics/` or `situations/`, fails.
- The menu holds nothing else: no external links, no other entries and no second toctree in these pages. A toctree inside an HTML comment is not read.

A menu error is never covered by `.ol-validate-baseline`. Each error names the file and says what to move or remove.

To bring a repository into line, move the top-level pages above the levels in `index.md`, list every level from A1 to B2, remove `orphan: true` from the level indexes, and move the articles in any other category into one of the four.

### Removed: the topics and situations categories

The `topics` and `situations` templates and their rules in `specs.yml` are gone, since the menu has no place for them. An article under `topics/` or `situations/` now fails, and the error says to move it into one of the four categories. Vocabulary articles replace topics, and material about understanding a scenario goes in a concepts article. The level index template lists the four categories in menu order.

## [0.3.0] - 2026-10-20

### Changed: a language repository keeps its pages at the top level

This breaks language repositories that keep their pages under `docs/`. `ol` now reads a repository's pages from its top level, where `conf.py` sits next to `open-language.yml`, and no longer looks in `docs/`.

- `ol check` and `ol docs` build the top level into `_build/html`.
- A page's level, category and name come from its path below the top level (`a1/grammar/dativ.md`), and site-root links (`/a1/grammar/dativ.md`) resolve from there.
- Paths in `.ol-validate-baseline` and in reports have no `docs/` prefix.
- `_build`, `.venv`, `.github`, `README.md` and `AGENTS.md` at the top level are never read as pages.

To move a repository, move everything under `docs/` to the top level, change `Path(__file__).parent.parent` to `Path(__file__).parent` in `conf.py`, add `_build`, `.venv`, `.github`, `README.md` and `AGENTS.md` to its `exclude_patterns`, and remove `docs/` from each line of `.ol-validate-baseline`.

`Language.docs_root` is the working directory unless `OPEN_LANGUAGE_DOCS` is set. `BlockCollection.from_docs` takes `exclude`, names directly under the root that are not pages. `ol validate` without `--workspace` takes the nearest folder above a file that holds `open-language.yml` as its workspace.

## [0.2.0] - 2026-10-19

### Changed: a track's address always gives its name

This breaks language repositories that write `:track: level/category`. A `:track:` value now has to be `level/category/name`. With only a level and a category, the block is refused as `bad_address`. Before, the page's file name was taken as the track's name, so renaming or moving a page, or adding a second block to it, quietly changed which track a block named.

For each block whose `:track:` gives two parts, add the page's file name as the third. `:track: a1/concepts` on `docs/a1/concepts/greetings.md` becomes `:track: a1/concepts/greetings`. The block then names the track it named before.

The article templates write all three parts. `BlockReader.address()` no longer takes the page.

## [0.1.0] - 2026-10-19

The first release.

### Changed: the audio-examples block takes the form the Open Language app reads

This breaks existing language repositories. For each `audio-examples` block:

- Replace `:album:` and `:name:` with `:track: level/category/name`. With only `:track: level/category`, the track's name is the page's file name.
- Remove `:voice:`, `:spotify:` and `:youtube-music:`. Each is now refused as `unknown_option`.
- Where a second page shows a track another page writes, give that block `:track:` and `:duplicate:` and nothing else, apart from `:tags:` if wanted.
- Give each sentence of a block once. Two sentences that differ only in spacing or emphasis are refused as `sentence_twice`.

`ol validate` refuses a block with a code for each problem (`unknown_option`, `bad_address`, `missing_examples`, `duplicate_writes`, `sentence_twice`, `written_twice`, `orphan_duplicate`), and reads every page of `docs/` for the last two.

### Added

- Contributor documentation: glossary, constitution and standards.
- Pre-commit hooks and Dependabot configuration.
- Authoring rules page (`docs/reference/authoring-rules.md`) for the rules a script cannot check and the rubric does not ask about.
- Review rubric items for category fit, Prerequisites, Related articles, the placement of "Hear it in practice", the lead paragraph, hedging, which language goes where, and layout.
- `ol validate` checks the rules below. Content that breaks one fails the check, so an author has to change it (or record it in `.ol-validate-baseline`):
  - No TODO or FIXME note in an article or index. Delete it.
  - No CEFR level and no category prefix ("Grammar:") in an article's title. Remove it from the H1.
  - No "References", "Additional reading", "Further reading" or "See also" section in an article. Move the links under Related articles, and external reading to the level index.
  - No hand-numbered headings ("## 1. Form"). Drop the number.
  - At most three links in a Prerequisites admonition. Keep the ones the article cannot be read without.
  - "Hear it in practice" is never collapsed in a dropdown. Remove the dropdown.
  - A vocabulary pack's word table has 10 to 20 words. Split or fill the pack.
  - A writing or vocabulary file name ends in a running number (`email-formal-1`, `at-the-beach-1`). Rename an unpublished article; record a published one in the baseline, because published file names never change.
- `ol validate` warns when Related articles links the article just before or after this one in its category index's toctree. Remove the link: the page footer already has it. This is a warning for now and becomes an error in a later version.
- `ol.blocks`, the public reader of the block and its refusals, which the app uses too.
- Sample blocks in `ol/authoring/samples/`, each marked accepted or refused, loaded with `ol.blocks.load_samples()`.
- A tags option, `:tags:`.

### Removed

- `ol audit`, and the audit step of `ol check`. Blocks no longer name an album, so there is nothing to check an `album.yml` against. The `album.yml` template and the album checks in `ol validate` are gone with it.
- `ol.docs_source`. Read blocks with `ol.blocks` instead.
- Streaming links on the rendered block.
