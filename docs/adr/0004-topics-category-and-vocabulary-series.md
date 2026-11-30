# 4. Topics, a sixth category, and vocabulary in series

- **Status:** Accepted, 2026-11-29.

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
- A verb pack teaches the whole verb. Each verb's lines in the track give its present forms and its past: the perfect with its helper, or the simple past for the verbs speakers use it with (in German *sein*, *haben* and the modal verbs). A verb track runs about three lines a verb, so about 30 lines, and may run past the 60 to 80 seconds of other tracks.

### Topics are word fields

A topics pack holds the words of one field: mainly nouns, grouped by theme and, within it, by the words that come up together (plate, fork and knife). A verb or adjective that belongs to one field may go in its topic.

- The title names the field, never a scene: **Family 1**, **Food and drink 1**. A scene title such as **At the beach** belongs to a situation article.
- Packs are numbered per topic, `family-1`, `family-2`, and each stands alone. They are read in any order.

### Every pack holds 10 words

Every vocabulary and topics pack holds exactly 10 words. When the words of the level run out before a pack is full, the pack is filled from beyond the level's word list, with the most frequent words that fit. A theme no longer waits for a higher level.

Only a closed set holds fewer or more, because it holds the whole set (5, 7 or 9 prepositions in German). The series that are closed sets are listed under `closed_sets` in `specs.yml`.

### A pack page is minimal

A pack is a way to read ten words and hear them, so its page holds nothing else. It is the title and its subtitle, a lead of one sentence saying what the pack is, `## The words` and the related articles. A series' lead states its rule, and since every pack of the series repeats it, it stays short. There is no explanation paragraph, no other section, no summary and no key points.

`## The words` holds one table and, directly under it, the track. The table's first column holds the word with its translation stacked, and only that column carries a translation. Up to three more columns hold the word's forms, each under a header, and there is no Notes column. A verb series uses the textbook layout, Infinitiv, Präsens, Präteritum and Perfekt: *nehmen*, *nimmt*, *nahm*, *hat genommen*.

Each other category keeps its own structure.

## Consequences

- The engine gains the category, the template `topics-article.md`, its rules in `specs.yml` and its name in the menu. The Related articles section groups topics pages after vocabulary.
- `ol validate` holds a pack to the minimal page: a lead of one sentence, 8 to 30 words, with no explanation after it, `## The words` holding the table of one to four columns and its track and nothing else, and no section but Related articles.
- `ol validate` warns about a pack of other than 10 words, for a reviewer to look at, and keeps the error for a pack outside 10 to 20. A closed set is held only to the maximum. A pack title may carry its ranks or its pack number and no other number, and a number that does not match the file name is an error.
- The app imports tracks under `<level>/topics/`, and anything that lists the categories needs the new one.
- A language repository adds `topics/index.md` to a level when it writes the first topics pack, and lists it in the level's toctree after vocabulary. Theme packs in `vocabulary/` move to `topics/` and are renamed for their field. Packs on a word class are cut into series.
