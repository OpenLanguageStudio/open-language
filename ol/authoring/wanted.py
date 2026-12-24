"""Wanted pages: links in a page's text to articles that do not exist yet.

A writer links to the article a sentence needs, at the point where the reader
needs it, whether or not that article has been written. A page is linked by its
label (``ol.authoring.labels``), and a link to a page not written yet names the
label that page will have: the path it is meant to have, joined by hyphens::

    [the dative](#a1-grammar-cases-dativ)

A link to a label in the shape of a page's path that no page has is a wanted
page. It fails nothing. The build draws its text as plain text, and
``ol wanted`` lists every wanted label with the pages that link to it, so a
reviewer can decide which to write. The Related articles directive is not
text, and a label there that names no page still stops the build.

The source never changes: the link is drawn as plain text until a page with
that label exists, and the next build after that draws a live link with no edit
to the linking page. So a link carries its own text, and a link with none to a
page not written yet is an error, as is a missing label that looks like a typo
for one that exists (``ol.authoring.labels.near_label``).

Path links, ``[the dative](/a1/grammar/cases/dativ.md)``, are what pages were
linked by before labels. ``page_link`` still reads them, for ``ol migrate`` and
for the check that turns them away.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from pathlib import Path

from ol.authoring.components import unfenced_lines
from ol.authoring.related import resolve
from ol.workspace import ROOT_EXCLUDES, page_path

LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)")
_EXTERNAL = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


def page_link(docname: str, target: str) -> str | None:
    """The page a link names, or None when it names no page.

    Args:
        docname: The page that holds the link, such as ``a1/how-to/greet``.
        target: The link's target as written.

    Returns:
        The target's page name, such as ``a1/grammar/cases/dativ``.
    """
    if _EXTERNAL.match(target) or target.startswith("#"):
        return None
    path = target.partition("#")[0]
    if path.endswith(".md"):
        path = path[: -len(".md")]
    elif "/" not in path or "." in path.rsplit("/", 1)[-1] or path.endswith("/"):
        return None
    return resolve(docname, path) if path else None


def words_of(page: str) -> str:
    """The text a wanted page's link shows when it has none of its own.

    Args:
        page: The page name, such as ``a1/grammar/cases/dativ``.

    Returns:
        The last part of the name as words, such as ``Dativ``.
    """
    words = page.rsplit("/", 1)[-1].replace("-", " ").replace("_", " ").strip()
    return words[:1].upper() + words[1:]


def page_links(body: str, docname: str, offset: int = 0) -> list[tuple[int, str, str]]:
    """The links in a page's text that name a page.

    Code blocks and inline code are not text.

    Args:
        body: The page's Markdown, without its front matter.
        docname: The page's name.
        offset: Lines above ``body`` in the file.

    Returns:
        Each link's line, its text and the page it names, in page order.
    """
    found = []
    for line_no, line in unfenced_lines(body, offset):
        for m in LINK.finditer(line):
            page = page_link(docname, m[2])
            if page is not None and page != docname:
                found.append((line_no, m[1], page))
    return found


def edit_distance(a: str, b: str) -> int:
    """How many letters to add, remove or change to turn one word into the other."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(
                min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y))
            )
        previous = current
    return previous[-1]


def near_page(page: str, pages: Iterable[str]) -> str | None:
    """The existing page a missing page's name looks like a typo for.

    A page in the same directory whose file name is a small edit away (one
    letter for a name of five letters or fewer, two for a longer one), or a
    page of the same file name in another directory. ``index`` pages share
    their file name and are matched by directory only.

    Args:
        page: The missing page's name, such as ``a1/grammar/akusativ``.
        pages: The names of the pages that exist.

    Returns:
        The closest existing page, or None when none is close.
    """
    folder, _, name = page.rpartition("/")
    allowed = 1 if len(name) <= 5 else 2
    best: tuple[int, str] | None = None
    elsewhere = []
    for other in pages:
        other_folder, _, other_name = other.rpartition("/")
        if other_folder == folder:
            distance = edit_distance(name, other_name)
            if 0 < distance <= allowed and (best is None or (distance, other) < best):
                best = (distance, other)
        elif other_name == name and name != "index":
            elsewhere.append(other)
    if best:
        return best[1]
    return min(elsewhere) if elsewhere else None


def workspace_pages(workspace: Path) -> set[str]:
    """The names of every page in a language repository."""
    names = set()
    for path in workspace.rglob("*.md"):
        parts = page_path(path, workspace)
        if (
            parts
            and parts[0] not in ROOT_EXCLUDES
            and not any(part.startswith((".", "_")) for part in parts)
        ):
            names.add("/".join(parts))
    return names


def missing_links(
    body: str, docname: str, exists: Callable[[str], bool], offset: int = 0
) -> list[tuple[int, str]]:
    """The links in a page's text to pages that do not exist.

    Code blocks and inline code are not text.

    Args:
        body: The page's Markdown, without its front matter.
        docname: The page's name.
        exists: Whether a page name is a page.
        offset: Lines above ``body`` in the file.

    Returns:
        Each link's line and the page it names, in page order.
    """
    return [
        (line, page)
        for line, _text, page in page_links(body, docname, offset)
        if not exists(page)
    ]


def words_of_label(label: str) -> str:
    """The text a wanted label's link shows when it has none of its own.

    Args:
        label: The label, such as ``a1-grammar-cases-dativ``.

    Returns:
        Its last part as a word, such as ``Dativ``.
    """
    return words_of(label.rsplit("-", 1)[-1])


def label_links(body: str, offset: int = 0) -> list[tuple[int, str, str]]:
    """The links by label in a page's text.

    Code blocks and inline code are not text.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Returns:
        Each link's line, its text and the label it names, in page order.
    """
    from ol.authoring.labels import LABEL_LINK

    return [
        (line_no, m[1], m[2])
        for line_no, line in unfenced_lines(body, offset)
        for m in LABEL_LINK.finditer(line)
    ]


def wanted_pages(workspace: Path, files: Iterable[Path]) -> dict[str, list[str]]:
    """Every wanted page, by the label it will have, with the pages that link to it.

    A label that stands above a section of a page, not only above its title,
    exists. A missing label that looks like a typo for one that exists is a
    broken link, not a wanted page, and is left out.

    Args:
        workspace: The language repository's root.
        files: The pages to read.

    Returns:
        Each wanted label, in order, mapped to the names of the pages that link
        to it, in order.
    """
    from ol.authoring.labels import is_page_label, near_label, targets
    from ol.authoring.validate import split_frontmatter

    labels = targets(workspace)
    wanted: dict[str, set[str]] = {}
    for path in files:
        parts = page_path(path, workspace)
        if parts is None:
            continue
        docname = "/".join(parts)
        _fm, body = split_frontmatter(path.read_text(encoding="utf-8"))
        for _line, _text, label in label_links(body):
            if (
                label not in labels
                and is_page_label(label, workspace)
                and near_label(label, labels) is None
            ):
                wanted.setdefault(label, set()).add(docname)
    return {label: sorted(wanted[label]) for label in sorted(wanted)}
