# 7. A citizenship test section beside the levels

- **Status:** Accepted, 2026-12-16. The questions section is decided by [ADR 8](0008-section-closing-sections.md).

## Context

People use the app to prepare for the German naturalisation test, *Leben in Deutschland*, also called the *Einbürgerungstest*. The test draws its questions from a public catalogue of 300 general questions and 10 questions for each federal state (Einbürgerungstestverordnung, Anlage 1). A candidate needs German at about B1 to take it, and the questions cover democracy, history, society and the federal states rather than a point of the language.

Pages that teach the facts behind the catalogue fit no level and no category. They are not a step in the course from A1 to B2, and a learner preparing for the test looks for them as one whole, not spread over the topics of B1. Sam wants them kept apart from the levels.

The engine knew only the levels. The menu refused any entry of the root toctree other than the standard pages and the level indexes, `ol check` read only the level directories, and every check that needs a level took it from the first part of a page's path.

## Decision

### A language repository declares its sections

A section is a part of the Coursebook beside the levels. A language repository declares each one in `open-language.yml`, by its directory, with the title the sidebar shows:

```yaml
sections:
  citizenship:
    title: Citizenship test
```

Nothing about the citizenship test is written into the engine. Another language, or another test, declares its own section the same way. A section's name is lower-case letters and digits joined by hyphens and may not be the name of a level.

### The menu lists sections after the levels

The root toctree may list `<section>/index` after the levels and before the Glossary and Contributing, in the order `open-language.yml` declares the sections, and the sidebar shows each section below B2 and above the Glossary. A declared section's directory is not an error. A directory listed in the root toctree that is not declared is an error that says how to declare it.

A section index has the section's title as its H1, `menu_style: group` in its front matter so the sidebar draws it as a top-level group like a level, prose, and a hidden toctree that lists the index of each group, `<group>/index`, followed by a card for each group. Its opening may run longer than a category index's three sentences, as it introduces the whole section. A group index works like a topics group index: one or two sentences and a toctree of its pages.

### Section pages are topics pages read as B1

Every page under a declared section is checked as a topics page: a word pack, or a Situation page when its front matter has `how-to:` (ADR 6). Wherever a check needs a level, such as the level badge on a link, the skills a page may name or the rules that differ by level, a section page is read as a page of B1.

A section page needs no running number in its file name. Each page holds the words of one subject, so `elections.md` and `berlin.md` have no second part to number.

### Labels and track addresses

A section page is labelled `<section>-<name>`, as a topics page is labelled `<level>-topics-<name>`: `(citizenship-elections)=`. A group index is `<section>-<group>-index` and the section index `<section>-index`. A link to a section label that no page has yet is a wanted page.

A section page's track is addressed `<section>/topics/<name>`, without the group: `citizenship/topics/elections`. `ol validate` warns about a section page's track with any other address (`OL-A22`), as it does for a Situation track outside its level's topics.

### The questions are a bend, not a rule

A citizenship test page closes with `## Questions`, after its track, listing the catalogue questions the page answers. No other page has this section, so it is not added to the topics rules. Each page bends `OL-S41` in a comment above the heading, with the reason, and the bend is listed for review like any other.

The questions are a one-column table whose cells are `{stack}` German | English pairs, worded as in the catalogue. A page answers its questions through its words and its track, which state the facts in plain German. It never shows the answer beside a question, so the page teaches the German a learner needs to recognise the right answer rather than a list to memorise.

## Consequences

- `ol check`, `ol validate` and `ol wanted` read the pages of every declared section, after the levels.
- The docs build builds a section like any other directory, and its pages render as topics pages do. Related articles groups a section page with the topics pages.
- A repository that declares no section is checked exactly as before. Content valid under 0.38.0 stays valid.
- The app imports a section's tracks as their own group, under the section's title, not mixed into the topics of B1.
- A link from a page of another level to a section page takes a B1 level badge, as a link to any B1 page does, and a section page may name only B1's skills.
- `ol migrate`, which gave the pages of the levels their labels, does not label section pages: a section page is written with its label.
- A second section is a new entry in `open-language.yml` and a new directory, with no change to the engine.
