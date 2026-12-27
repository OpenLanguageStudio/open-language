# Components

The parts a Coursebook page is built from, how to write each one, and where it goes. Keep it open while writing a page, next to the template for the page's type.

A Coursebook page is MyST Markdown, built by Sphinx with sphinx-design, and the Open Language app draws it in the site's theme. The app's kitchen sink shows every element Sphinx and sphinx-design offer, as they look on the site: build it with `uv run python manage.py build_docs kitchen_sink` in the app repository and open `/kitchen-sink/` on the development server. Most of what it shows is for software documentation. A Coursebook page uses the components on this page and nothing else.

This page shows how to write each component. How many a page may hold, and where, are rules, and rules live in [the page standard](page-standard.md#components) only. Each entry below links to its rule.

## At a glance

| Component | Write it as | Use it for |
|---|---|---|
| Italics | `*der Hund*` | A word of the language taught, inside English prose or a heading. |
| Bold | `**den**` | The part of a form that changes: an ending, the corrected word in a mistake. |
| Marking role | ``{akk}`den` `` | The grammatical job of a word in an example sentence. The language repository lists its roles. |
| Stacked phrase | ``{stack}`Guten Morgen \| Good morning` `` | A phrase with its translation beneath it, in a table cell or a list. |
| Glossary term | ``{term}`accusative` `` | The first use of a listed technical term in an article's prose, when no article covers it. |
| Page link | `[the accusative](#a1-grammar-cases-akkusativ)` | A link to another page by its label, or to a page not written yet, always with its own text. |
| Language taught | ``{de}`möchten` `` | Words in the language taught inside English prose, named by the language's code. |
| Heading subtitle | `:::{subtitle} W-Fragen` | A heading's subtitle in the other language, straight under an H2 or H3. |
| Related articles | `:::{related-articles}` | The labels of the pages a reader may want next, under `## Related articles`. |
| Level badge | ``{level}`A1` `` | The level after a link to a page of another level, in that level's colour. |
| Register badge | ``{bdg-light}`informal` `` | A register in a Notes cell. |
| Example block | `:::{ol-examples}` with `:presenters:`, and `:mode: dialogue` for one short exchange | Example sentences with their translations, beside the explanation, or one exchange of 2 to 4 lines between two presenters. |
| Audio block | `:::{audio-examples}` | A track, at the end of the section it practises. |
| Situations box (retired) | `:::{situations}` | Folded into Related articles. Remove it. |
| How to box (retired) | `:::{how-to-links}` | Folded into Related articles. Remove it. |
| Skills list | `:::{skills} can` | On a level page, the skills of one kind, drawn from the front matter. `know` or `can`. |
| Notice | `:::{tip}` and three others | A fact set apart from the text: a nuance, a memory aid, a trap. |
| Titled notice | `:::{admonition} Common mistakes` | Prerequisites, Common mistakes and Key points, and When to use it on a how-to article. No other title. |
| Culture note | `:::{culture-note}` | A short, concrete note on how people live with the language. How-to, grammar and writing. |
| For readers of one language | `:::{for-readers} es` | A sentence, paragraph or list item only readers of that reading language need, which a translation cannot add. |
| Scene | `:::{scene}` | One or two sentences on who writes to whom and why, or who is where. It opens each Example of a writing article, and may set the scene on a situation article. |
| Phrase table | Markdown pipe table | Phrases with something to note, two columns. |
| Forms table | Markdown pipe table | A paradigm: forms by gender, person or case. Grammar only. |
| Table note | `¹` at the end of a cell, then `¹ The note.` under the table | One short point about one cell of a table, on any page. |
| Tabs | `::::{tab-set}` | One set of phrases in two or three versions: *du* and *Sie*, spoken and written. |
| Card grid | `::::{grid} 1 1 2 2` | The way into the pages below an index page. Index pages and the Introduction only. |
| Toctree | `` ```{toctree} `` | The menu. Index pages only. |

The full list, which `ol validate` holds a page to:

- **Directives:** `ol-examples`, `audio-examples`, `note`, `tip`, `important`, `warning`, `admonition` (the three titles only), `culture-note` in how-to, grammar and writing, `scene` in writing and situation articles, `skills` on level pages, `situations` on how-to articles and `how-to-links` on situation articles (both retired: see below), `tab-set`, `tab-item`, `grid`, `grid-item-card`, `toctree`, `glossary` on the Glossary page, and `for-readers` anywhere.
- **Roles:** the language repository's marking roles, `stack`, `term`, `level` and `bdg-light`; on How to use and Contributing also `kbd`, `guilabel`, `menuselection`, `file`, `command` and `samp`.

## Inline

### Italics and bold

Italics mark a word of the language taught: *der*, *weil*, *Konjunktiv II*. Bold marks the part of a form that changes, so the eye finds it: Ich sehe **den** Mann. Bold is never used to stress an English word, and a paragraph made of nothing but bold text is never used as a label (see [Example blocks](#example-blocks)).

### Marking roles

A role marks the grammatical job of one word or one phrase in an example sentence, and the site colours it. The roles a language uses are listed in its repository's `AGENTS.md` and its `conf.py` (`custom_roles`). Mark only the teaching focus of the sentence:

```markdown
Ich gebe {dativ}`dem Kind` {akk}`den Ball`.
```

A marking role may carry a note, in angle brackets after the word: ``{verb}`möchte <conjugated, second place>` ``. The reader taps or clicks the word to see the note in a popover, and a keyboard reaches it too. A sentence read from the page holds the word alone.

### Language taught

Words in the language taught inside English prose are written with the role named by the language's code, ``{de}`möchten` `` in German. The build marks them with that language, so a screen reader says them in the right voice, and draws them in italics.

### Stacked phrase

`stack` shows a phrase with its translation beneath it. The separator is ` | `, written `\|` inside a table:

```markdown
| Phrase | Notes |
|---|---|
| {stack}`Die Rechnung, bitte. \| The bill, please.` | To the server, at the table. |
```

### Glossary term

``{term}`accusative` `` links a term to its entry on the Glossary page, and ``{term}`accusative case <accusative>` `` writes another form of it. Use it when no article covers the term. The glossary holds grammar jargon and terms of the language taught that a general reader would not know. An everyday word, such as "question word", needs no link. The [authoring rules](authoring-rules.md#the-glossary) give the entry format.

### Page links

Every link has its own text, the words the sentence or the list needs:

```markdown
- [The accusative](#a1-grammar-cases-akkusativ)
```

A link names the page by its label, the name on the line above the page's title, never by its path, so it keeps working when the page moves. Inside a sentence the link is the words that name the page's subject: `the [accusative case](#a1-grammar-cases-akkusativ)`. A link with empty text, `[](…)`, is warned about, and is an error when its page does not exist. Link in the text, at the point where the reader needs it, and to an article before the glossary: a link to the article that covers a term, in the sentence that first uses it, is the term's link.

A link may name a page that is not written yet, by the label it will have: its intended path with hyphens, `#<level>-<category>-<file-name>`. It is a wanted page. Add no marker: the source never changes. Until a page with that label exists, the build draws the link's text as plain text (`<span class="ol-wanted">`), and once the page is written the next build draws a live link, with no edit to this page. `ol wanted` lists every wanted page with the pages that link to it. A missing label a letter or two from one that exists is a broken link: "did you mean …?". Use a wanted link for depth only: the page teaches its goal without it, and a reviewer accepts or drops each one before merge. Related articles takes pages that exist, and nothing else. A link off the site is written in full, with its text: `[Goethe-Institut: A1 Wortliste](https://...)`. External links appear only under a level page's Additional reading.

### Badges

A badge is a small label. A Coursebook page uses two kinds:

```markdown
- [Relative clauses](#b1-grammar-relativsaetze) {level}`B1`

| {stack}`Hallo! \| Hi!` | {bdg-light}`informal` |
```

`level` names a level, after a Related articles or Prerequisites link to a page of another level. It is drawn in that level's colour, the same colour as the level's album covers, so a level looks the same on a page, on a cover and in the app. `bdg-light` holds a register in a Notes cell: `informal`, `formal` or `colloquial`, and is neutral. No other badge colour is used: a green or red badge would read as right or wrong. [Rule](page-standard.md#badges)

## Blocks

### Example blocks

Example sentences sit in an `ol-examples` block, a definition list: the sentence, then its translation on the next line after `: `. Its first line under the opening is `:presenters:` with the slug of the one presenter who says every sentence in it. A box without it is refused. The section's heading and the block's own look say what it is, so no `**Examples:**` line goes above it.

```markdown
:::{ol-examples}
:presenters: emilia
Ich sehe {akk}`den` Turm.
: I see the tower.

Wir nehmen {akk}`die` Straßenbahn.
: We take the tram. (feminine, unchanged)
:::
```

Where one sentence cannot show the point, such as a question with *welcher* answered with *dieser* in a shop, the box holds one short exchange instead. `:mode: dialogue` goes above `:presenters:`, which names the two presenters by slug. The box has 2 to 4 lines. Each opens with the slug of the presenter who says it and a colon, as a line of a `dialogue` track does, and each is followed by its translation after `: `. Both presenters say at least one line. Marking roles work as in any other box. `:mode:` takes only `dialogue`, or `examples`, which is the same as giving none.

```markdown
:::{ol-examples}
:mode: dialogue
:presenters: emilia, deniz
emilia: {article}`Welchen` Käse möchten Sie?
: Which cheese would you like?
deniz: {article}`Diesen` Käse, bitte.
: This cheese, please.
:::
```

A dialogue box is drawn like the lines of a dialogue track, with who says each line, and like any other box it has no player: no Play all, no track header and no translations button. Each line plays when it is pressed, as a sentence of any box does.

A sentence in a box plays the recording of the same sentence said by the same presenter in a track on the same page, when a track there says it. The sentence is compared as it is spoken, with its roles and emphasis gone. In a dialogue box each line is matched on its own, with the presenter who says that line, so the two lines of an exchange may come from two tracks. A sentence no track on the page says gets a recording of its own. `ol validate` warns about each such sentence (OL-W21), since a sentence copied from a track line reuses its recording; bend the warning where a sentence shown only in the box is the point, such as a contrast with the track's line or a box on an index page, which has no track.

`ol validate` fails a dialogue box that does not name two presenters, has fewer than 2 lines or more than 4, has a line that does not open with a slug, a slug `:presenters:` does not list or a presenter who says nothing, and a `:mode:` other than `examples` or `dialogue`. The build reports the same problems.

[Rule](page-standard.md#the-six-categories), and the README of this package for what is spoken.

### Audio block

`audio-examples` writes or shows a track. In grammar, how-to, vocabulary and topics a track closes the H2 or H3 section it practises: it is the section's last block, and two tracks may close one section. The top of the page, the Summary and Related articles take no track. A track for the whole page closes the last body section, before the Summary. No heading is titled "Hear it in practice": the app labels every track. The block draws its own title, and a heading may repeat it. The block's options are in the README of this package and in `ol/authoring/templates/audio-examples-block.md`. It stands at the top level of the page, never inside a tab, a notice or any other block: a track is read only from the top level, so one inside another block is never extracted. `ol validate` fails a block inside another (`OL-A23`). It opens and closes with colons, `:::{audio-examples}` and `:::`, as every component but the toctree and the glossary does. A block fenced with backticks or tildes draws on the page but is never extracted, so it has no audio, and `ol validate` fails it (`OL-A24`).

A directive inside another, such as a tab inside a tab set, opens and closes with fewer colons than the one around it: `::::{tab-set}` around `:::{tab-item}`. With the same number, the outer directive ends at the inner one's closing fence, and everything below is misread. `ol validate` fails a directive that opens with as many colons as the one around it, or more (`OL-C48`).

`ol-examples` and `audio-examples` are two directives on purpose. A box beside an explanation and a page's track are different things, and neither switches into the other on an option. Underneath they share one list, `ol/docs/example_list.py`: it reads a definition list as sentences and translations, gives each sentence in the form that identifies it, and draws the list. `audio-examples` adds the track's header, its translations button and the handling of a track that another page writes.

### Situations and How to boxes (retired)

The two boxes are folded into Related articles. The build draws a how-to article's situations, and a situation's how-to articles, under `## Related articles` from the situations' `how-to:` front matter, so no page writes a box. A page with the `related-articles` directive that still holds one fails, and a page without it is warned about. See [Related articles](page-standard.md#related-articles).

### Heading subtitles

An H2 or H3 may carry a subtitle in the other language, drawn like the page title's and pulled up close to its heading. The `subtitle` directive stands straight under the heading, with the subtitle as its argument:

```markdown
## Question words

:::{subtitle} W-Fragen
:::
```

A heading that opens on a word in the language taught, in italics or with a role, such as `## *möchten*`, gets an English subtitle. Any other heading gets one in the language taught. A subtitle goes only under a heading that is a word of the language taught, or a grammar term a learner would search for in the other language, such as *sein* (be) or Separable verbs (*Trennbare Verben*). A descriptive heading, such as "What a case does", has none. The page title's subtitle, `target-title:` in the front matter, follows the same rule: `# *sein* & *haben*` takes `target-title: to be & to have`, and `# Introduce yourself` takes `target-title: Sich vorstellen`. The build sets the language for a screen reader. No contents list names a subtitle. Anywhere else the build warns, and a strict build fails.

### Related articles

`## Related articles` is the last section of a page and holds only the `related-articles` directive, one label on each line:

```markdown
## Related articles

:::{related-articles}
a1-grammar-verbs-sein-und-haben
a1-how-to-choose-between-du-and-sie
:::
```

The build draws the list grouped by kind of page, each link with the page's title. [Rule](page-standard.md#related-articles)

### Skills

A level page lists its skills once, under `skills:` in its front matter, and draws them with the directive: `:::{skills} know` under "What learners know" and `:::{skills} can` under "What learners can do". It takes no options and no body. The build writes a bullet list of the text of every skill of that kind, in front-matter order. [Rule](page-standard.md#level-overview-page)

### Notices

A notice sets one fact apart from the text. Each of the four kinds has one meaning and its own colour, so the reader knows what a box holds before reading it:

| Kind | Colour on the site | Holds |
|---|---|---|
| `note` | Blue grey | A fact that explains: background, a nuance, why a form is as it is. |
| `tip` | Green | A way to remember a form, or a shortcut. |
| `important` | Gold | The one rule of the page a learner must not miss. |
| `warning` | Orange | A trap: a false friend, a register blunder, a form that looks right and is not. |

```markdown
:::{tip}
Masculine nouns that end in *-er* for a person, such as *der Lehrer*, keep that ending in the plural.
:::
```

Three notices have fixed titles and fixed kinds. Prerequisites opens an article, Common mistakes closes its body, and Key points is the summary. A how-to article has a fourth, When to use it (`note`), after the opening paragraph and before the first H2, holding a bullet list of links to the scene pages the goal arises in:

```markdown
:::{admonition} Prerequisites
:class: note
Before reading this article, make sure you are comfortable with:
- [The definite article](#a1-grammar-articles-bestimmter-artikel)
:::

:::{admonition} Common mistakes
:class: caution

- *\*Ich sehe der Mann.* → Ich sehe **den** Mann: a masculine direct object takes *den*.
- *\*Wo kommst du?* → **Woher** kommst du?: origin takes [*woher*](#a1-grammar-questions-w-questions).
:::

:::{admonition} Key points
:class: note

- Three genders: **der**, **die**, **das**.
:::
```

Each common mistake is one line: the wrong form in italics after an asterisk, the linguist's mark for a form no speaker uses, an arrow, the right form with the changed word in bold, then a colon and one clause of reason, as in `*\*Ich komme von England.* → Ich komme **aus** England: origin takes *aus*.`. When another article explains the rule, the word the reason explains links to it. The link may name a page not written yet. Never strike a wrong form through: a screen reader reads struck text aloud as if it were right.

A culture note is a notice of its own, with the fixed title "Culture note" and a violet no other notice uses. It stands anywhere in the body of a how-to, grammar or writing article, where it fits, and never under a `## Culture note` heading. It holds 80 words or fewer, an article has at most 3, and it does not count toward the free notices. It takes no title and no options:

```markdown
:::{culture-note}
At work, Germans often give only their surname: *Müller*, with a handshake.
:::
```

`hint`, `caution`, `attention`, `danger`, `error`, `seealso`, `todo` and the version notes never appear. `hint` and `caution` repeat `tip` and `warning`. `danger` and `error` say something cannot be undone, which nothing in a language course is, and a red alarm box makes a learner anxious about a slip that costs nothing. [Rule](page-standard.md#notices)

### For readers of one language

A page is written once, in English, and translated into each reading language the app offers with a catalog per page, `locale/<code>/LC_MESSAGES/<page>.po`. A translation replaces one heading, paragraph, list item or table cell, so it cannot add anything. What only readers of one language need goes in a `for-readers` block that names the language by its code:

```markdown
::::{admonition} Key points
:class: note

- *Sein* is irregular: *bin*, *bist*, *ist*, *sind*, *seid*, *sind*.

:::{for-readers} es
- Un solo verbo para *ser* y *estar*.
:::
::::
```

The build for that reading language shows the block's content in its place, with nothing around it, so a list in it carries on the list above it. The English build leaves it out, and so does the build that collects the strings to translate, so its text never reaches a catalog. It takes one code or several (`es fr`). Inside a notice, give the notice's fence one more colon than the block's. Write it in the reading language. It is for a point the reading language raises, such as German *sein* being both Spanish *ser* and *estar*, never for text that should be in every version of the page.

A language repository loads it by adding `"ol.docs.for_readers"` to `extensions` in its `conf.py`.

### Scene

A scene sets the situation in one or two sentences, 50 words or fewer: who writes to whom and why, or who is where. It has no title and no options, and it holds its sentences and nothing else: no list, no notice, no other directive.

```markdown
## Example: The heating is broken

:::{scene}
Julia shares a flat in Wedding. One cold November morning the heating stops, and she writes to the landlord, Herr Braun.
:::

The *Betreff* names the problem, so Herr Braun knows what it is about before he opens the email.

:::{audio-examples}
...
:::
```

In a writing article it is the first block of every `## Example: ...` section, followed by the note on why the text works and then the track. The app draws the model text from the track, so the page shows no other copy of it. A situation article may set its scene the same way, before its track. A scene stands nowhere else.

The site draws it set apart from the prose: italic, in the muted text colour, behind a thin rule in the border colour, with no box and no title, so it reads as neither body text nor a notice. A block quote is not used for it, or for anything else. [Rule](page-standard.md#writing)

### Tables

A table is a Markdown pipe table, so the checks can count its columns. A phrase table has two columns, Phrase and Notes, with the translation stacked in the first. It earns its place through its Notes column: a table whose Notes cells are all empty fails, and its phrases go in an example block instead, where they also play. A forms table, in grammar only, leaves its first header cell empty and names each row in the first column:

```markdown
| | Masculine | Feminine | Neuter | Plural |
|---|---|---|---|---|
| Nominative | der | die | das | die |
| Accusative | **den** | die | das | die |
```

A cell may end with a superscript digit, typed as the character itself (¹ ² ³), and the table is then followed directly by one short paragraph per note, each starting with the same digit:

```markdown
| Phrase | Notes |
|---|---|
| {stack}`Ich freue mich auf das Wochenende. \| I'm looking forward to the weekend.`¹ | With the accusative. |

¹ *Sich freuen auf* is for something still to come, *sich freuen über* for something already here.
```

The note stays next to the table it explains, so a reader on a phone never leaves the table to find it. `ol validate` fails a digit in a cell with no note under the table (`OL-C46`), and a note whose digit no cell of the table above ends with, a second note for one digit, or a note with anything between it and its table (`OL-C47`). Footnotes, which collect at the end of the page, are still never used.

The [page standard](page-standard.md#tables) holds the column limits.

### Tabs

Tabs show one set of phrases in two or three versions, of which a reader wants one: informal and formal, spoken and written, Germany, Austria and Switzerland. Each tab holds the same kind of thing, a phrase table or an example block. Formal and informal versions are labelled `Formal (Sie)` and `Informal (du)`, or the language's own, everywhere in the course. When a learner has to compare the versions, they go side by side in one table instead, because a tab hides the other side. Because a reader sees one tab at a time, each tab's example block is held to the example limits on its own, so every version can show all its forms.

```markdown
:::::{tab-set}

::::{tab-item} Formal (Sie)
:::{ol-examples}
:presenters: emilia
Wie heißen Sie?
: What's your name?
:::
::::

::::{tab-item} Informal (du)
:::{ol-examples}
:presenters: emilia
Wie heißt du?
: What's your name?
:::
::::

:::::
```

[Rule](page-standard.md#tabs-and-hidden-content)

## Index pages

### Toctree

Every index page keeps its toctree, because the sidebar is built from it. A page that shows cards hides its toctree with `:hidden:`, so the reader does not see the same list twice. A flat category index shows its toctree as the list of its articles.

### Card grid

A card grid is the way into the pages below an index page. It is one column on a phone and two on a wider screen. A card's title is the target page's title, and its body is one plain sentence:

```markdown
::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} How to
:link: how-to/index
:link-type: doc

Everyday tasks, one per page: greeting, ordering, asking the way.
:::

::::
```

Cards have no header, no footer, no picture and no badge. [Rule](page-standard.md#card-grids)

## Page recipes

The [page standard](page-standard.md) gives every page's sections in order, and `ol templates` gives a starting file for each. These are the components each page is built from, top to bottom.

| Page | Built from |
|---|---|
| Introduction | Lead, `## How the course works`, `## Levels` as a card per level, `## Categories` as a card per category of the first level, `## Where to start` as a list, hidden toctree. |
| Level page | Lead, `## What learners know` and `## What learners can do` as skills lists, hidden toctree, `## Categories` as a card per category, `## Additional reading` as a list of external links. |
| Category index with subcategories | Lead, hidden toctree, a card per subcategory. |
| Flat category index, subcategory index | Lead, visible toctree. |
| Grammar article | Opening paragraphs, Prerequisites, form and use sections with forms tables, example blocks and a notice or culture note where one helps, each ending in its track where it has one, Common mistakes, the last body section closed by a track for the whole page where there is one, Summary with Key points, Related articles. |
| How-to article | `target-title:`, the lead and an optional opening paragraph, Prerequisites, the When to use it notice linking the scene pages, then one section for each function of the goal, each opening on its phrase table (or one tab set) and closing on its `examples` track, culture notes where they fit, Summary, Related articles. |
| Situation article | Lead, then one or two dialogue, correspondence or passage blocks, each after a scene where one helps, What to listen for as a list, Related articles. |
| Writing article | Opening paragraphs, Prerequisites, Building blocks as a phrase table of four to six frames, one to three Example sections each with a scene, its note and its track, Summary, Related articles. |
| Vocabulary article | The words as one word table and then the track, Related articles. |
| Topics article | The words as one to three word tables and then the track, Related articles. |

## Never used

Everything else in the kitchen sink stays out of a Coursebook page. This page calls an element that opens and closes on a click a collapsible element, or a collapsible. sphinx-design names its directive `dropdown`; that is the only place the word appears, because a dropdown means a menu. Most of it is software documentation. The rest fails a reader on a phone, or does a job another component already does.

| Element | Why not |
|---|---|
| Headings below H3 | A page that needs them is two pages. |
| Bullet lists nested more than one level, task lists | A list that deep is a table or two sections. |
| Definition lists outside an example block, field lists, option lists | They look like example blocks and are not spoken. |
| Block quotes | The app draws a writing article's model text from its track, so a quote of it shows the text twice. The situation an example is written in is a scene. |
| Epigraph, pull quote, highlights, line block | Decoration. A learner came for one problem. |
| Topic, sidebar, rubric, horizontal rule | A sidebar squeezes the text column to half on a tablet. The rest stand in for headings, which the on-this-page list cannot reach. |
| Footnotes, citations | They send a reader on a phone to the foot of the page and back. An aside goes in brackets or a note. |
| Abbreviations (`abbr`) | The explanation shows on hover, and a phone has no hover. A term goes in the glossary. |
| Highlighted spans (`.mark`), strikethrough, the `sub` and `sup` roles | Highlight is what a marked phrase looks like. Struck text is read aloud as if it were right. A table note is marked with a superscript digit typed as the character (see [Tables](#tables)). |
| Interface roles (`kbd`, `guilabel`, `menuselection`, `file`, `command`, `samp`) | They describe software. The How to use and Contributing pages may use them. |
| Inline code, code blocks, console, diff, Python sessions, reference entries | Software documentation. A word of the language taught is in italics, never in code. |
| Maths | No language page needs it. |
| `list-table`, `csv-table` | The checks read pipe tables only, so a table written another way escapes the column limits. |
| `hlist` columns | A list of words is a phrase table, with room for notes. |
| Pictures and figures | No artwork exists yet. When it does, a picture is a figure with alt text, and this page gains an entry. |
| Collapsible elements (the `dropdown` directive) | They hide content. Anything worth writing on a page is worth showing: an aside is a notice, a detail is a sentence in the section, and a long digression is its own page. |
| Cards with headers or footers, and buttons (the `button-ref` directive) | One kind of card keeps every index page alike, and a link or a card is the way into a page. |
| `eval-rst` | Everything a page needs is in MyST. |
| Substitutions | A value set once in `conf.py` is a value a reader of the source cannot see. |
