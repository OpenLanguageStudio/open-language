"""The related articles an article lists in its Related articles section.

An article names the pages a reader may want next by their labels, in the
``related-articles`` directive, the one thing its ``## Related articles``
section holds::

    ## Related articles

    :::{related-articles}
    a1-grammar-verbs-sein-und-haben
    a1-how-to-choose-between-du-and-sie
    :::

The build draws the list grouped by kind of page. The ``related:`` key in the
front matter, which held page paths, is retired: ``ol migrate`` moves it here.
"""

from __future__ import annotations

import posixpath
import re

KEY = "related"
"""The retired front matter key."""
DIRECTIVE = "related-articles"
_OPEN = re.compile(r"^:::\{related-articles\}\s*$")


def resolve(docname: str, entry: str) -> str:
    """The page name an entry points at.

    Args:
        docname: The page that holds the entry, such as ``a1/how-to/greet``.
        entry: The entry as written.

    Returns:
        The target's page name, such as ``a1/grammar/verbs/sein-und-haben``.
    """
    if entry.startswith("/"):
        return posixpath.normpath(entry[1:])
    return posixpath.normpath(posixpath.join(posixpath.dirname(docname), entry))


def directive_entries(body: str, offset: int = 0) -> list[tuple[int, str]]:
    """The labels each ``related-articles`` directive of a page lists.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Returns:
        Each label with its line, in page order.
    """
    found = []
    inside = False
    for number, line in enumerate(body.splitlines(), offset + 1):
        if not inside:
            inside = bool(_OPEN.match(line))
        elif line.strip() == ":::":
            inside = False
        elif line.strip() and not line.strip().startswith(":"):
            found.append((number, line.strip()))
    return found


def check_entries(
    rep,
    fm: dict | None,
    body: str,
    docname: str,
    index: dict[str, list[str]] | None,
    offset: int = 0,
):
    """Each entry is the label of another page that exists, and front matter has none.

    Args:
        rep: The page's report.
        fm: The page's front matter.
        body: The page's Markdown, without its front matter.
        docname: The page's name.
        index: The repository's labels, each with its pages, or None outside one.
        offset: Lines above ``body`` in the file.
    """
    if fm and KEY in fm:
        rep.error(
            "front matter 'related:' is retired: list the pages by their labels "
            "in ':::{related-articles}' under '## Related articles' (ol migrate "
            "moves them)",
            code="OL-F10",
        )
    if index is None:
        return
    seen = set()
    for line, label in directive_entries(body, offset):
        names = index.get(label)
        if label in seen:
            rep.error(
                f"line {line}: '{label}' is listed twice under Related articles",
                code="OL-L7",
            )
        seen.add(label)
        if not names:
            rep.error(
                f"line {line}: Related articles lists '{label}', which is the label "
                "of no page",
                code="OL-L8",
            )
        elif docname in names:
            rep.error(
                f"line {line}: Related articles lists the page itself", code="OL-L9"
            )
