"""Word packs: the vocabulary series and the topics (ADR 4).

A vocabulary pack belongs to a series, words that share one rule of the
language, and a topics pack to a word field. Both are numbered in the file
name (``regular-verbs-2``, ``family-1``). A series pack holds ``pack_words``
words and a topics pack about that many, nouns and verbs together, and a pack
of a series listed under ``closed_sets`` in ``specs.yml`` holds the whole set,
however many that is. Counts are for the reviewer: they warn, never fail.

A series pack's title gives its ranks, from the pack number: pack 1 is
"Top 10", pack 2 "11 to 20". A topics pack's title may end in its number,
"Family 1". A closed set's title carries no rank, and may end in its number
from the second pack on. These numbers are the only ones a pack title holds.
"""

from __future__ import annotations

import re
from pathlib import Path

PACK_CATEGORIES = ("vocabulary", "topics")
"""The categories whose articles are word packs."""

_NUMBERED = re.compile(r"^(?P<series>.+)-(?P<number>\d+)$")
_RANK = re.compile(
    r"^(?P<name>.+?): (?:Top (?P<top>\d+)|(?P<low>\d+) to (?P<high>\d+))$"
)
_TRAILING_NUMBER = re.compile(r"^(?P<name>.+?) (?P<number>\d+)$")


def without_ranks(title: str) -> str:
    """A pack title without its ranks: "Regular verbs: 11 to 20" is "Regular verbs".

    Args:
        title: The H1, as plain text.

    Returns:
        The name before the ranks, or the title unchanged when it gives none.
    """
    rank = _RANK.match(title)
    return rank["name"] if rank else title


def series(path: Path) -> tuple[str, int | None]:
    """The series (or topic) a pack belongs to, and its pack number.

    Args:
        path: The pack's file.

    Returns:
        The file name without its running number, and the number, or the
        whole file name and None when it has no number.
    """
    found = _NUMBERED.match(path.stem)
    if not found:
        return path.stem, None
    return found["series"], int(found["number"])


def is_closed_set(path: Path, spec: dict) -> bool:
    """Whether the pack belongs to a series listed under ``closed_sets``."""
    return series(path)[0] in (spec.get("closed_sets") or ())


def ranks(number: int, size: int) -> str:
    """The ranks a series pack's title gives: "Top 10", "11 to 20"."""
    if number == 1:
        return f"Top {size}"
    return f"{(number - 1) * size + 1} to {number * size}"


def check_size(rep, words: int | None, spec: dict, path: Path):
    """A pack holds about ``pack_words`` words, as a warning for the reviewer.

    A category with ``pack_words_range`` warns outside that range, any other
    warns at any count but ``pack_words``. A closed set holds the whole set,
    so its count is not checked.

    Args:
        rep: The page's report.
        words: The words of the word tables, or None when the page has none.
        spec: The category's entry in ``specs.yml``.
        path: The pack's file.
    """
    if words is None or is_closed_set(path, spec):
        return
    size = spec["pack_words"]
    span = spec.get("pack_words_range")
    if span:
        lo, hi = span
        if not lo <= words <= hi:
            rep.warn(
                f"word list has {words} words: a pack holds about {size} "
                f"({lo} to {hi}), nouns and verbs together",
                code="OL-S72",
            )
        return
    if words != size:
        rep.warn(
            f"word list has {words} words: a pack holds {size}, and words "
            "from beyond the level's word list may fill it",
            code="OL-S73",
        )


def title_without_numbers(rep, title: str, spec: dict, ctype: str, path: Path) -> str:
    """The title with the pack numbers it may carry taken off.

    A number that does not match the pack's file name is an error here, so the
    caller's no-number rule reads only what is left.

    Args:
        rep: The page's report.
        title: The H1, as plain text.
        spec: The category's entry in ``specs.yml``.
        ctype: The article's category.
        path: The pack's file.

    Returns:
        The title without the numbers a pack title may hold.
    """
    _name, number = series(path)
    if number is None:
        return title
    closed = ctype == "vocabulary" and is_closed_set(path, spec)
    rank = _RANK.match(title)
    if rank and ctype == "vocabulary":
        if closed:
            rep.error(
                f"title '{title}' gives ranks: a closed set is learned whole, so "
                f"its title names the set alone, as in '{rank['name']}'",
                code="OL-S6",
            )
            return rank["name"]
        expected = ranks(number, spec.get("pack_words") or 10)
        given = (
            f"Top {rank['top']}" if rank["top"] else f"{rank['low']} to {rank['high']}"
        )
        if given != expected:
            rep.error(
                f"title '{title}' gives '{given}': pack {number} of its series is "
                f"'{rank['name']}: {expected}'",
                code="OL-S7",
            )
        return rank["name"]
    trailing = _TRAILING_NUMBER.match(title)
    if trailing and (ctype == "topics" or closed):
        if int(trailing["number"]) != number:
            rep.error(
                f"title '{title}' ends in {trailing['number']}: the file name "
                f"numbers this pack {number}",
                code="OL-S8",
            )
        return trailing["name"]
    return title
