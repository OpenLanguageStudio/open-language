# Open Language

The vocabulary of this package: the words to use in issues, commit messages,
test names, docstrings and documentation.

The Open Language app reads the same pages this package checks, and the two
share these words. Where the code still carries an older name, the entry says
so. The entry is the word to use, and the code is what changes.

## What the package works on

**Coursebook**:
The learning material for one language, built from that language's repository.
There is one Coursebook per language, and nothing may assume German is the only
one.

**Language repository**:
The repository holding one language's pages, such as `german`. It installs this
package and runs `ol check`. The code and the README still call it a
"workspace" (`Language`, `.ol-validate-baseline`, the `--workspace` handling);
those names change as the code is touched.
_Avoid_: workspace.

**Coursebook author**:
Someone who writes a language repository's pages.

**Article**:
One page of a Coursebook that teaches one thing, written from the template for
its category. An article has a level and a category, which come from its path:
`<level>/<category>/<name>.md`.
_Avoid_: lesson, page (when the article itself is meant).

**Category index**:
The `index.md` that lists a category's articles for one level. Its H1 is the
category's name, such as "How to".

**Level**:
A CEFR level, written in lower case in paths: `a1`, `a2`, `b1`, `b2`. There
are no levels above B2.

**Category**:
A directory of a level, which decides the template of the articles in it:
`how-to`, `grammar`, `writing`, `vocabulary`, `topics`. A level lists them in
that order, and no other. The sidebar shows each by its name: How to, Grammar,
Writing, Vocabulary, Topics.

**Section**:
A part of the Coursebook beside the levels, such as the citizenship test pages.
A language repository declares each one in `open-language.yml` under
`sections:`, by its directory, with its title. The section's pages sit in
groups, `<section>/<group>/<name>.md`, and are held to the rules of topics
pages, read as B1. Its tracks are addressed `<section>/topics/<name>`
(ADR 7).

**Situation page**:
A page type inside the `topics` category: one everyday scene, heard, such as a
conversation at a party. It sits in the topics group of its scene,
`<level>/topics/<group>/<name>.md`, beside the packs of that field. It shows a
goal reached and teaches nothing itself; it names the how-to articles it puts
to use in its front matter (`how-to:`), and that list marks it as a Situation
page. Its track is `<level>/topics/<name>`. See ADR 2 and ADR 6.
_Avoid_: situation category, scenario, role play (for the page).

**Pack**:
An article of the `vocabulary` or `topics` category: a table of its words (10
in a series, about 20 in a topic) and a long track that uses every one. Its file name ends in its pack number,
such as `regular-verbs-2` or `family-1`. See ADR 4.
_Avoid_: word list, lesson (for the article).

**Series**:
The words of one rule of the language, such as regular verbs or the dative
prepositions, taught as `vocabulary` packs in frequency order across levels.
A pack's title gives its ranks: "Regular verbs: 11 to 20".

**Closed set**:
A series learned whole, such as a set of prepositions. Its pack holds every
member, however many, and its title gives no ranks. The closed sets are listed
under `closed_sets` in `specs.yml`.

**Topic**:
A word field, nouns and verbs that come up together (with adjectives where the field needs them), taught as `topics` packs
of about 20 words, numbered per topic: "Family". A topic names a field, never a scene.
_Avoid_: theme pack, situation (for the field).

**Menu**:
The site's navigation, built from the toctree of the top-level `index.md` and of
each level index. The top-level `index.md` is the Introduction page. Its toctree
lists How to use, then the levels from A1 to B2, then any sections in the
order `open-language.yml` declares them, then the Glossary and Contributing.

**Top-level page**:
One of the four pages a Coursebook may have at its top level, in menu order:
Introduction (`index.md`), How to use (`how_to_use.md`), Glossary
(`glossary.md`) and Contributing (`contributing.md`). Every Coursebook has the
Introduction and the Glossary; How to use and Contributing are optional. There are
no others.
_Avoid_: navigation, sidebar (when the toctrees are meant).

**Template**:
The Markdown file in `ol/authoring/templates/` that an article of a category is
started from. A template and the rules for its category in `specs.yml` change
together.

**Label**:
A page's stable name, written as a MyST target on the line above its title,
`(a1-grammar-articles-artikel)=`. It is the page's path when first written,
with hyphens, and never changes when the page moves. Links and Related articles
name a page by its label.
_Avoid_: anchor, slug (when the page's label is meant).

**Title**:
A page's H1, in English, or opening on words of the language taught in italics
when they are the page's subject, as in *sein & haben*.

**Subtitle**:
A heading's line in the other language, drawn under it: the page title's from
`target-title:`, an H2's or H3's from the `subtitle` directive. Under a theme
with an eyebrow (sphinx-daisyui), the page title's is drawn above the title, as
its eyebrow, instead. A heading that
opens on a word in the language taught gets an English subtitle, any other
heading one in the language taught.

**Lead**:
The first paragraph under the title: what the page covers, in one or two
sentences. A vocabulary or topics pack has none, since its title says what it is.

**Opening paragraph**:
The paragraph after the lead that states the page's one idea. A how-to article
may leave it out, and a pack has none.
_Avoid_: explanation paragraph, second paragraph.

**Related articles**:
The last section of a page: the pages a reader may want next, listed by label in
the `related-articles` directive and drawn grouped by kind.

## What a learner hears

**Track**:
One lesson in sound: a spoken title followed by its examples in order. A track
is identified by its language, level, category and name.

**Address**:
A track's level, category and name within its language, such as
`a2/grammar/nebensatz-mit-weil`. A section's track takes the section in place
of the level, such as `citizenship/topics/elections`. It is what an `audio-examples` block names a
track by. An album is never part of it.

**Block**:
An `audio-examples` directive on an article. A block with examples writes its
track: its examples are the track's examples.
_Avoid_: listening block, audio block.

**Presenter**:
A person whose voice says a track's examples. A block that writes its track
names its presenters with `:presenters:`, and the first speaks the track's
spoken title. Each example is said by one presenter, worked out from the
block's mode. An examples box names its one presenter the same way.
_Avoid_: speaker, voice (when the person is meant).

**Mode**:
How a block's examples are read and spoken: `examples`, one model sentence
after another; `pairs`, a question and its answer; `dialogue`, a conversation;
`passage`, a connected text one presenter says in full; `correspondence`,
messages sent back and forth. A pair, an exchange or a message thread is the
example's group.

**Display**:
How a block's examples are shown on a Coursebook page: `sheet`, the default,
keeps them in the player and draws nothing on the page; `inline` draws them on
the page directly under the block's head.

**Duplicate block**:
A block that shows a track another block writes. It carries `:duplicate:` and
the track's address, and it writes nothing.
_Avoid_: alias, reference, link.

**Example**:
One sentence in the language being taught, together with its translation. It is
the unit a track is made of.
_Avoid_: phrase, line, audio example.

**Sentence**:
The spoken text of an example, in the language being taught. Use it only when
the text itself is meant, as opposed to the translation.

**Translation**:
An example's meaning in English. It is never spoken.

**Tag**:
A word that says what a track is about, such as `dativ`. "Dativ" and "dativ"
are one tag.

## Checking

**Page standard**:
`docs/reference/page-standard.md`: the shape of every page, and which check
holds each rule.

**Writing rules**:
`docs/reference/writing-rules.md`: the judgement calls every coursebook follows,
numbered `OL-W1` onwards. A language repository adds its own in
`standards/writing-<code>.md` (`DE-W1` onwards). IDs are never renumbered or reused.
A check that enforces a rule starts its message with the rule's ID.

**Bend**:
A writing rule a page sets aside on purpose, marked beside the place with
`<!-- OL-W8 bent: reason -->`. The rule's findings on that page are dropped, the
bend is listed in the output of `ol validate`, and the build removes the comment.

**Content review**:
The review a pull request into a language repository needs before it merges:
trivial (none), small (a fast model) or full (a strong model that did not write
it). It is the commit status `content-review`. See
`docs/reference/content-review.md`.

**Glossary**:
The Glossary page's entries. A term on a term list has exactly one, and an
article links it with the `term` role.

**Check**:
A rule a script can measure, run by `ol validate` or `ol check`. A check fails
with an error, or warns.

**Refusal**:
A block the checks reject, with a code naming why. The app reads blocks with the
same code, so a block this package refuses is one the app will not show.

**Baseline**:
The list in `.ol-validate-baseline` of older articles that fail the checks and
are known to. It only shrinks.

**Review rubric**:
The questions in `ol/authoring/review-rubric.yml` for what a script cannot
judge: level, correctness, teaching value and plain language. Each is answered
pass, concern or fail.

## Terms deliberately not used

**Workspace**:
See language repository.

**Lesson**:
Says neither article nor track. Use whichever is meant.

**Speaker**:
A person who says an example is always a presenter.
