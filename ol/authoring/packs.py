"""Word packs: the vocabulary series and the topics (ADR 4).

A vocabulary pack belongs to a series, words that share one rule of the
language, and a topics pack to a word field. Both are numbered in the file
name (``regular-verbs-2``, ``family-1``) and hold ``pack_words`` words, except
a pack of a series listed under ``closed_sets`` in ``specs.yml``, which holds
the whole set, however many that is.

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
    """The word table holds ``min_pack_words`` to ``max_pack_words`` words.

    A pack of other than ``pack_words`` words is a warning for the reviewer.
    A closed set holds the whole set: it is held only to the maximum.

    Args:
        rep: The page's report.
        words: The rows of the word table, or None when the page has none.
        spec: The category's entry in ``specs.yml``.
        path: The pack's file.
    """
    if words is None:
        return
    lo, hi = spec["min_pack_words"], spec["max_pack_words"]
    if is_closed_set(path, spec):
        if words > hi:
            rep.error(
                f"word list has {words} words (a closed set carries at most {hi})"
            )
        return
    if not lo <= words <= hi:
        rep.error(f"word list has {words} words (a pack carries {lo} to {hi})")
        return
    size = spec.get("pack_words")
    if size and words != size:
        rep.warn(
            f"word list has {words} words: a pack holds exactly {size}, and words "
            "from beyond the level's word list may fill it"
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
                f"its title names the set alone, as in '{rank['name']}'"
            )
            return rank["name"]
        expected = ranks(number, spec.get("pack_words") or 10)
        given = (
            f"Top {rank['top']}" if rank["top"] else f"{rank['low']} to {rank['high']}"
        )
        if given != expected:
            rep.error(
                f"title '{title}' gives '{given}': pack {number} of its series is "
                f"'{rank['name']}: {expected}'"
            )
        return rank["name"]
    trailing = _TRAILING_NUMBER.match(title)
    if trailing and (ctype == "topics" or closed):
        if int(trailing["number"]) != number:
            rep.error(
                f"title '{title}' ends in {trailing['number']}: the file name "
                f"numbers this pack {number}"
            )
        return trailing["name"]
    return title
