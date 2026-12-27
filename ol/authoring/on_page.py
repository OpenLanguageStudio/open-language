"""What a page promises elsewhere is on the page itself.

Three checks, run on every page ``ol validate`` reads:

- An examples box line plays (OL-W21). Every sentence in an ``ol-examples``
  box is a line of a track on the same page, said by the box's presenter.
  The two are compared the way a reader hears them: roles, case,
  punctuation and spacing aside.
- Every keyword appears on the page (OL-W29), in its text, a table cell, a
  box or the ``target-title:`` the build draws with the title. A word pack
  is exempt: a vocabulary pack, or a page under topics/ that is not a
  situation.
- The description fits a search snippet (OL-F5), on an index page as on an
  article, and the ``property=og:description`` a page carries is its
  ``description`` (OL-F23), so a search result and a shared link say the
  same thing.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from ol.blocks import Block, BlockReader, Box

#: A role, ``{akk}`diesen Käse```, which a reader sees as its text.
ROLE = re.compile(r"\{\w+\}`([^`]*)`")
EXAMPLES_BOX = re.compile(r"^:::\{ol-examples\}\s*$")
OPTION = re.compile(r"^:[\w-]+:")


def heard(text: str) -> str:
    """A sentence or a page's text as words alone.

    Roles keep their text. Case, punctuation and runs of spacing go, so
    ``{akk}`Den` Käse, bitte!`` and ``den Käse bitte`` are the same.

    Args:
        text: Any text from a page.

    Returns:
        The words, lower case, one space between each.
    """
    text = ROLE.sub(r"\1", text)
    text = re.sub(r"[^\w\s]", "", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def box_lines(body: str, offset: int = 0) -> Iterable[tuple[int, str, str]]:
    """Each sentence of each examples box, with its line and who says it.

    In a ``dialogue`` box a line opening with one of the box's presenters
    and a colon is said by that presenter. Any other line is said by the
    box's first presenter.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Yields:
        The file line, the presenter's slug and the sentence as written.
    """
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        if not EXAMPLES_BOX.match(lines[i].strip()):
            i += 1
            continue
        start = i + 1
        i = start
        while i < len(lines) and lines[i].strip() != ":::":
            i += 1
        inside = lines[start:i]
        options, _ = BlockReader().options(inside)
        box = Box.read(options, [])
        presenters = box.presenters
        for number, line in enumerate(inside, start + 1 + offset):
            text = line.strip()
            if not text or text.startswith(": ") or OPTION.match(text):
                continue
            who = presenters[0] if presenters else ""
            named = re.match(r"^(\w+):\s+(.*)$", text)
            if box.mode == "dialogue" and named and named.group(1) in presenters:
                who, text = named.group(1), named.group(2)
            yield number, who, text
        i += 1


def check_box_lines(rep, body: str, blocks: list[Block], offset: int = 0):
    """Every examples box line is a track line on the page, said by its presenter.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        blocks: The page's audio-examples blocks.
        offset: Lines above ``body`` in the file.
    """
    spoken: dict[str, set[str]] = {}
    for block in blocks:
        for example in block.examples:
            spoken.setdefault(example.presenter, set()).add(heard(example.sentence))
    for number, who, text in box_lines(body, offset):
        if heard(text) not in spoken.get(who, set()):
            rep.warn(
                f"examples box line {number}: {text!r} is not a line {who or 'anyone'} "
                "says in a track on this page, so it needs a recording of its "
                "own. Copy it word for word from a track line, or bend this "
                "where a line shown only in the box is the point",
                rule="OL-W21",
                line=number,
            )


def html_meta(fm: dict | None) -> dict:
    """The page's ``myst.html_meta``.

    Args:
        fm: The page's front matter.

    Returns:
        The mapping, or an empty one when the page has none.
    """
    if not isinstance(fm, dict):
        return {}
    meta = (fm.get("myst") or {}).get("html_meta") or fm.get("html_meta") or {}
    return meta if isinstance(meta, dict) else {}


def keywords(meta: dict) -> list[str]:
    """The phrases of ``keywords``.

    Args:
        meta: The page's ``html_meta``.

    Returns:
        Each phrase, from a comma-separated string or a list.
    """
    raw = meta.get("keywords") or ""
    phrases = raw if isinstance(raw, list) else str(raw).split(",")
    return [str(phrase).strip() for phrase in phrases if str(phrase).strip()]


def check_keywords(rep, fm: dict | None, body: str, path: Path, ctype: str | None):
    """Every keyword appears somewhere in the page's text (OL-W29).

    A word pack is exempt: its keywords are what a learner searches for, and it
    has no prose to hold them. A situation page is not a pack.

    Args:
        rep: The page's report.
        fm: The page's front matter.
        body: The page's Markdown, without its front matter.
        path: The page's file.
        ctype: The page's type, as ``ol validate`` reads it from its path.
    """
    pack = ctype == "vocabulary" or (ctype == "topics" and "topics" in path.parts)
    if pack and path.name != "index.md":
        return
    title = fm.get("target-title") if isinstance(fm, dict) else None
    page = heard(f"{title if isinstance(title, str) else ''}\n{body}")
    for phrase in keywords(html_meta(fm)):
        if heard(phrase) not in page:
            rep.error(
                f"keyword {phrase!r} appears nowhere on the page: use it in a "
                "sentence or a table cell, or drop it from keywords",
                rule="OL-W29",
                line=rep.anchor("front-matter:keywords"),
            )


def check_description(rep, fm: dict | None, limit: int):
    """The description fits a search snippet, and a shared link says the same.

    Args:
        rep: The page's report.
        fm: The page's front matter.
        limit: The most characters a description may have.
    """
    meta = html_meta(fm)
    description = str(meta.get("description") or "")
    if len(description) > limit:
        rep.error(
            f"html_meta.description is {len(description)} characters (maximum {limit})",
            code="OL-F5",
        )
    og = meta.get("property=og:description")
    if og and og != description:
        rep.error(
            "html_meta 'property=og:description' differs from 'description': a "
            "shared link and a search result say the same thing, so copy the "
            "description",
            code="OL-F23",
        )
