"""Phrasings that repeat across pages until a reader notices them.

Three are checked, each in the author's English only (prose and list items,
with italic, bold, code and roles masked, so words of the language taught are
never read):

- OL-W42: "matters" as a verb ("three things matter", "the one word that
  matters"). The noun ("a separate matter", "a matter of habit") and the
  negation ("it does not matter which", "no matter") pass.
- OL-W43: a count announced before the things it counts ("takes one calm
  sentence", "needs three things"). Only *takes*, *needs* and *means* are
  read: "the apology is one sentence" and "every number is a single word"
  describe, and "takes two words" counts words literally, so all of those pass.
- OL-W44: the stock opening sentence, "To <do something> in <Language>, …" or
  "<Doing something> in <Language> takes/needs/means/uses/is …". A warning:
  one page may open this way; the fault is many pages doing it.
"""

from __future__ import annotations

import re

from ol.authoring.commas import runs

# Italic, bold, inline code, roles and link targets hold the language taught
# or markup, never the author's English.
MASKED = re.compile(
    r"\{[\w-]+\}`[^`]*`|`[^`]*`|\]\([^)]*\)|<[^>\n]*>"
    r"|\*\*[^*\n]+?\*\*|(?<![\w*])\*[^*\n]+?\*(?![\w*])|(?<!\w)_[^_\n]+?_(?!\w)"
)

MATTERS = re.compile(r"\bmatters?\b(?! of\b)", re.I)
# What comes right before a "matter" that is not the verb: a negation, or a
# determiner and at most one word that is not a plural noun ("a separate matter",
# but "the questions matter" is the verb).
NEGATED = re.compile(r"(?:\b(?:not|never|no)|n['’]t)\s+$", re.I)
NOUN_MATTER = re.compile(
    r"\b(?:a|an|the|this|that|another|any|such|each|every)(?:\s+[a-z]*[a-rt-z])?\s+$",
    re.I,
)
NOUN_MATTERS = re.compile(r"\b(?:the|these|those|such|other|make|in)\s+$", re.I)

COUNT = re.compile(
    r"\b(?:takes|needs|means)\s+(?:only\s+|just\s+|mostly\s+)?"
    r"(?:one|two|three|four|five|a\s+few|a\s+handful\s+of|a\s+single|a\s+short)\b"
    r"(?:\s+[a-z]+){0,3}?\s+"
    r"(?:sentences?|phrases?|questions?|requests?|steps|moves|things)\b"
)

# "His own news takes four sentences" describes a part of the model text, the
# way "the apology is one sentence" does: a sentence opening on a determiner or
# a possessive with "takes" and a count of sentences passes.
DESCRIBES_PART = re.compile(
    r"^(?:The|His|Her|Its|Their|This)\b[^,:;]*\btakes\s+[a-z ]*\bsentences?\b"
)

SENTENCE_END = re.compile(r"[.!?](?=\s|$)")


def sentence_start(text: str, pos: int) -> int:
    """Where the sentence holding ``pos`` starts in ``text``.

    Args:
        text: A run of prose.
        pos: A position in ``text``.

    Returns:
        The position of the sentence's first character.
    """
    begun = 0
    for end in SENTENCE_END.finditer(text, 0, pos):
        begun = end.end()
    return len(text) - len(text[begun:].lstrip()) if begun else 0


def masked(text: str) -> str:
    """``text`` with italic, bold, code, roles and link targets blanked.

    Args:
        text: A run of prose.

    Returns:
        The text, the same length, each masked span replaced by ``§``.
    """
    return MASKED.sub(lambda m: "§" * len(m.group()), text)


def joined(run) -> tuple[str, list[tuple[int, int]]]:
    """A run's lines joined with spaces, and where each line starts.

    Args:
        run: Lines read as one run of text, with their file line numbers.

    Returns:
        The masked text, and each line's start in it with its file line.
    """
    text, starts = "", []
    for number, part in run:
        starts.append((len(text), number))
        text += part + " "
    return masked(text), starts


def line_at(starts: list[tuple[int, int]], pos: int) -> int:
    """The file line that holds position ``pos`` of a joined run.

    Args:
        starts: Each line's start in the run, with its file line.
        pos: A position in the run.

    Returns:
        The file line.
    """
    return max(number for start, number in starts if start <= pos)


def verb_matters(text: str):
    """Each "matter" or "matters" in ``text`` used as a verb.

    Args:
        text: A run of prose, masked.

    Yields:
        The match of each one.
    """
    for m in MATTERS.finditer(text):
        before = text[: m.start()]
        if NEGATED.search(before):
            continue
        noun = NOUN_MATTERS if m.group().lower() == "matters" else NOUN_MATTER
        if noun.search(before):
            continue
        yield m


def check_matters_and_counts(rep, body: str, offset: int = 0):
    """Report "matters" as a verb (OL-W42) and an announced count (OL-W43).

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.
    """
    for kind, run in runs(body, offset):
        if kind != "prose":
            continue
        text, starts = joined(run)
        for m in verb_matters(text):
            line = line_at(starts, m.start())
            rep.error(
                f"line {line}: '{m.group()}' stands in for the reason: say what "
                "happens, or what goes wrong without it",
                rule="OL-W42",
                line=line,
            )
        for m in COUNT.finditer(text):
            begun = sentence_start(text, m.start())
            if DESCRIBES_PART.match(text[begun : m.end()]):
                continue
            line = line_at(starts, m.start())
            phrase = " ".join(m.group().split())
            rep.error(
                f"line {line}: '{phrase}' announces a count before the things: "
                "give the things",
                rule="OL-W43",
                line=line,
            )


def lead_templates(language: str) -> tuple[re.Pattern, ...]:
    """The stock opening sentences for a course in ``language``.

    Args:
        language: The language the course teaches, such as ``German``.

    Returns:
        One pattern for each form.
    """
    name = re.escape(language)
    return (
        re.compile(rf"^To [a-z]+ [^,]{{0,60}}\b(?:in|into) {name}\b[^,]*,"),
        re.compile(
            rf"^[A-Z][a-z]+ing [^.,]{{0,80}}\bin {name}\b(?:,[^.]*?,)?\s+"
            r"(?:mostly |only |just )?(?:takes|needs|means|uses|is)\b"
        ),
    )


def check_lead_template(rep, lead: str, line: int | None, language: str | None):
    """Warn when the page's first sentence is the stock opening (OL-W44).

    Args:
        rep: The page's report.
        lead: The lead paragraph's text.
        line: The lead's first line in the file.
        language: The language the course teaches, as ``open-language.yml``
            names it.
    """
    if not lead or not language:
        return
    text = masked(lead)
    end = SENTENCE_END.search(text)
    first = text[: end.start() + 1] if end else text
    if any(t.search(first) for t in lead_templates(language)):
        rep.warn(
            f"line {line}: the opening sentence follows the form many pages open "
            f"with ('To … in {language}, …' or '… in {language} takes …'): open "
            "on the situation or an example",
            rule="OL-W44",
            line=line,
        )
