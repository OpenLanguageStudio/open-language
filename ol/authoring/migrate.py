"""``ol migrate``: move a language repository to labels, the Related articles
directive and heading subtitles.

One pass over every page makes four changes, and a second pass makes none:

1. A label goes on the line above each page's title, made from its path
   (``ol.authoring.labels``). A page that already has one keeps it.
2. Every link to a page by its path, ``[text](/a1/grammar/cases/dativ.md)``,
   becomes a link by the page's label, ``[text](#a1-grammar-cases-dativ)``.
   A link to a page that does not exist gets the label that page will have, so
   it stays a wanted page.
3. ``related:`` in the front matter, and a hand-written ``## Related articles``
   list of links, become the ``related-articles`` directive under
   ``## Related articles``. A how-to or situation article whose retired box
   links are drawn there gets the section too, so "On this page" names it,
   and loses the empty retired box.
4. A heading subtitle written as raw HTML,
   ``<p class="ol-target-title" ...>the</p>`` straight under an H2 or H3,
   becomes the ``subtitle`` directive.

Anything it cannot move is reported and left as written.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from ol.authoring.components import unfenced_lines
from ol.authoring.labels import LABEL, PAGE_LABEL, label_of, page_label, pages
from ol.authoring.related import DIRECTIVE, KEY, resolve
from ol.authoring.situations import (
    HOW_TO_BOX,
    SITUATIONS_BOX,
    front_matter,
    how_to_names,
)
from ol.authoring.wanted import LINK, page_link
from ol.levels import LEVELS

RELATED_HEADING = "## Related articles"
RAW_SUBTITLE = re.compile(r'^<p\s+class="ol-target-title"[^>]*>(?P<text>.*?)</p>\s*$')
HEADING = re.compile(r"^(#{1,6})\s")
INLINE_CODE = re.compile(r"`+[^`]*`+")
LIST_LINK = re.compile(r"^\s*[-*]\s+\[[^\]]*\]\(([^)\s]+)\)")
SITUATION = re.compile(rf"(?:{'|'.join(LEVELS)})/situations/(?!index$)[^/]+")
HOW_TO = re.compile(rf"(?:{'|'.join(LEVELS)})/how-to/(?!index$)[^/]+")
RETIRED_BOX = re.compile(
    rf"^:::\{{(?:{SITUATIONS_BOX}|{HOW_TO_BOX})\}}[ \t]*\n:::[ \t]*\n(?:[ \t]*\n)?",
    re.M,
)


@dataclass
class Result:
    """What a migration changed, and what it left for a person."""

    changed: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def split(text: str) -> tuple[str, str]:
    """A page's front matter block, with its fences, and the rest."""
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            close = text.find("\n", end + 4)
            close = len(text) if close == -1 else close + 1
            return text[:close], text[close:]
    return "", text


def drop_key(head: str, key: str) -> str:
    """The front matter with one top-level key and its value removed."""
    lines = head.splitlines(keepends=True)
    kept: list[str] = []
    skipping = False
    for line in lines:
        if skipping:
            if line.startswith((" ", "\t", "-")) and line.strip() != "---":
                continue
            skipping = False
        if line.startswith(f"{key}:"):
            skipping = True
            continue
        kept.append(line)
    return "".join(kept)


def page_labels(found: list[tuple[str, Path]], result: Result) -> dict[str, str]:
    """The label each page has, or will have once it is migrated."""
    labels: dict[str, str] = {}
    taken: dict[str, str] = {}
    for docname, path in found:
        _head, body = split(path.read_text(encoding="utf-8"))
        written = page_label(body)
        labels[docname] = written[1] if written else label_of(docname)
    for docname, label in labels.items():
        if label in taken:
            result.notes.append(
                f"{docname}: label '{label}' is also {taken[label]}'s: give one "
                "page another"
            )
        taken.setdefault(label, docname)
    return labels


def add_label(body: str, label: str, docname: str, result: Result) -> str:
    """The body with its label above the title."""
    if page_label(body):
        return body
    lines = body.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("# "):
            lines.insert(i, f"({label})=")
            return "\n".join(lines)
    result.notes.append(f"{docname}: no '# ' title, so no label was added")
    return body


def convert_links(
    body: str, docname: str, labels: dict[str, str], result: Result
) -> str:
    """The body with every path link to a page made a link by label."""
    lines = body.split("\n")
    for number, _blanked in unfenced_lines(body):
        line = lines[number - 1]
        code = [m.span() for m in INLINE_CODE.finditer(line)]

        def swap(m: re.Match, number=number, code=code) -> str:
            if any(start <= m.start() < end for start, end in code):
                return m[0]
            target = m[2]
            page = page_link(docname, target)
            if page is None:
                return m[0]
            if "#" in target:
                result.notes.append(
                    f"{docname}:{number}: '{target}' links a section of another "
                    "page, left as written"
                )
                return m[0]
            label = labels.get(page) or label_of(page)
            if page not in labels and not PAGE_LABEL.fullmatch(label):
                result.notes.append(
                    f"{docname}:{number}: '{target}' names no page and no page's "
                    "path, left as written"
                )
                return m[0]
            return f"[{m[1]}](#{label})"

        lines[number - 1] = LINK.sub(swap, line)
    return "\n".join(lines)


def convert_subtitles(body: str, docname: str, result: Result) -> str:
    """The body with each raw HTML subtitle under an H2 or H3 made a directive."""
    lines = body.split("\n")
    out: list[str] = []
    for line in lines:
        m = RAW_SUBTITLE.match(line)
        if m:
            above = next((prev for prev in reversed(out) if prev.strip()), "")
            heading = HEADING.match(above)
            if heading and len(heading[1]) in (2, 3):
                text = m["text"].strip()
                if "<" in text:
                    result.notes.append(
                        f"{docname}: the subtitle '{text}' holds HTML: check it"
                    )
                out += [f":::{{subtitle}} {text}", ":::"]
                continue
            result.notes.append(
                f"{docname}: a raw subtitle not straight under an H2 or H3, left "
                "as written"
            )
        out.append(line)
    return "\n".join(out)


def related_section(body: str) -> tuple[int, int] | None:
    """Where the ``## Related articles`` section runs, as line indexes."""
    lines = body.split("\n")
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == RELATED_HEADING), None
    )
    if start is None:
        return None
    end = next(
        (i for i in range(start + 1, len(lines)) if re.match(r"^#{1,2}\s", lines[i])),
        len(lines),
    )
    return start, end


def directive(labels: list[str]) -> list[str]:
    """The Related articles section's lines."""
    return [RELATED_HEADING, "", f":::{{{DIRECTIVE}}}", *labels, ":::"]


def convert_related(
    head: str,
    body: str,
    docname: str,
    labels: dict[str, str],
    folded: bool,
    result: Result,
) -> tuple[str, str]:
    """The front matter and body with Related articles drawn by the directive."""
    fm = front_matter(head) if head else {}
    listed: list[str] = []
    if KEY in fm:
        value = fm[KEY]
        for entry in value if isinstance(value, list) else []:
            if not isinstance(entry, str):
                continue
            page = resolve(docname, entry.strip().removesuffix(".md"))
            if page in labels:
                listed.append(labels[page])
            else:
                result.notes.append(
                    f"{docname}: 'related:' entry '{entry}' names no page, dropped"
                )
        head = drop_key(head, KEY)
    lines = body.split("\n")
    where = related_section(body)
    if where:
        start, end = where
        section = lines[start + 1 : end]
        if any(line.strip() == f":::{{{DIRECTIVE}}}" for line in section):
            if not listed:
                return head, body
            close = next(
                i
                for i in range(start + 1, end)
                if lines[i].strip() == ":::" and i > start + 1
            )
            known = {line.strip() for line in lines[start + 1 : close]}
            lines[close:close] = [label for label in listed if label not in known]
            return head, "\n".join(lines)
        for line in section:
            if not line.strip():
                continue
            m = LIST_LINK.match(line)
            label = None
            if m:
                target = m[1]
                if target.startswith("#"):
                    label = target[1:]
                else:
                    page = page_link(docname, target)
                    label = labels.get(page) if page else None
            if label is None:
                result.notes.append(
                    f"{docname}: Related articles line '{line.strip()}' is not a "
                    "link to a page, dropped"
                )
            else:
                listed.append(label)
        listed = list(dict.fromkeys(listed))
        tail = lines[end:]
        lines = lines[:start] + directive(listed) + ([""] if tail else []) + tail
        return head, "\n".join(lines)
    if listed or folded:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", *directive(list(dict.fromkeys(listed))), ""]
        return head, "\n".join(lines)
    return head, body


def drop_retired_boxes(body: str) -> str:
    """The body without the two retired boxes, once Related articles draws their links."""
    if f":::{{{DIRECTIVE}}}" not in body:
        return body
    return RETIRED_BOX.sub("", body)


def folded_pages(found: list[tuple[str, Path]]) -> set[str]:
    """The how-to and situation articles whose retired box links Related articles draws."""
    named: set[str] = set()
    folding: set[str] = set()
    for docname, path in found:
        if SITUATION.fullmatch(docname):
            names = how_to_names(front_matter(path.read_text(encoding="utf-8")))
            if names:
                folding.add(docname)
                named.update(names)
    return folding | {name for name in named if HOW_TO.fullmatch(name)}


def migrate(workspace: Path, write: bool = True) -> Result:
    """Migrate every page of a language repository.

    Args:
        workspace: The language repository's root.
        write: Write the pages back. False reports what would change.

    Returns:
        The pages changed, and what was left for a person.
    """
    result = Result()
    found = pages(workspace)
    labels = page_labels(found, result)
    folded = folded_pages(found)
    for docname, path in found:
        text = path.read_text(encoding="utf-8")
        head, body = split(text)
        body = convert_subtitles(body, docname, result)
        body = convert_links(body, docname, labels, result)
        head, body = convert_related(
            head, body, docname, labels, docname in folded, result
        )
        body = drop_retired_boxes(body)
        if LABEL.fullmatch(labels[docname]):
            body = add_label(body, labels[docname], docname, result)
        else:
            result.notes.append(
                f"{docname}: '{labels[docname]}' is not a label: lower-case "
                "letters and digits joined by hyphens"
            )
        if text.endswith("\n") and not body.endswith("\n"):
            body += "\n"
        new = head + body
        if new != text:
            result.changed.append(docname)
            if write:
                path.write_text(new, encoding="utf-8")
    return result
