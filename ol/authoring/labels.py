"""Page labels: the stable name a page is linked by.

Every page has one label, written as a MyST target on the line above its title::

    (a1-grammar-articles-artikel)=
    # Definite and indefinite articles

The label is the page's path when the page is first written, with ``/`` as
``-`` (``a1/grammar/articles/artikel`` is ``a1-grammar-articles-artikel``). It
never changes when the page moves, and no two pages share one. A link in the
text names a page by its label::

    [the articles](#a1-grammar-articles-artikel)

A link to a page not written yet names the label the page will have, the path
it is meant to have. It is a wanted page: the build draws its text as plain
text until a page with that label exists.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from ol.authoring.menu import CATEGORY_NAMES
from ol.levels import LEVELS
from ol.workspace import held, markdown_files, page_path

LABEL_LINE = re.compile(r"^\(([^()\s]+)\)=\s*$")
"""A MyST target on a line of its own: ``(a1-grammar-articles-artikel)=``."""
LABEL = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
"""What a label is made of: lower-case letters and digits, joined by hyphens."""
PAGE_LABEL = re.compile(
    rf"(?:{'|'.join(LEVELS)})-(?:{'|'.join(CATEGORY_NAMES)})-[a-z0-9-]+"
)
"""A label in the shape of an article's path, such as ``a1-grammar-dativ``.

A link to a label of this shape that no page has is a wanted page.
"""


def is_page_label(label: str, workspace: Path | None = None) -> bool:
    """Whether a label has the shape of a page's, so a link to it may be wanted.

    That is a label in the shape of an article's path (``PAGE_LABEL``), or the
    label of a page in a section ``open-language.yml`` declares, such as
    ``citizenship-berlin``.

    Args:
        label: The label a link names.
        workspace: The language repository's root, which declares the sections.

    Returns:
        True when a link to the label, if no page has it, is a wanted page.
    """
    from ol.sections import is_section_label

    return bool(PAGE_LABEL.fullmatch(label)) or is_section_label(label, workspace)


LABEL_LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(#([^)\s]+)\)")
"""A link by label: ``[text](#label)``."""


def label_of(docname: str) -> str:
    """The label a page gets when it is first written: its path, joined by hyphens.

    Args:
        docname: The page name, such as ``a1/grammar/articles/artikel``.

    A page at the top of the repository, such as ``glossary``, gets
    ``-page`` after its name, so the label is never also a page name, which
    would make a link to it ambiguous.

    Returns:
        The label, such as ``a1-grammar-articles-artikel`` or
        ``glossary-page``.
    """
    label = re.sub(r"[^a-z0-9]+", "-", docname.lower()).strip("-")
    return label if "/" in docname else f"{label}-page"


def page_label(body: str) -> tuple[int, str] | None:
    """The label above a page's title, with its line in ``body``.

    The label is the last target before the H1, with only blank lines and
    HTML comments between them. A bend for the title, such as
    ``<!-- OL-S1 bent: reason -->``, stands on the line above the H1, so it
    may stand between the label and the title. The build removes it, and the
    label goes to the title.

    Args:
        body: The page's Markdown, without its front matter.

    Returns:
        The line number (from 1) and the label, or None when the title has none.
    """
    found = None
    in_comment = False
    for number, line in enumerate(body.splitlines(), 1):
        text = line.strip()
        if not in_comment and text.startswith("<!--"):
            in_comment, text = True, text[2:]
        if in_comment:
            _, end, rest = text.partition("-->")
            if not end:
                continue
            in_comment = False
            if rest.strip():
                found = None
            continue
        if line.startswith("# "):
            return found
        if m := LABEL_LINE.match(line):
            found = (number, m[1])
        elif text:
            found = None
    return None


def pages(workspace: Path) -> list[tuple[str, Path]]:
    """Every page of a language repository, as page name and file.

    Listed once for a whole ``ol validate`` run, and on every call outside one.
    """

    def read() -> list[tuple[str, Path]]:
        found = []
        for path in markdown_files(workspace):
            if parts := page_path(path, workspace):
                found.append(("/".join(parts), path))
        return found

    return held(("pages", workspace.resolve()), read)


def _body(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[end + 4 :]
    return text


@lru_cache(maxsize=8)
def _index(workspace: Path, stamp: tuple) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for docname, path in pages(workspace):
        found = page_label(_body(path.read_text(encoding="utf-8")))
        if found:
            index.setdefault(found[1], []).append(docname)
    return index


def label_index(workspace: Path) -> dict[str, list[str]]:
    """Each label of a language repository, with the pages that have it.

    A label is meant to belong to one page; a list of two or more is a label
    used twice. The index is read again whenever a page changes.

    Args:
        workspace: The language repository's root.

    Returns:
        The labels, each mapped to the names of the pages it stands above.
    """
    stamp = held(
        ("stamp", workspace.resolve()),
        lambda: tuple(
            (docname, path.stat().st_mtime_ns) for docname, path in pages(workspace)
        ),
    )
    return _index(workspace.resolve(), stamp)


@lru_cache(maxsize=8)
def read_targets(workspace: Path, stamp: tuple) -> frozenset[str]:
    """Every target in a language repository, read once for each ``stamp``."""
    from ol.authoring.components import unfenced_lines

    found = set()
    for page in pages(workspace):
        for line in unfenced_lines(_body(page[1].read_text(encoding="utf-8"))):
            if m := LABEL_LINE.match(line[1]):
                found.add(m[1])
    return frozenset(found)


def targets(workspace: Path) -> frozenset[str]:
    """Every label a link can go to: each page's label and each section's.

    A page's label stands above its title; a section's stands above a heading
    further down, as in ``(a1-grammar-verbs-modal-verbs-can)=``. A link to
    either goes somewhere, so neither is a wanted page. A target in a code
    block is not one. The set is read again whenever a page changes.

    Args:
        workspace: The language repository's root.

    Returns:
        The labels.
    """
    stamp = held(
        ("stamp", workspace.resolve()),
        lambda: tuple(
            (docname, path.stat().st_mtime_ns) for docname, path in pages(workspace)
        ),
    )
    return read_targets(workspace.resolve(), stamp)


def _level(label: str) -> str | None:
    """The level a label names at its start, such as ``a1``, or None."""
    first = label.partition("-")[0]
    return first if first in LEVELS else None


def near_label(label: str, labels) -> str | None:
    """The label a missing label looks like a typo for, or None.

    Close is two letters away for a label of six letters or more, one for a
    shorter one. A label that names its level, such as ``a1-topics-at-the-doctors``,
    is close only to a label of the same level: ``a2-topics-at-the-doctors`` is a
    page of another level, not a typo, and the A1 page is a wanted page.

    Args:
        label: The label a link names.
        labels: The labels that exist.

    Returns:
        The closest label, or None when none is close.
    """
    from ol.authoring.wanted import edit_distance

    allowed = 1 if len(label) <= 5 else 2
    level = _level(label)
    best: tuple[int, str] | None = None
    for other in labels:
        if abs(len(other) - len(label)) > allowed:
            continue
        if level and _level(other) != level:
            continue
        distance = edit_distance(label, other)
        if 0 < distance <= allowed and (best is None or (distance, other) < best):
            best = (distance, other)
    return best[1] if best else None
