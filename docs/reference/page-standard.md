# Page standard

The shape of every page in a language repository, and how each rule is checked. It applies to every language. A page that follows it looks the same in German, French and Spanish, which is what makes the coursebooks one product.

Read it with [authoring rules](authoring-rules.md), which holds the rules about wording, [components](components.md), which shows how to write each part of a page, and the template for the page's type open (`ol templates`).

## Who the pages are for

The reader is an adult who has never studied grammar. They arrive from a web search for one German problem, read one page, and leave or jump elsewhere. So every page:

- stands on its own, without needing the page before it;
- opens with what it covers, in the words a learner would search with;
- uses plain words first, and a technical term only with a link to the glossary;
- puts the reader's next step, listening to the examples, at the end of the page.

## How a rule is checked

Every rule below carries a tag. A rule with no script behind it is not a rule.

| Tag | Check | When it runs |
|---|---|---|
| V | `ol validate`: measures the article's Markdown | `ol check`, CI, pre-commit |
| M | `ol check` menu step: measures toctrees and top-level pages | `ol check`, CI |
| B | The build: `ol docs` with warnings as errors | `ol check`, CI |
| R | The review rubric: a reader answers yes or no | Every pull request |

The numeric limits live in `ol/authoring/specs.yml`. This page names the rule and gives the current limit in brackets.

## The frame every article shares

An article is these parts, in this order. The six category sections below fill in the middle.

| # | Part | Rule | Check |
|---|---|---|---|
| 1 | Front matter | `html_meta.description` of 160 characters or fewer, written as the search snippet, on every page. A `property=og:description`, when the page has one, is the description word for word (OL-F23). `keywords` lists the phrasings a learner would type, and each appears on the page, in a sentence, a table cell, a box or the `target-title:` (OL-W29). A vocabulary or topics pack is exempt: its keywords are search terms, and it has no prose to hold them. A Situation page is not. | V |
| 2 | Title (H1) | One per page, with the page's label on the line above it (see Labels). English, sentence case, five words or fewer (a pack title's ranks, such as ": 11 to 20", are not counted), no level, no category, no number. A grammar page whose subject is a few words of the language taught may open on them in italics instead, such as `# *sein* & *haben*`. A vocabulary or topics pack's title carries only its ranks or its pack number (see Vocabulary and Topics). `target-title:` in the front matter is the title in the other language, and the build draws it straight under the H1 as the title's subtitle, or above the H1 as its eyebrow under sphinx-daisyui (see Front matter keys). | V (label, count, prefix, number), R (case) |
| 3 | Lead | The first paragraph under the title. One or two sentences, aiming for 20 to 50 words. Says what the page covers in plain words, and uses the main learner phrasing where it reads naturally. It holds no links, neither to a page nor a `{term}`: a term it uses is linked at its first use in the body. A vocabulary or topics pack has none: its title says what it is. | V (warning outside the counts or without a learner phrasing, error on a link) |
| 4 | Opening paragraph | The paragraph after the lead. States the one idea of the page in plain language, in 120 words or fewer, and has no minimum. It never previews the sections below. Every technical term in it is linked here, since the lead holds no links. One `:::{ol-examples}` box may follow it, and a paragraph after the box continues it. Optional in how-to. A vocabulary or topics pack has none. | V (warning over the count) |
| 5 | Prerequisites | Optional admonition after the lead and the opening paragraph, before the first H2. At most 3 links, true dependencies only, each a list item whose link has its own text, `- [The accusative](#a1-grammar-cases-akkusativ)`. A how-to article's When to use it notice stands in the same place (see How to). | V |
| 6 | Body sections | The category's own sections (see below). In grammar and how-to a track may close any H2 or H3 section: one or more audio blocks as the last blocks of the section (OL-W9). | V |
| 7 | Tracks | No heading of any level is titled "Hear it in practice": the app labels every track. A track closes the section it practises, and a track for the whole page closes the last body section, just before the Summary. A grammar or how-to page has at least one track in its body. A vocabulary or topics pack closes `## The words` with its track. | V (the heading fails even on a page in the baseline) |
| 8 | Summary | `## Summary`, as the template for the category shows. It holds Key points and may hold other notices, at most one of each kind. A vocabulary or topics pack has none. | V |
| 9 | Related articles | `## Related articles`, the last section, holding only the `related-articles` directive (see Related articles). It is named in the page's contents like any section. | V, B |

The lead, the opening paragraph and the examples box between them aim for 180 words or fewer, so the first screen on a phone shows what the page is and why it matters, then the first heading. Going over is a warning.

### Front matter keys

Besides `html_meta`, an article's front matter holds:

- `target-title:` is the title in the other language, one line of text. It follows the rule of a heading's subtitle (see Components): under an English H1 it is the goal or topic in the language taught, `target-title: Sich vorstellen`, drawn as `<p class="ol-target-title" lang="de">`. Under an H1 that opens on a word in the language taught, in italics or with a role, such as `# *sein* & *haben*`, it is English, `target-title: to be & to have`, drawn with `lang="en"`. The build draws it straight under the H1. Under a theme that draws an eyebrow, the short line above a page's title (`html_theme = "daisyui"`, sphinx-daisyui 0.5 or later), the HTML build puts it there instead, with its language in `eyebrow-lang`, and draws no subtitle; a page that sets its own `eyebrow:` keeps it, and its `target-title:` stays the subtitle under the H1; and `ol_target_title_eyebrow = True` or `False` in `conf.py` overrides the theme. It is a subtitle, not a heading, so no contents list names it. Every how-to article has one, and a how-to article without it is warned about. Any other article may have one. A value that is not one line of text fails. [V, B] No sentence of the page names the goal in the language taught instead, such as "German calls it *sich vorstellen*". [R]
- `tags:` lists the tags of the article's tracks, each from the repository's `track-tags.yml` (see Tags).
- `skills:` names one or two skills of the level page, by id: `skills: [a1-meet-people]`. Each id is a skill listed in `skills:` on the article's level page, `<level>/index.md`. A list of more than two, or an id the level page does not list, fails. An article with no `skills:` is warned about until its level is migrated. [V]

`related:` is retired: the pages a reader may want next are listed in the page, under Related articles. A page that still holds it fails, and the build stops. `ol migrate` moves the entries. [V, B]

### Labels

Every page has a label, the stable name other pages link it by. It is a MyST target on the line above the title:

```markdown
(a1-grammar-articles-artikel)=
# Definite and indefinite articles
```

- The label is the page's path when the page is first written, with `/` as `-`: `a1/grammar/articles/artikel` is `a1-grammar-articles-artikel`. A page at the top of the repository adds `-page`, so `glossary` is `glossary-page` and the label is never also a page name. It is lower-case letters and digits joined by hyphens. [V]
- A label never changes, not even when the page moves: every link to the page keeps working. [R]
- No two pages share a label. [V]
- A page without a label fails, and the message gives the label it should have. `ol migrate` adds a label to every page that has none. [V]

### Related articles

Related articles is the last section of the page, after the Summary. It is the page's own H2, so the contents of the page name it, and it holds the `related-articles` directive and nothing else. The directive lists the pages by label, one on each line:

```markdown
## Related articles

:::{related-articles}
a1-grammar-verbs-sein-und-haben
a1-how-to-choose-between-du-and-sie
:::
```

The build draws the list in the directive's place, one group for each kind of page. The groups follow the category order, how to, grammar, writing, vocabulary and topics, with Situation pages in a group of their own, Situations, straight after How to. A page that belongs to no category stands last under "More". Within a group the links keep the directive's order. Each link shows the target's title, and a page of another level is followed by that level as a level badge.

- Every label is the label of another page, and none is listed twice. [V] A label no page has, or the page's own, stops the build. [B]
- The directive stands only in Related articles, and the section holds nothing else. [V]
- Only links the reader would not reach by the next-page link belong in Related articles. In a subcategory, a directory below a category such as `a1/grammar/articles/`, an article relates to no other article of that subcategory: the directory already relates them and the subcategory index links them all. Links outside the subcategory are fine. In a flat category directory, such as `b1/grammar/` or `a1/how-to/`, sharing the directory says nothing about two topics being related, so only the toctree neighbours are left out. [V]
- The links the Situations and How to boxes drew are folded into the section: a how-to article links every Situation page whose `how-to:` front matter names it, in whichever topics group it sits, and a Situation page links the how-to articles its own `how-to:` names. The directive may be empty on such a page: the build draws the folded links. Both boxes are retired. A page with the directive that still holds a box fails, and a page without it is warned about. [V]
- A page with folded links and no Related articles section of its own gets the section drawn as its last, though the page's contents do not name it. `ol migrate` gives such a page the section.

### Links in the text

A link in a sentence, at the point where the reader needs it, is the main way pages connect. Related articles stays short: a few close neighbours.

- A link names a page by its label: `[the dative](#a1-grammar-cases-dativ)`. A link by path, such as `[the dative](/a1/grammar/cases/dativ.md)`, fails, and the message gives the label to use. `ol migrate` converts every path link. [V]
- Every link has its own text. A link with empty text, `[](#label)`, to a page that exists is warned about. To a page that does not exist it is an error. [V, B]
- A link may name a page that does not exist yet, by the label it will have: its intended path, joined by hyphens. It is a wanted page. The source never changes: the link is an ordinary link, the build draws its text as plain text in `<span class="ol-wanted">` until a page with that label exists, and the first build after that draws a live link, with no edit to the linking page. It fails nothing. `ol validate` reports it as information, `ol wanted` lists every wanted label with the pages that link to it (`--format json` for a machine), and `ol check` prints the same list in its own section. [V, B]
- A label is wanted only when it has the shape of a page's path: a level, a category, then the name, such as `a1-grammar-cases-dativ`. A link to an anchor of another shape goes somewhere on the same page. A label above a section heading of any page, such as `(a1-grammar-verbs-modal-verbs-can)=`, exists like a page's label, so a link to it is never wanted.
- A missing label close to one that exists is a broken link, not a wanted page, and is an error in `ol validate` and the build: "broken link, did you mean …?". Close means one letter away for a label of five letters or fewer, two for a longer one. [V, B]
- A link to a wanted page is for depth only: the page teaches its goal fully without it. Reviewers triage every wanted link before merge: they accept it, and the page is queued for writing, or the writer drops the link. Every wanted link left on the main branch is a page that has been commissioned. [R]
- Related articles is not text: a label there that names no page still stops the build. [B]

### Tags

A language repository may hold `track-tags.yml` at its root, with two lists of strings, `grammar:` and `themes:`. The allowed tags are the two lists together. When the file exists: [V]

- A block that writes a track has a `:tags:` option. A `:duplicate:` block writes no track and needs none.
- Every tag in `:tags:` is in the list, written exactly as listed.
- An article's `tags:` front matter is a list of strings from the list. An article with no `tags:` is warned about until its level is migrated.
- The file itself is two lists of strings.

Without the file, tags are not checked.

### Headings

- Only H1, H2 and H3 exist. There is no H4. [V]
- An H3 appears only where the category's template names one: to split one H2 into parallel forms in grammar, for group names under `## Key phrases` on an older how-to article that still has that section, and for the tables under `## The words` in a topics pack. An article aims for 6 H3 at most, these included. [V: warning over the count]
- An article aims for 7 H2 at most. A page that needs more is usually two pages. [V: warning over the count]
- An H2 or H3 may have a subtitle in the other language, the `subtitle` directive straight under the heading (see Components). [V] A subtitle belongs only under a heading that is a word of the language taught, or a grammar term a learner would search for in the other language: *sein* takes "be", Separable verbs takes *Trennbare Verben*. A descriptive heading, such as "What a case does", takes none. [R]
- A heading is 8 words or fewer, has no number and no closing punctuation, and does not address the reader (OL-W27). German words in a heading are in italics. [V]
- A heading never repeats the heading of its parent. [V]

### Tables

A table is read on a phone, where width is scarce and height is not.

- A phrase table has two columns: the phrase with its translation stacked beneath it, and Notes. A pack's word table has its own columns (see Vocabulary). No table has a separate translation column. [V: error on any table, of any category, with a header cell holding English, Translation or Meaning as a whole word, or a word the language repository adds under `translation_headers` in `open-language.yml`]
- A table has at most 3 columns. A table of forms, such as a declension, may have up to 5, and only in grammar. The word table of a vocabulary or topics pack may have 4 (see Vocabulary). [V]
- A table has a header row. Every header cell has a name, except the first cell of a table of forms. [V]
- Every row of a table has one cell for each column of its header, in a table on the page or inside a directive, so no form slips into the column beside it. A cell is left empty, `| |`, where its form does not exist, and a `|` inside a cell is written `\|`. [V]
- A phrase table earns its place through its Notes column. A table whose Notes cells are all empty fails: phrases with nothing to note go in an `ol-examples` block, where they also play. The word table of a vocabulary or topics article is exempt. [V]
- A cell may end with a superscript digit (¹ ² ³) that marks a note. The table is then followed directly by one short paragraph per note, each starting with the same digit. Every digit in a cell has its note, every note has its digit in the table above, and nothing stands between a table and its notes. See [Tables](components.md#tables). [V]
- At a 360 pixel viewport no page scrolls sideways. [B: render check in CI, see "Proof" below]

The stacked cell is written with the `stack` role: ``{stack}`Guten Morgen | Good morning` ``. Inside a pipe table the separator is written `\|`. Old tables with an English column stay in the baseline until they are migrated.

### Plain language and the glossary

- A sentence is 25 words or fewer, and a paragraph 5 sentences or fewer. Prose averages 18 words a sentence or fewer. [V: error over the limits, warning over the average]
- Prose is active voice. [R]
- A technical term is any word on the term list: the engine's shared list (`ol/authoring/glossary-terms.yml`) plus the language repository's own. The list holds grammar jargon and terms in the language taught that a general reader would not know, such as *dative* or *separable verb*. Everyday words, such as "noun", "plural" or "question word", are not on it. Every term on the list has exactly one entry in the glossary. [V: a listed term with no entry is an error] [B: an unresolved `{term}` fails the build]
- The first use of a listed term in each article's body is linked. The body starts after the lead, which holds no links, so a term the lead uses is linked at its next use. A link to the article that covers it, in the same sentence, comes first. Otherwise the term is written as `{term}` and links to its glossary entry. The text of a link to an article is itself a linked use. Headings, example sentences, tables of forms and the glossary itself are exempt. [V: a first use with neither is an error] [R: an article link where one exists]
- A term's meaning is also given in the sentence where it is first used, in plain words, so a reader who does not click still follows. [R]
- A glossary entry has the term in bold, its name in the language taught in brackets when the language repository needs it, one sentence of 30 words or fewer, and one example. [V]
- A word that is not on the list may still be written as `{term}` when the glossary has an entry for it. [B]
- No page sends the reader off the site to learn what a term means. [R]

Terms that are only a German word being taught, such as *der* or *Konjunktiv II* as the topic of its own article, are the subject of the page and are exempt on that page.

### The language the learner hears

The sentences in the language taught are what the learner listens to and repeats, so they are held to the level as well as the English prose is.

- A sentence the learner hears is 13 words or fewer at A1, 16 at A2 and 20 at B1. B2 has no ceiling. This counts every sentence of a block that writes a track and of every `ol-examples` box. A dialogue line's presenter slug and every translation are left out, and a line break ends a sentence, so a letter's subject line and greeting each count on their own. The level is the page's, from its path; a section page counts as B1. [V: warning, `OL-A25`, one for each track or box]
- In a French repository (`language_code: fr` in `open-language.yml`), the French a page gives the learner has a no-break space (U+00A0) before `?`, `!`, `:` and `;`, after `«` and before `»`: *Vraiment ?*, *Il dit : « Oui. »*. The narrow no-break space U+202F passes too. An ordinary space or no space there is reported, once for each line. This reads every sentence line of a track and of an `ol-examples` box (never a translation or a presenter slug), every span written with the `fr` role and the phrase side of every `stack` pair. The English prose is never read. A colon between two digits (*10:30*) and a mark straight after another (*Quoi ?!*) pass. [V: warning, `OL-S109`, one for each line; in `ol/authoring/french.py`]
- When the language repository holds a word list for the page's level, at least 95% of the words in the page's tracks are on it, on a list of a lower level, or among the words the page teaches with the `stack` role. Without a list for the page's level nothing is measured. [V: information, `OL-A26`]

A word list is a plain text file in the language repository named for its level, `wordlists/a1.txt`, `wordlists/a2.txt` and so on. Each line gives one word, or a word with its forms: on `gehen, geht, ging, gegangen` every word is listed. Blank lines and lines starting with `#` are skipped, and words compare in lower case. Nothing is reduced to its dictionary form, so an inflected form counts only when the list gives it. A word is a run of letters, which may join more letters with an apostrophe or a hyphen (*geht's*, *E-Mail*); numbers are not counted. The engine ships no list: each language repository writes its own, from the published list for its language and level.

Both checks live in `ol/authoring/learner_text.py`. `LearnerText` splits the sentences and words a page gives the learner and runs the two checks, and `WordList.load(workspace, level)` reads a level's list together with the lists below it. A full stop after an abbreviation in `sentence_abbreviations` never ends a sentence, here or in the prose checks: both use `guard_abbreviations` and `unguard_abbreviations` from `ol/authoring/page.py`. French typography is read as written: the no-break space before `?` or `!` and inside `« »` stays with its sentence, so *Il dit : « Oui. » Puis il part.* is two sentences, the first ending at `»`.

## Components

A page is built from the components in [components](components.md), which shows how to write each one. The kit is small on purpose: a reader who has seen one page knows what every box, table and card on the next one means.

- A page uses no directive and no role that the components page does not list. [V: an unlisted directive or role is an error]
- A component that the components page limits to some pages appears on those pages only: card grids on index pages and the Introduction, the scene in writing and situation articles, forms tables in grammar, interface roles on How to use and Contributing. [V]
- No page holds a block quote. A writing example's situation is a scene. [V]
- Inline, a page has no footnotes (a table note is not one, see Tables), no strikethrough, no highlighted span and no abbreviation role. [V]
- A paragraph is never made of bold text alone, such as `**Examples:**`. A label that is needed is an H3, where the category's template names one; otherwise the block speaks for itself. [V]

### Notices

A notice is read as a break from the text. The fewer there are, the more each one is read.

- The free notices are `note`, `tip`, `important` and `warning`, each with its one meaning: `note` explains, `tip` helps a form stick, `important` is the rule a learner must not miss, `warning` names a trap. [V: kind] [R: meaning]
- A titled notice is one of three, each with its class: Prerequisites (`note`), Common mistakes (`caution`) and Key points (`note`). A how-to article has a fourth, When to use it (`note`). No other title. [V]
- A common mistake is one line in every category (OL-W37): the wrong form in italics after an asterisk, an arrow, the right form with the changed word in bold, then a colon and one clause of reason. When another article explains the rule, the word the reason explains links to it, inside the clause: "*\*Ich komme von England.* → Ich komme **aus** England: [origin](#a1-grammar-prepositions-aus) takes *aus*." The link may name a wanted page. [R]
- An article aims for 3 free notices at most, and 1 `important` at most. A section may hold several. [V: warning over the counts]
- A free notice holds 60 words or fewer. [V]
- No notice holds another. [V]
- A culture note is the `culture-note` directive, with the fixed title "Culture note" and a colour of its own. It may stand anywhere in the body of a how-to, grammar or writing article, holds 80 words or fewer, and an article has at most 3. It does not count toward the free notices. A `## Culture note` heading is warned about: write the note as the directive. [V] It is short and concrete, about how people live with the language. [R]
- A reader who skips every notice still learns the page's one idea. A notice never holds the core rule of the page; the rule is in the text and the notice adds to it. [R]

### Badges

- A level badge, the `level` role, follows a link to a page of another level, and appears nowhere else. It holds the level of the linked page. [V] It is drawn in the level's colour, the colour of that level's album covers. [B]
- A register badge, `bdg-light`, holds `informal`, `formal` or `colloquial` in a Notes cell, and appears nowhere else. [V]
- No other badge is used. [V]

### Tabs and hidden content

Nothing on a page is hidden behind a click, except the versions in a tab set. A page has no collapsible element: no `dropdown` directive (sphinx-design's name for it), no notice with `:class: dropdown`, no `<details>`. [V]

- A tab set shows one set of phrases in 2 or 3 versions along one line, such as informal and formal. Each tab label is 3 words or fewer, and every tab holds the same kind of thing: a phrase table or an example block. An article has at most 1 tab set, in grammar or how-to only. [V] Register tabs use the labels the language sets in `register_tabs:` in `open-language.yml`, in that order (OL-W8, and the language rule that narrows it). [V] When the learner has to compare the versions, one table holds them side by side instead. [R]
- A tab never holds a heading, a notice, an audio block, Common mistakes or Key points. [V]

### Card grids

- A card grid is `::::{grid} 1 1 2 2` with `:gutter: 3`. Each card is a `grid-item-card` with `:link:` and `:link-type: doc`, no header, no footer and no picture. [V]
- A card's title is the title of the page it links to, and its body is one sentence of 15 words or fewer, unless the page's section sets another limit. [V]
- A page that shows cards for its toctree's entries hides the toctree with `:hidden:`, and its cards link the same pages in the same order. [V]
- A page has no buttons: the way into a page is a link or a card. [V]

## The six categories

Where a page genuinely differs, add up to the limit shown for "other sections" between the named sections. The frame above does not bend.

### Grammar

| Order | Section | Rule |
|---|---|---|
| 1 | Opening | The lead and the opening paragraph, as in the frame. An examples box may follow the opening paragraph. |
| 2 | Form sections | One to three H2s on how the structure is built. Names say the question, such as *The forms: der, die, das*. |
| 3 | Use sections | One to three H2s on when and why it is used. |
| 4 | Contrast | Optional H2 on how it differs from the structure learners confuse it with. |
| 5 | Common mistakes | Optional. An admonition in the Summary or in the last body section, never in an earlier section. |
| 6 | Closing | Summary, Related articles. A track for the whole page closes the last body section, before the Summary. |

Form, use and contrast sections together aim for 5 H2s at most; more is a warning. There is no Cheat sheet section. Inline examples sit in `:::{ol-examples}`, which names its one presenter with `:presenters:`, at most 3 pairs per section. A reader sees one tab of a tab set at a time, so a tab set counts as its largest tab: each tab may show 3 pairs. Where one sentence cannot show the point, a box with `:mode: dialogue` holds one exchange of 2 to 4 lines between the two presenters it names, each line opening with its presenter's slug. [V]

### How to

The H1 finishes the phrase "How to ...", so it opens on a verb in its base form: **Order food and drink**, **Introduce yourself**, never **Ordering food and drink**. The five-word limit still applies. [V]

| Order | Section | Rule |
|---|---|---|
| 1 | Opening | The lead, then optionally an opening paragraph that states the one idea that organises the page (on *Introduce yourself*: formal or informal decides the questions). It never previews later sections. |
| 2 | When to use it | Optional. The titled notice `:::{admonition} When to use it` with `:class: note`, after the opening paragraph and any Prerequisites, before the first H2: a bullet list of links to the scene pages the goal arises in. It is not a section, and a `## When to use it` section is warned about. Once a Situation page names the page in its `how-to:` front matter, the situations are listed under Related articles and When to use it is removed. [V] |
| 3 | Function sections | Up to three H2s, each one function of the goal: **Giving the order**, **Asking about the food**, **Understanding staff**. Each opens on its phrase table, two columns (`Phrase` and `Notes`, each phrase with the `stack` role), and closes on its track. A page with a formal and an informal track gives each its own section. The heading is a compact noun phrase with no leading article and no possessive (OL-W39). There is no `## Key phrases` section: an older page that still has one groups its phrases under H3 group names and passes. [V: two columns] |
| 4 | Closing | Summary, Related articles. A track for the whole page closes the last body section, before the Summary. |

A how-to track is `:mode: examples` with one presenter. Dialogues belong to the scene pages, and a track in another mode is warned about. [V: warning] `target-title:` holds the goal in the language taught. Culture notes are `:::{culture-note}` directives in the body, where they fit. Where the same phrases come in a formal and an informal version, a tab set shows them, labelled `Formal (Sie)` and `Informal (du)` or the language's own, with an `ol-examples` block or a phrase table in each tab. Explanation sits at the top of the section it explains, just before its table or examples.

### Situation pages

One everyday scene, heard. A Situation page shows a how-to goal reached and teaches nothing itself (ADR 2). It is a page type inside Topics, not a category (ADR 6): it sits in the topics group of its scene, `<level>/topics/<group>/<name>.md`, beside the word packs of that field, and its `how-to:` front matter is what marks it as a Situation page. A page under `topics/` without `how-to:` is checked as a word pack, and one that has `## What to listen for` but no `how-to:` fails with a pointer to the list. [V] Its file name is the scene in English, with no running number. [V] Its H1 names the scene in English, five words or fewer, and does not finish "How to ...": **At a party**, **Paying at the checkout**. [R]

| Order | Section | Rule |
|---|---|---|
| 1 | Front matter `how-to:` | One to three links to how-to articles at the article's level or below, in the form `/a1/how-to/introduce-yourself.md`. [V] |
| 2 | Lead | One or two sentences, aiming for 20 to 50 words, setting the scene: who, where, what is happening. There is no opening paragraph. [V] |
| 3 | Related articles | The how-to articles named in `how-to:` are linked under Related articles, at the end of the page. The retired `:::{how-to-links}` box is allowed straight after the lead and is warned about. [V] |
| 4 | The scene | One `dialogue`, `correspondence` or `passage` block, or two for two versions of one scene, straight after the lead (and the retired box), before the first H2, with no heading. A `:::{scene}` of one or two sentences may stand before a block to set it. A dialogue has 6 to 20 lines at A1 and A2, 6 to 24 at B1, 6 to 32 at B2, and 6 to 40 at C1 and C2. The track is a topics track of the page's level, `:track: <level>/topics/<name>`, without the group, as every topics track is; another address is warned about. [V] |
| 5 | `## What to listen for` | Two to four bullets of 30 words or fewer, each pointing at one line of the scene. [V] |
| 6 | Closing | Related articles, optional. |

A Situation page has no tables, no examples boxes, no Key points and no Common mistakes. [V]

### Writing

| Order | Section | Rule |
|---|---|---|
| 1 | Opening | The lead and the opening paragraph: what the text type is and when it is needed. |
| 2 | `## Building blocks` | A `Phrase \| Notes` phrase table of the 4 to 6 frames a learner reuses in their own text of this type, with … where their own content goes: *Seit … ist … kaputt*. It is never the model text cut into rows. [V: the section and its place] [V: warning over 6 rows] [R: frames, not the text] |
| 3 | `## Example: <Situation>` | A `:::{scene}` of one or two sentences, 50 words or fewer, on who writes to whom and why, then a note of 60 words or fewer on why the text works, then the track, the section's last block. Nothing else: the app draws the model text from the track, so no block quote repeats it. No H3. One to three examples. The model text has 60 words or more. An exchange of messages is `:mode: correspondence`. The track carries `:display: inline`, so the text is drawn on the page where it is read whole. [V] |
| 4 | Closing | Summary, Related articles. |

A scene stands at the top of an Example section and nowhere else in a writing article. [V]

### Vocabulary

One pack of a series: words that share one rule of the language, in frequency order (ADR 4). A series continues across levels. The H1 is the series and its ranks, from the pack number in the file name: `regular-verbs-1` is **Regular verbs: Top 10** and `regular-verbs-2` is **Regular verbs: 11 to 20**. The ranks are joined by "to". A closed set listed under `closed_sets` in `specs.yml` gives no ranks: **Dative prepositions**, then **Dative prepositions 2**. Any other number in the title is an error. [V]

A pack is a way to read its words and hear them, so its page is minimal: the title and its subtitle, `## The words` with the table and then the track, and the related articles. The title says what the pack is, so the page goes straight from it to `## The words`: it has no lead and no opening paragraph, and anything between the title and `## The words` is an error. It has no other section, no Summary and no key points. [V]

| Order | Section | Rule |
|---|---|---|
| 1 | `## The words` | One table, its notes if it has any, then the track, and nothing else, straight under the title. A series pack holds 10 words, and any other count is a warning. A closed set holds the whole set, however many, and its count is not checked. One to four columns, each under a plain header with no translation in it. The track follows the table: every word appears in it, and every line makes the rule heard. It runs long on purpose, 40 to 60 lines or more, and the published cut is shorter: under 20 lines is a warning, and there is no maximum. The track always sets `:display: inline`, so its lines are drawn on the page under the table. [V] |
| 2 | Related articles | The directive's list, as on every article. |

The word table. The first column holds the word with its translation stacked under it. Every other column either stacks a translation in each of its filled cells or in none: a column of words carries one, a column of forms or examples does not. A cell is left empty where its form does not exist. No Notes column. [V] Headers are in the reader's language, except the verb table's, which are the terms teachers and the grammar pages use. Lex judges each table by the reason behind it, so the layouts below are guidance, not checked header by header. [R]

- **Verbs:** `Infinitiv | Perfekt | Präteritum`: *machen*, *hat gemacht*, *machte*. Perfekt comes first because spoken German uses it most. A series whose point shows in the present puts `Präsens` after the infinitive: separable verbs (*fängt … an*) and irregular verbs (*nimmt*). Regular verbs and verbs that take a case have no Präsens column. A verb track gives about six lines a verb, in pronoun order (*ich*, *du*, *er/sie/es*, a plural form, *ihr*), then the Perfekt: about 60 lines for 10 verbs.
- **Prepositions:** `Preposition | Example`. The example is a full sentence with the preposition marked by its role: *Der Hund läuft* {prep}`durch` *den Garten.* The track runs 40 to 50 lines or more, in table order.
- **Adjectives:** `Adjective | Example`. The example is a short full sentence with the adjective marked by its role: *Die Wohnung ist sehr* {adj}`groß`. The track gives about four lines an adjective, after the verb and before a noun.

### Topics

One pack of a word field: about 20 nouns and verbs that come up together, with adjectives where the field needs them, taught by association (ADR 4). The verb packs teach the forms. The H1 names the field, never a scene, and may end in the pack number of the file name: `family-1` is **Family** or **Family 1**. A number that differs from the file name's is an error. Packs stand alone. [V, R]

A topics pack has the minimal page of a vocabulary pack: the title, `## The words` straight under it with the tables and then the track, and the related articles. It has no lead. [V]

| Order | Section | Rule |
|---|---|---|
| 1 | `## The words` | `### Nouns` and `### Verbs`, then `### Adjectives` where the field needs them (colours, weather, signs such as *geöffnet*, *besetzt*): one table under each, in that order, with `### Nouns` always first. A field with one kind of word may give one table with no H3. About 20 words, every table together: outside 15 to 25 is a warning. Nouns: `Singular \| Plural`, both cells in the language taught with the translation stacked under it (*die Familie* "the family", *die Familien* "the families"), and a cell left empty where the form does not exist (*die Eltern*). Verbs: `Infinitiv \| Perfekt \| Präteritum`, with no Präsens column. Adjectives: `Adjective \| Example`, as in an adjective pack: the adjective stacked on its translation, the example a short full sentence with the adjective marked by its role (*Heute ist es schön* {adj}`warm`). The track follows the last table, and nothing else stands in the section: 50 lines or more, about three minutes, whose sentences combine the field's words (*Jeden Sommer besuche ich meine Eltern*). Every word appears in it. Under 20 lines is a warning. The track always sets `:display: inline`, as a vocabulary pack's does. A table may carry notes under it (see Tables). [V] |
| 2 | Related articles | The directive's list, as on every article. |

A pack that runs short of words at its level is filled from beyond the level's word list, with the most frequent words that fit. [R]

## Index pages

An index page is not an article. It has no summary.

### Category index

H1 is the bare category name: **How to**, **Grammar**, **Writing**, **Vocabulary**, **Topics**. [M] The page opens with one to three plain sentences on what its articles have in common: the paragraphs before its first H2, or before its toctree when that comes first. [V] After them an index may give an overview in H2 sections, of prose, examples, tables and admonitions, a Summary among them. Its toctree then comes at the end of the page, after the sections, with a `:caption:` that names the list of articles. [V] The toctree lists the articles, hidden numbering off. A how-to index never says to work through its articles in order: they are read in any order. [R]

A category index whose toctree lists subcategories, such as A1 Grammar, hides its toctree and shows a card for each subcategory in a card grid, in the toctree's order. Its toctree may list a standalone article beside the subcategory indexes, with a card of its own. A flat category index, and every subcategory index, shows its toctree: a list of twenty articles is shorter on a phone than twenty cards. [V]

Every index page's H1 is in sentence case, as an article's is: **Grammatical cases**, not **Grammatical Cases**. [R]

### Level overview page

H1 is the bare level name. The one place the CEFR level appears in a title. The page is, in order: [V]

1. A lead paragraph of 40 words or fewer: where the level sits in the CEFR and where it starts.
2. `## What learners know`: 3 to 5 bullets of 15 words or fewer. What the course has taught by the end of the level, in plain words.
3. `## What learners can do`: 4 to 6 bullets of 15 words or fewer. Each starts with a verb in its base form, and each is something a learner could be asked to do and a listener could judge.
4. The toctree of the level's categories, in the order how-to, grammar, writing, vocabulary, topics, hidden. [M]
4. `## Categories`: a card grid of one card per category, in the toctree's order, each linking to the category index with one sentence of 15 words or fewer on what its pages hold.
6. `## Additional reading`, as external links only.

The skills are written once, in the page's front matter, and the two sections draw them:

```yaml
skills:
  - id: a1-meet-people
    kind: can          # know or can
    text: "Greet people, introduce themselves and others, and give personal details."
```

Each skill has a unique `id`, a `kind` of `know` or `can`, and a `text`. The section "What learners know" holds `:::{skills} know` and "What learners can do" holds `:::{skills} can`, each with no options and no body, and no hand-written list beside it. The build draws the texts of that kind, in front-matter order, and the limits above apply to those texts. A page with `skills:` uses the directive in both sections. A page still written with hand-written bullets passes with a warning to move them into `skills:`. [V]

Parts 1 to 3 total 150 words or fewer. Levels stop at B2 for now. A level page makes no claim about an exam. It may cite the Council of Europe descriptors, which are public. [R]

### Introduction page

The top-level `index.md`. H1 is exactly **Introduction**. [M] The sections are, in order, and no others: [V]

1. A lead of 60 words or fewer: what the coursebook is, who it is for, that it is free and open.
2. `## How the course works`: that the pages are not a sequence, that any page can be read first, and that each ends with sentences to listen to. 80 words or fewer.
3. `## Levels`: a card grid with one card per level that exists, each linking to its level page, its sentence 20 words or fewer. A level that exists has a card, and a card names a level that exists.
4. `## Categories`: a card grid of one card for each category the first level has, in the order how-to, grammar, writing, vocabulary, topics, each linking to the first level's category index, its sentence 25 words or fewer.
5. `## Where to start`: two to four bullets, each pairing a situation with a link: new to the language, a single problem, an unfamiliar term. The last always links to the glossary.
6. The hidden toctree: `how_to_use`, then each level, then `glossary` and `contributing`. How to use and Contributing are optional pages: the toctree lists each one the Coursebook has, and only those. [M]

The page is 350 words or fewer. [V]

## The menu

- The menu is plain. No toctree uses `:numbered:`, so the sidebar shows no section numbers. [M]
  - The course is not read in a line. A number says "first, second, third" and tells a reader who came for one problem that they skipped something.
- The sidebar names are the category names: **How to**, **Grammar**, **Writing**, **Vocabulary**, **Topics**. A topics group lists its Situation pages in its own toctree, beside its packs. [M]
- On-this-page navigation shows on every article and is removed from every index page. [V]
  - On an article it is the way to reach a section, and the track that closes it, directly. With H2s capped at 7 and H3s at 6, it stays short. A track's title is never a heading, so the list names sections, never tracks.
  - An index page is already a list; a second list beside it repeats it.
- The top-level pages and their order are those in `ol/authoring/menu.py`.

## Proof

A change meets the Open Language standard when `ol check` passes. It runs, in order:

1. `ol validate` for every V rule, against the baseline in `.ol-validate-baseline`, which only shrinks. The wanted pages are listed after it, for review, and fail nothing.
2. The menu step for every M rule. Its errors are never baselined.
3. `ol docs` with warnings as errors, for the B rules: unresolved terms and Related articles labels. A link in the text to a page that does not exist yet is a wanted page, and fails nothing.
4. A render check that opens every built page at 360 pixels and fails if a page scrolls sideways. A table or code block scrolling inside its own box does not count.

The R rules are the review rubric. A pull request description lists the rubric questions answered, and the reviewer ticks them. A change to a rule is a change to this page and to `specs.yml` in the same pull request.

CI runs `ol check` on every pull request to a language repository and blocks the merge on a failure. A new language repository starts with an empty baseline.
