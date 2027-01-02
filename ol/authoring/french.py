"""The no-break space French writes at its punctuation (OL-S109).

French puts a no-break space before ``?``, ``!``, ``:`` and ``;``, after ``«``
and before ``»``: ``Vraiment ?``, ``Il dit : « Oui. »``. An ordinary space
there lets a line break leave the mark alone at the start of the next line,
and a missing space is a typing error. U+00A0 is the fix; the narrow no-break
space U+202F passes as well.

The check runs only in a repository whose ``open-language.yml`` sets
``language_code: fr``, and reads only the French a page gives the learner:

- every sentence line of an ``ol-examples`` box and of an audio-examples
  block, without a dialogue line's presenter slug and never its translation;
- every span written with the ``fr`` role, and the phrase side of every
  ``stack`` pair.

The English prose is never read. A colon between two digits (``10:30``), a
colon that opens ``//`` and a mark straight after another (``Quoi ?!``) pass.
A line gets one finding, naming its first fault.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from ol.authoring.commas import runs
from ol.authoring.components import unfenced_lines
from ol.blocks import BlockReader

LANGUAGE = "fr"
"""The ``language_code`` the check runs for."""
NO_BREAK = "  "
"""The spaces that may stand at the marks: no-break and narrow no-break."""
BEFORE = "?!:;"
"""The marks a no-break space stands before."""
FOLLOWS = "?!…."
"""Marks that another of ``BEFORE`` may follow directly, as in ``Quoi ?!``."""
SLUG = re.compile(r"^[-a-z0-9_]+:(?:\s+|$)")
"""A dialogue line's presenter slug, ``lina: ``."""
ROLE = re.compile(r"\{([a-z][a-z0-9-]*)\}`([^`]*)`")
"""A role: its name, then its text."""
STACK_SPLIT = re.compile(r"\s+\\?\|\s+")
"""Between the phrase and its translation in a ``stack`` pair."""


def fault(text: str) -> str | None:
    """The first place ``text`` misses the no-break space French takes, described.

    Args:
        text: French, as the learner reads it.

    Returns:
        What is wrong and where, or None when every mark is spaced.
    """
    for i, char in enumerate(text):
        before, after = text[i - 1 : i], text[i + 1 : i + 2]
        if char in BEFORE:
            if not before or before in NO_BREAK or before in FOLLOWS:
                continue
            if char == ":" and (
                (before.isdigit() and after.isdigit()) or text.startswith("//", i + 1)
            ):
                continue
            where = text[max(0, i - 15) : i + 1].lstrip()
        elif char == "«":
            if not after or after in NO_BREAK:
                continue
            before = after
            where = text[i : i + 16].rstrip()
        elif char == "»":
            if not before or before in NO_BREAK:
                continue
            where = text[max(0, i - 15) : i + 1].lstrip()
        else:
            continue
        side = "after" if char == "«" else "before"
        space = "an ordinary space" if before == " " else "no space"
        return f"{space} {side} '{char}' in '{where}'"
    return None


def learner_lines(body: str, offset: int = 0) -> Iterator[tuple[int, str]]:
    """Yield each line of French the page gives the learner, with its file line.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Yields:
        The file line and the French on it: a box or track sentence, a span
        written with the ``fr`` role or the phrase side of a ``stack`` pair.
    """
    for kind, run in runs(body, offset):
        if kind != "sentence":
            continue
        for number, line in run:
            said = BlockReader.ROLE.sub(r"\1", SLUG.sub("", line, count=1))
            if said:
                yield number, said
    for number, line in unfenced_lines(body, offset):
        for m in ROLE.finditer(line):
            if m[1] == LANGUAGE:
                yield number, m[2]
            elif m[1] == "stack":
                yield number, STACK_SPLIT.split(m[2], maxsplit=1)[0]


def check_spacing(rep, body: str, offset: int = 0, language: str | None = None):
    """Warn about each line of French that misses a no-break space (OL-S109).

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.
        language: The repository's ``language_code``; anything but ``fr`` skips.
    """
    if language != LANGUAGE:
        return
    reported: set[int] = set()
    for number, text in learner_lines(body, offset):
        if number in reported or (found := fault(text)) is None:
            continue
        reported.add(number)
        rep.warn(
            f"line {number}: {found}: French writes a no-break space (U+00A0) "
            "before ? ! : ; and inside « », so a line break never leaves the mark "
            "alone at the start of a line",
            code="OL-S109",
            line=number,
        )
