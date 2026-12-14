# 6. Situation pages live in topics

- **Status:** Accepted, 2026-12-14. Supersedes the category and the track address of ADR 2.

## Context

ADR 2 made Situations a category of their own, `<level>/situations/`, and ADR 4 split vocabulary into series and topics, with topics grouped by domain: `a1/topics/people-and-relationships/`, `a1/topics/travel-and-transport/` and so on. A scene such as *At a party* belongs to a domain as clearly as the *Family* pack does, and a learner looking at people and relationships should find both side by side. A separate category split a domain in two and added a sixth entry to every level's menu for a handful of pages.

The validator took a page's type from its folder. A Situation written inside a topics group was checked as a word pack: it failed the running-number rule and the pack's layout, and no Situation check ran on it.

## Decision

### A page type inside Topics

A Situation page is a page type inside the Topics category, not a category. It sits in the topics group of its scene, `<level>/topics/<group>/<name>.md`, beside the packs of that field, and the group's index lists it in its toctree. Its file name is the scene in English and takes no running number. The page itself keeps the shape ADR 2 gave it.

### The `how-to:` list marks it

Every Situation page already names the how-to articles it puts to use in its front matter, `how-to:`, and no word pack has that key. So the list is the signal: a page under `<level>/topics/` whose front matter has `how-to:` is a Situation page, and `ol validate` holds it to the Situation rules. Without the key, the page is a word pack. A page under topics that has `## What to listen for` but no `how-to:` fails with an error naming the missing list, so an author who forgets it is not left with a pack's errors. `ol validate --type situations` still checks any page as one.

A second key such as `type: situation` was considered and not taken: it would be one more thing to keep in step with a list every Situation must have anyway.

### Its track is a topics track

A Situation's track is addressed like every topics track: `<level>/topics/<name>`, the level, the category and a name, without the group. *At a party* at A1 is `a1/topics/at-a-party`. `ol validate` warns about a Situation track whose level or category is anything else. The name is not tied to the file name, as for every track.

### The `situations/` category is retired

No language repository has a page under `situations/` on its main branch, so the category is retired rather than kept beside the new home. A page under `<level>/situations/` fails with an error saying where Situation pages live, and the menu treats a `situations/` directory as any other unknown category.

## Consequences

- The menu, the level index, the Introduction and the category index templates list five categories: how-to, grammar, writing, vocabulary, topics.
- The build finds Situation pages by their front matter under `topics/`, wherever the group. A how-to article's Related articles lists every Situation page naming it, ordered by level, then by the group's place in the level's topics index, then by the page's place in the group's index. Under Related articles Situation pages keep a group of their own, Situations, after How to, apart from the packs beside them.
- A how-to article named by a Situation page in any topics group drops its When to use it notice, as before.
- The app imports Situation tracks under `<level>/topics/`, with the other topics tracks.
