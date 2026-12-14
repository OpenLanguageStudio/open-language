# 4. Topics, a sixth category, and vocabulary in series

- **Status:** Accepted, 2026-11-29. Amended 2026-11-30: topics hold nouns and verbs, with adjectives where the field needs them, pack tracks run long, and a pack has Hear it in practice. Amended 2026-12-03: no page has a "Hear it in practice" heading, because the app labels every track, so a pack's track follows its table at the end of `## The words`.

## Context

A vocabulary pack held 10 to 15 words on one theme, or up to 20 when it was built on a word class. Two kinds of pack shared the category and pulled it two ways.

- A pack built on a word class, such as everyday verbs, teaches words that follow one rule of the language. What the learner needs is to hear the rule again and again: the endings of a regular verb, the vowel change of an irregular one, the case a preposition takes. A theme title hides that rule.
- A pack built on a theme, such as the family, teaches nouns that come up together. What the learner needs is each noun's gender and plural, next to the words it is used with.

Packs of either kind were cut to whatever size the level's word list allowed, and a theme too small to fill a pack waited for a higher level. So packs had no fixed size, no title said where a pack sat among its neighbours, and a word field could be missing from a level for want of a few words.

Theme titles also met the situations of ADR 2. "At the beach" names a scene, and a scene is a situation article's title.

## Decision

### The categories

`topics` is the sixth category. A level lists its categories in the order how-to, situations, grammar, writing, vocabulary, topics. The sidebar names it Topics.

### Vocabulary is series

A vocabulary pack belongs to a series: a list of words that share one rule of the language. In German these are regular verbs, irregular verbs, separable verbs, verbs that take the accusative, verbs that take the dative, the accusative, dative and two-way prepositions, and adjectives.

- A series runs in frequency order, and it continues across levels: the first A2 pack picks up where A1 stops.
- A pack's title is the series and its ranks: **Regular verbs: Top 10**, **Regular verbs: 11 to 20**. The ranks are joined by the word "to", never by a dash or a hyphen.
- The file name is the series and the pack number, never the ranks: `regular-verbs-1`, `regular-verbs-2`. A title can be cut again later without moving the page.
- A closed set, such as the dative prepositions, is learned whole. Its pack holds the whole set and its title gives no ranks: **Dative prepositions**. If a higher level adds members, the next pack is **Dative prepositions 2**.
- A word may appear in many series, because each series drills something different about it. It never appears twice in one series.
- A verb pack teaches the whole verb, past included, so there is no separate series for the perfect. A verb track runs about six lines a verb, in pronoun order (in German *ich*, *du*, *er/sie/es*, a plural form, *ihr*), then the perfect: about 60 lines for 10 verbs.

### Topics are word fields

A topics pack holds about 20 words of one field, nouns and verbs together, taught by association: *die Familie*, *die Eltern*, *heiraten*, *besuchen*. The words come up together, and the track's sentences combine them (*Jeden Sommer besuche ich meine Eltern*). Where the field needs adjectives, the pack holds them too: the colours of clothes, weather words, signs such as *geöffnet* and *besetzt*. Topics do not teach conjugation: the verb packs teach the forms.

- The title names the field, never a scene: **Family**, **Food and drink 1**. A scene title such as **At the beach** belongs to a situation article.
- Packs are numbered per topic, `family-1`, `family-2`, and each stands alone. They are read in any order.

### How many words a pack holds

A series pack holds 10 words, and a topics pack about 20, every table together. When the words of the level run out before a pack is full, the pack is filled from beyond the level's word list, with the most frequent words that fit. A theme no longer waits for a higher level.

A closed set holds the whole set, however many (5, 7 or 9 prepositions in German). The series that are closed sets are listed under `closed_sets` in `specs.yml`.

### A pack page is minimal

A pack is a way to read its words and hear them, so its page holds nothing else. It is the title and its subtitle, `## The words`, `## Hear it in practice` and the related articles. The title already says what the pack is, so there is no lead: a sentence such as "The next ten most common adjectives." repeats the title and adds nothing. The page goes straight from the title to `## The words`. There is no explanation paragraph, no other section, no summary and no key points.

`## The words` holds the table, and a topics pack splits it into `### Nouns` and `### Verbs`, then `### Adjectives` where the field needs them, one table each in that order, with Nouns always first. The table's first column holds the word with its translation stacked. Up to three more columns hold the word's forms, or an example sentence, each under a plain header, and there is no Notes column. A column of words, such as a noun's plural, stacks its translation too, and a cell is left empty where a form does not exist. A verb table is Infinitiv, Perfekt and Präteritum, *machen*, *hat gemacht*, *machte*, with the perfect first because spoken German uses it most. A series whose point shows in the present, separable and irregular verbs, adds Präsens after the infinitive. An adjective table is Adjective and Example, the example a short full sentence with the adjective marked by its role, in an adjective pack and under a topics pack's `### Adjectives` alike.

`## Hear it in practice` holds the track, as on every other page. Pack tracks run long on purpose, 40 to 60 lines or more, because the site keeps the whole track and the published cut is shorter.

Each other category keeps its own structure.

## Consequences

- The engine gains the category, the template `topics-article.md`, its rules in `specs.yml` and its name in the menu. The Related articles section groups topics pages after vocabulary.
- `ol validate` holds a pack to the minimal page: nothing between the title and `## The words`, `## The words` holding the tables of one to four columns and nothing else, `## Hear it in practice` holding the track and nothing else, and no section but Related articles.
- Counts are warnings, never errors: `ol validate` warns about a series pack of other than 10 words, a topics pack outside 15 to 25, and a pack track under 20 lines, and a pack track has no maximum. A closed set's count is not checked. A pack title may carry its ranks or its pack number and no other number, and a number that does not match the file name is an error.
- The app imports tracks under `<level>/topics/`, and anything that lists the categories needs the new one.
- A language repository adds `topics/index.md` to a level when it writes the first topics pack, and lists it in the level's toctree after vocabulary. Theme packs in `vocabulary/` move to `topics/` and are renamed for their field. Packs on a word class are cut into series.
