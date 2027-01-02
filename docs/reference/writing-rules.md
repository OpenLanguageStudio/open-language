# Writing rules

These rules govern the wording and structure of every coursebook article, in every language.
The [page standard](page-standard.md) defines the checkable shape of a page. The
[authoring rules](authoring-rules.md) define files and front matter. Each rule states a
requirement and its reason. Examples are in German.

Rules for a single language are defined in that language's repository, in
`standards/writing-<language code>.md` (German: `DE-W1` onwards).

## Rule IDs

- Every rule has an ID: `OL-W<n>` in this file, `<LANG>-W<n>` in a language repository. Lint
  messages, review findings, and pull request and issue comments cite rules by ID.
- IDs are never renumbered or reused. A retired rule keeps its number and is marked *Retired*
  with the date. A new rule takes the next free number.
- A language rule may narrow a global rule for that language. It names the rule it narrows.

## Exceptions

An article may depart from a rule where the rule would harm the page. The departure is marked
in the source with the rule ID and the reason:
`<!-- OL-W8 bent: this page compares the two registers line by line -->`. On a line of its own
directly above the affected line, the comment bends that line only. Anywhere else, it bends the
whole page. The pull request states it. An unmarked departure is a review finding. Any check of
`ol validate` is bent the same way, by its code: see [Linting](linting.md).

## Purpose

**OL-W1. Teach what people say.** Forms heard in everyday speech are listed first, including
where a textbook form is considered more correct. *Ich bin Anna* is as common an opener as
*Ich heiße Anna*; both are listed. Reason: the course prepares readers for real conversations,
not exams.

**OL-W2. One article, one goal.** Every paragraph serves the page's goal. A fact that belongs to
another topic (which countries take *der*, on a page about introductions) is linked to the
article that covers it, not explained on the page. Reason: digressions pull the reader away
from the page's goal.

**OL-W3. Link to the article that should exist.** A point that needs its own explanation links
to the article that should hold it, in the sentence where it comes up. If that article does not
exist, the link is still written, with its own text (OL-W17) and the path the article will have
(`<level>/<category>/<file-name>`, per the authoring rules). No marker or TODO is added. Until
the article exists the link renders as plain text; the build turns it into a live link once the
article is written. `ol wanted` lists every such link. Wanted links are for further depth only:
the page teaches its goal fully without them. Reason: the coursebook grows from the gaps its
writers find.
- At review, each wanted link is accepted, which adds the article to the writing queue, or
  removed. No wanted link is merged untriaged.

## Structure

**OL-W4. Explanation sits where it is used.** The page does not open with a preview of all its
sections. One or two sentences of explanation go at the top of the section they explain,
before its table or examples. Reason: the explanation is needed next to the material it
explains.

**OL-W5. One paragraph, one idea.** Sentences on different topics (verbs, question endings, age)
belong in different sections. A paragraph that cannot take a single heading is split.

**OL-W6. The opening states the goal.** The lead states the goal itself, what is said and to
whom, without talking about the page (OL-W27).
An optional opening paragraph states the one idea that organises the page (on *Introduce
yourself*: register decides the questions). The opening never summarises the grammar that
follows.

**OL-W7. The target-language term appears once, under the title.** The H1 is in English. The
target-language name of the goal goes in `target-title:` in the front matter and renders with
the H1: under it, or above it as the eyebrow under sphinx-daisyui. A grammar page whose H1 opens on words of the language taught in italics, such as
*sein & haben*, has the English name in `target-title:` instead. The prose never restates it ("German calls it *sich vorstellen*"). A target-language
term in prose is translated in brackets at first use.

**OL-W8. Registers in tabs.** Phrases that exist in a formal and an informal version are shown
in a tab set, one tab per register, with an examples block in each tab. The language rules fix
the tab labels (German: DE-W1). This applies throughout the coursebook unless the page's point
is to mix registers.

**OL-W9. A track closes the section it practises.** A track may close any H2 or H3 section,
except the top of the page, the Summary and Related articles. A page with two tracks gives each
the section it practises, with the track at the end of it. Tracks are not stacked at the end of
the page.

**OL-W10.** *Retired.* A heading may repeat a track's title.

**OL-W11. Tables only with notes.** A phrase table requires a Notes column with content.
Phrases with nothing to note go in an `ol-examples` block, which also makes them playable.

**OL-W12. Asides are short and link onwards.** An aside is one or two sentences, followed by a
link to the article that covers the subject ("More in [Choose between du and Sie](…)"). It does
not re-teach another article.

**OL-W13. Culture notes use the `culture-note` directive,** placed where they fit, never a
`## Culture note` heading. They are short and concrete.

## Links

**OL-W14. Links sit in the text and point to articles.** An in-sentence link, at the point of
need, is the primary connection between pages. Related articles is limited to a few close
neighbours.

**OL-W15. An article link takes precedence over the glossary.** The glossary covers grammar
terms and target-language terms a general reader does not know (*dative*, *separable verb*).
Everyday words ("question word") take no glossary link. A basic grammar word ("verb") may keep
its glossary link. Where an article covers the term, the link goes to the article.

**OL-W16. A common mistake that another article explains links to it.**

**OL-W17. Every link has its own text.**
`[Countries and languages](#a1-vocabulary-countries-and-languages-1)`, never `[](…)`.
Reason: an empty link borrows the target's title, and an article not yet written has none.

## Accuracy

**OL-W18. Claims hold for the reader's language.** The instruction language is English. A
feature English shares is not presented as a surprise or a difference: German *Ich bin 36* is
English *I am 36*. A claim true only for speakers of another language is false here. English
means British and American English; a claim true of only one names that variety (floor
numbering, "half four").

**OL-W19. Common mistakes are real.** Only mistakes that learners with the reader's language
actually make are listed. None is invented to fill the section. *Wo kommst du?* for *Woher
kommst du?* is real; *Ich bin heiße Anna* is not. A form native speakers use, including in
casual speech (*Ich mag schwimmen*), is not a mistake; where it matters it is taught as
register.

**OL-W20. Every article is fact-checked before merge** by a reviewer who did not write it. The
reviewer checks every claim against OL-W18, every common mistake against OL-W19, every
target-language sentence for naturalness, and every wanted link (OL-W3).

## Playability

**OL-W21. Every example on the page plays.** A line in an `ol-examples` box is always playable;
only a full track may be locked. A box line is copied word for word from a track line and uses
that recording. `ol validate` warns about a box line no track on the page gives, said by the box's presenter, so a deliberate box-only line is bent.

## Style

**OL-W22. The tone is plain, warm and direct** throughout the coursebook.

**OL-W23. No AI-writing patterns:** stock vocabulary ("crucial", "seamless"), rule-of-three
padding, "not only… but also", inflated significance. Text that already reads well is not
rewritten.

**OL-W24. Short sentences, one job each.** A sentence that joins two topics with "and" is split.

**OL-W25. No filler sections.** A page has only the sections it needs.

**OL-W26.** No em dash in any text a reader or a platform sees.

**OL-W27.** Body prose does not talk about the course or the page: no "you will learn", no
"after this page", no "this article shows". Generic and instructional "you" is fine ("You say
*Guten Tag* to someone you don't know"), and at A1 and A2 it is the default: it is shorter and
warmer than "the speaker", "someone" or "one". No stock openers in the lead ("Learn how to…",
"After this page…"), and no heading addresses the reader.

**OL-W28.** Claims about third parties (exams, employers, stores, platforms) are hedged.

**OL-W29.** Every phrase in `keywords` appears on the page, in a body sentence or a table cell.
Teaching takes precedence over search ranking. A word pack is exempt: a vocabulary pack
(`<level>/vocabulary/`) or a topics pack (a page under `<level>/topics/` without `how-to:`). Its
keywords are what a learner searches for, such as "german reflexive verbs", and the pack has no
prose to hold them. A Situation page keeps the rule, like every other page. `ol validate` fails a keyword the page's text, tables, boxes and `target-title:` never give; front matter and comments do not count.

**OL-W30.** Give tracks to the presenters they suit where possible, and never write a first-person
line that clashes with what a presenter's profile says (an engineer who doesn't understand
computers). A line the profile doesn't mention is fine: profiles are short on purpose, and nobody
extends one to fit an example (a line about feeding a cat needs no cat in the profile). Gendered
forms fit the speaker.

**OL-W31.** Content contains no disclosure lines (AI voices, fictional presenters). The site
displays these.

**OL-W32.** Nothing the build generates is written by hand: previous/next links, section
numbers, the Related articles list from its labels.

**OL-W33.** Writing articles are correspondence, never form-filling.

**OL-W34. No side topics, not even to hang a link on.** A neighbouring topic is not dropped into
a paragraph only to link to it ("The negative of *ein* is *kein*, which belongs to negation").
Where the page truly needs the neighbour, the explanation says what it does ("To negate a noun,
German uses *kein* instead of *ein*") and then links. Each topic is taught on one page: a form
explained on one page (question words, on the questions page) is not explained again on
another, which links to it instead. Narrows OL-W2. Reason: a reader who asks "why is that
here?" has lost the page's goal, and two explanations of one form drift apart.

**OL-W35. Prose never re-reads a table.** The text around a table gives the rule the table
follows (what the ending depends on, which form it copies), never its cells in words. Where the
eye needs help, an example box with the changing part marked does the job. Reason: the reader
has the table in view, and a second copy in prose only adds length.

**OL-W36. Every reference names what it points to:** "the same endings as the *dieser* table
above", "the same endings as [*ein*](…)", never "the same endings" or "as above". A reference
far back up the page is replaced by a new example. Reason: an unnamed reference makes the
reader scroll and guess.

**OL-W37. A common mistake is the wrong form, the right form and the rule, in one line.** The
wrong form is in italics after an asterisk, an arrow follows, then the right form with the
changed word in bold, then a colon and one clause of reason that names the rule. The word the
reason explains links to the article that explains it: `*\*Ich komme von England.* → Ich komme **aus** England: origin takes *aus*.`, with
the link on *origin*. A specific sentence is the mistake only where learners really make that
exact one (OL-W19). Reason: the rule is what the reader can carry to the next sentence.

**OL-W38. A heading subtitle only where it would be searched for.** A section heading carries a
subtitle in the other language only when it is a word of the language taught or a grammar
term (*sein* takes "be", Separable verbs takes *Trennbare Verben*). A descriptive heading
("What a case does") takes none. The page standard defines its form. Reason: a subtitle helps
a reader who searches for the term, and no one searches for a translated description.

**OL-W39. Headings are compact noun phrases.** A heading has no leading article and no
possessive: "Staff questions", not "The staff's questions", and "Understanding staff", not
"Understanding the staff". The wording is corporate and declarative, and a heading never names
anyone. Reason: a short heading scans fast in the page contents, and a heading that names a
person reads as a story, not as the function the section teaches.

**OL-W40. Translations are direct.** An English translation renders the target-language words
as closely as natural English allows: *Geschwister* is "siblings", not "brothers or sisters",
and *Sie hat keine Geschwister* is "She has no siblings". A translation never swaps in a
different word or phrase because it is supposedly more usual in English. Translations are not
word-for-word where that breaks English grammar. Reason: learners map words one to one, and a
freer translation makes them wonder why the German doesn't use the words they see. What is
"usual" also differs between English-speaking places.

**OL-W41. No comma before "and" or "or" except at the end of a list.** A comma before a
word that joins two clauses ("and" and "or" in English, *und* and *oder* in German, *y*, *e*,
*o* and *u* in Spanish, *et* and *ou* in French) is dropped, or the sentence is split. The comma stays where it ends a
list of three or more items. The rule covers English prose and text in the language taught:
example lines, track lines and dialogue.
- Right: "My head hurts and my back hurts." *Ich gehe nach Hause und du bleibst hier.*
- Wrong: "My head hurts, and my back hurts." *Ich gehe nach Hause, und du bleibst hier.*
- Right, a list: "Shops, offices, and strangers get the formal greeting."

German needs a comma before *und* or *oder* where it closes an inserted clause or an
infinitive group: *Er sagte, dass er kommt, und ging.* The rule does not touch that comma.
`ol validate` reports a comma before one of these words when there is no other comma since
the start of the sentence and more than one word before the comma. That keeps a list, a
closing comma and an answer such as "Yes, and you?". Reason: the comma breaks
up a sentence that reads as one, and every language of the coursebook follows the same
habit.

**OL-W42. Say why, not that it matters.** "Matters" as a verb ("three things matter", "the
word that matters", "matters most") is replaced by the reason: what happens, or what goes
wrong without it.
- Right: "The article shows the case, so the ending can stay short."
- Wrong: "The article matters most."

The noun ("a separate matter", "a matter of habit") and the negation ("it does not matter
which") are fine. `ol validate` reports the verb as an error in English prose. Reason: the
word claims importance without giving it, and repeated on page after page it reads as a
habit.

**OL-W43. Give the things, not their number.** A sentence does not announce how many
sentences, phrases, questions, steps or things something takes before naming them.
- Right: "Paying the bill in a café starts with *Zahlen, bitte* and ends with the tip."
- Wrong: "Paying the bill in German takes one polite request and a few short answers."

A plain description passes: "The apology is one sentence", "Every number is a single word".
`ol validate` reports "takes", "needs" or "means" followed by a count and one of those nouns,
as an error in English prose. Reason: the count delays the content and tells the reader
nothing the list itself does not.

**OL-W44. Pages do not all open the same way.** The first sentence of a page avoids the forms
many pages already use: "To <do something> in <language>, …" and "<Doing something> in
<language> takes (or needs, means, uses, is) …". Open on the situation or an example.
- Right: "Shops, offices and strangers get *Guten Tag*. Friends get *Hallo*."
- Wrong: "To say hello in German, one short word is enough."

`ol validate` warns about the first sentence of the lead paragraph. A warning never fails a
page: one page may open this way where it reads best. Reason: a reader who moves from page to
page meets the same opening each time and stops reading it.
