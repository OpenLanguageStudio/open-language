"""The components a page is built from, as ``docs/reference/components.md`` lists them.

A page uses only the directives and roles listed here, each on the pages it is
limited to. The rules for notices, badges, tabs and card grids are
in the page standard's Components section. The limits are in ``specs.yml``.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from ol.authoring import rules
from ol.authoring.page import (
    Block,
    cell_mark,
    note_mark,
    parse,
    plain,
    sections,
    sentences,
    table_notes,
    walk,
    without_table_notes,
    word_count,
)
from ol.authoring.specs_data import SPECS
from ol.levels import LEVELS
from ol.workspace import page_path

LIMITS = SPECS["components"]

FREE_NOTICES = ("note", "tip", "important", "warning")
"""The notices a page may hold anywhere, each with its one meaning."""
TITLED_NOTICES = {
    "Prerequisites": "note",
    "Common mistakes": "caution",
    "Key points": "note",
}
"""The titles an ``admonition`` takes on every page, each with its class."""
WHEN_TO_USE = "When to use it"
"""The how-to notice that links the scenes the goal arises in."""
HOW_TO_NOTICES = {WHEN_TO_USE: "note"}
"""The titles an ``admonition`` takes on a how-to article only, each with its class."""
CULTURE_NOTE = "culture-note"
"""A short note on how people live with the language, titled by the build."""
CULTURE_NOTE_PAGES = ("how-to", "grammar", "writing")
SCENE = "scene"
"""One or two sentences that set a scene: who writes to whom and why, or who is where."""
SCENE_PAGES = ("writing", "situations")
DIRECTIVES = {
    "ol-examples",
    CULTURE_NOTE,
    SCENE,
    "audio-examples",
    "situations",
    "how-to-links",
    "skills",
    *FREE_NOTICES,
    "admonition",
    "tab-set",
    "tab-item",
    "grid",
    "grid-item-card",
    "toctree",
    "glossary",
    "subtitle",
    "related-articles",
    "for-readers",
}
"""Every directive a page may use. Some are limited to some pages."""
ROLES = {"stack", "term", "level", "bdg-light"}
"""The roles every page may use, besides the language's marking roles."""
INTERFACE_ROLES = {"kbd", "guilabel", "menuselection", "file", "command", "samp"}
"""Roles that describe software, for the How to use and Contributing pages."""
INTERFACE_PAGES = {"how_to_use", "contributing"}

_NOT_A_NOTICE = {
    "hint": "write it as a tip",
    "caution": "write it as a warning",
    "attention": "write it as a warning or an important",
    "danger": "nothing in a language course cannot be undone: write a warning",
    "error": "nothing in a language course cannot be undone: write a warning",
    "seealso": "links go under Prerequisites or Related articles",
    "div": "an examples box is written ':::{ol-examples}' with ':presenters: <slug>'",
}
_ROLE = re.compile(r"\{([a-z][a-z0-9-]*)\}`([^`]*)`")
_FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
# A role, kept, or a span of inline code, which is blanked out. Read left to
# right, so the backticks of a role never open a code span.
_ROLE_OR_CODE = re.compile(r"(\{[a-z][a-z0-9-]*\}`[^`]*`)|(`+)(?!`).+?(?<!`)\2(?!`)")
_OPTION = re.compile(r"^:([a-z-]+):\s*(.*?)\s*$")
_LINK_BEFORE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)\s*$")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
_SEPARATOR = re.compile(r"\^{3,}|\+{3,}")
_BOLD_ONLY = re.compile(r"^(\*\*|__)[^*_]+\1:?$")
_EXTERNAL = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)
_INLINE_BANS = (
    (re.compile(r"\[\^[^\]\s]+\]"), "a footnote: an aside goes in brackets or a note"),
    (
        re.compile(r"(?<!~)~~[^~\n]+~~(?!~)"),
        "struck-through text: a screen reader reads it aloud as if it were right",
    ),
    (
        re.compile(r"\]\{[^}]*\.mark\b[^}]*\}"),
        "a highlighted span: highlight is what a marked phrase looks like",
    ),
    (
        re.compile(r"<details\b", re.I),
        "a <details> block is a collapsible: nothing on a page is hidden behind a click",
    ),
)


@dataclass
class Page:
    """Where a page sits, which decides the components it may use.

    Attributes:
        kind: ``article``, ``index``, ``introduction``, ``glossary``,
            ``how_to_use`` or ``contributing``.
        path: The page's file.
        workspace: The language repository's root, or None outside one.
        category: An article's category.
    """

    kind: str
    path: Path
    workspace: Path | None = None
    category: str | None = None

    @property
    def level(self) -> str | None:
        """The level the page belongs to, or None above the levels.

        A page of a section counts as a page of ``ol.sections.SECTION_LEVEL``.
        """
        from ol.sections import level_of

        parts = page_path(self.path, self.workspace) if self.workspace else None
        return level_of(parts, self.workspace)

    def target(self, link: str) -> Path | None:
        """The file a page link goes to, or None for a link off the site.

        Args:
            link: The link as written, with or without ``.md``.

        Returns:
            The file, which may not exist.
        """
        if _EXTERNAL.match(link) or link.startswith("#"):
            return None
        link = link.partition("#")[0]
        if link.startswith("/"):
            if not self.workspace:
                return None
            target = self.workspace / link.lstrip("/")
        else:
            target = self.path.parent / link
        return (
            target if target.suffix == ".md" else target.with_name(f"{target.name}.md")
        )

    def name(self, link: str) -> str | None:
        """A page link as a page name below the workspace, such as ``a1/index``."""
        target = self.target(link)
        if target is None or not self.workspace:
            return None
        parts = page_path(target.resolve(), self.workspace.resolve())
        return "/".join(parts) if parts else None

    def level_of(self, link: str) -> str | None:
        """The level of the page a link goes to, by its path or its label."""
        from ol.sections import level_of

        if link.startswith("#"):
            from ol.authoring.labels import PAGE_LABEL, label_index
            from ol.sections import SECTION_LEVEL, is_section_label

            label = link[1:]
            names = label_index(self.workspace).get(label) if self.workspace else None
            if names:
                name = names[0]
            elif PAGE_LABEL.fullmatch(label):
                name = label.split("-", 1)[0]
            elif is_section_label(label, self.workspace):
                return SECTION_LEVEL
            else:
                return None
        else:
            name = self.name(link)
        return level_of(name.split("/"), self.workspace) if name else None


@dataclass
class Card:
    """One card of a card grid."""

    line: int
    title: str
    options: dict[str, str]
    body: list[Block]
    separated: bool
    """Whether a ``^^^`` or ``+++`` line gives the card a header or a footer."""

    @property
    def link(self) -> str:
        """Where the card goes, as written."""
        return self.options.get("link", "")


def options(block: Block) -> dict[str, str]:
    """A directive's options, the ``:name: value`` lines that open its content."""
    found = {}
    for line in block.text.splitlines():
        m = _OPTION.match(line.strip())
        if not m:
            break
        found[m[1]] = m[2]
    return found


def marking_roles(workspace: Path | None) -> set[str]:
    """The marking roles a language repository registers in its ``conf.py``.

    They are the ``custom_roles`` list, read without running the file.

    Args:
        workspace: The language repository's root.

    Returns:
        The role names, or none when the file sets no list.
    """
    conf = workspace / "conf.py" if workspace else None
    if conf is None or not conf.is_file():
        return set()
    try:
        tree = ast.parse(conf.read_text(encoding="utf-8"))
    except SyntaxError:
        return set()
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "custom_roles" for t in node.targets
            )
            and isinstance(node.value, ast.List | ast.Tuple)
        ):
            return {
                item.value
                for item in node.value.elts
                if isinstance(item, ast.Constant) and isinstance(item.value, str)
            }
    return set()


def taught_role(workspace: Path | None) -> str | None:
    """The role for words in the language taught: the language's code, ``de``.

    Args:
        workspace: The language repository's root.

    Returns:
        The role's name, or None when the repository sets no ``language_code``.
    """
    config = workspace / "open-language.yml" if workspace else None
    if config is None or not config.is_file():
        return None
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return None
    code = data.get("language_code") if isinstance(data, dict) else None
    return code if isinstance(code, str) and code else None


def unfenced_lines(body: str, offset: int = 0):
    """Yield (line number, text) for every line outside a plain code block.

    A backtick fence that opens a directive, such as the toctree, is kept, and
    inline code is blanked out, so markup quoted as code is not read as used.

    Args:
        body: The page's Markdown.
        offset: Lines above ``body`` in the file.
    """
    fence: str | None = None
    for i, line in enumerate(body.splitlines(), offset + 1):
        m = _FENCE.match(line)
        if fence:
            if m and m[2].startswith(fence) and not m[3].strip():
                fence = None
            continue
        if m and not m[3].strip().startswith("{"):
            fence = m[2]
            continue
        yield i, _ROLE_OR_CODE.sub(lambda c: c[1] or " " * len(c[0]), line)


def check_markup(rep, body: str, page: Page, offset: int = 0):
    """Only the listed roles, and none of the inline elements a page never uses.

    Args:
        rep: The page's report.
        body: The page's Markdown.
        page: Where the page sits.
        offset: Lines above ``body`` in the file.
    """
    allowed = ROLES | marking_roles(page.workspace)
    if code := taught_role(page.workspace):
        allowed.add(code)
    if page.kind in INTERFACE_PAGES:
        allowed |= INTERFACE_ROLES
    registers = set(LIMITS["registers"])
    reported: set[str] = set()
    for line_no, line in unfenced_lines(body, offset):
        for m in _ROLE.finditer(line):
            name, text = m[1], m[2]
            if name == "bdg-light" and text.strip() not in registers:
                rep.error(
                    f"line {line_no}: the register badge holds "
                    f"{', '.join(sorted(registers))}, found {text!r}",
                    code="OL-C1",
                )
            if name in allowed or name in reported:
                continue
            reported.add(name)
            if name.startswith("bdg"):
                why = "the only badges are {level} and {bdg-light}"
            elif name == "abbr":
                why = "the explanation shows on hover and a phone has no hover"
            elif name in INTERFACE_ROLES:
                why = "it describes software: only How to use and Contributing use it"
            else:
                why = "see docs/reference/components.md for the roles a page uses"
            rep.error(
                f"line {line_no}: the {{{name}}} role is not a component: {why}",
                code="OL-C2",
            )
        for pattern, what in _INLINE_BANS:
            if pattern.search(line):
                rep.error(f"line {line_no}: {what}", code="OL-C3")


def check_hidden(rep, blocks: list[Block]):
    """No collapsible: nothing on a page is hidden behind a click, except in tabs."""
    for block in walk(blocks):
        if block.kind != "directive":
            continue
        if block.name == "dropdown":
            rep.error(
                f"line {block.line}: the dropdown directive is a collapsible, which "
                "hides its content: anything worth writing is shown, as a notice, a "
                "sentence or a page of its own",
                code="OL-C4",
            )
        elif "dropdown" in options(block).get("class", "").split():
            rep.error(
                f"line {block.line}: :class: dropdown makes the {block.name} a "
                "collapsible: a notice is always open",
                code="OL-C5",
            )


def _is_level_page(page: Page) -> bool:
    """Whether an index page is a level's own overview page."""
    parts = page_path(page.path, page.workspace) if page.workspace else None
    return parts is not None and len(parts) == 2 and parts[0] in LEVELS


def _place(block: Block, page: Page) -> str | None:
    """Why a directive may not stand on this page, or None when it may."""
    article = page.kind == "article"
    if block.name in ("grid", "grid-item-card") and page.kind not in (
        "index",
        "introduction",
    ):
        return "card grids are for index pages and the Introduction"
    if block.name == "glossary" and page.kind != "glossary":
        return "the glossary is on the Glossary page"
    if block.name == "tab-set" and not (
        article and page.category in ("grammar", "how-to")
    ):
        return "tabs are for grammar and how-to articles"
    if block.name == "situations" and not (article and page.category == "how-to"):
        return "the situations box is for how-to articles"
    if block.name == "how-to-links" and not (article and page.category == "situations"):
        return "the how-to-links box is for situation articles"
    if block.name == "skills" and not (
        page.kind == "index" and page.path.name == "index.md" and _is_level_page(page)
    ):
        return "the skills directive is for level pages"
    if block.name == "toctree" and article:
        return "the menu is on index pages"
    if block.name == CULTURE_NOTE and not (
        article and page.category in CULTURE_NOTE_PAGES
    ):
        return "a culture note is for how-to, grammar and writing articles"
    if block.name == SCENE and not (article and page.category in SCENE_PAGES):
        return "a scene is for writing and situation articles"
    return None


def check_directives(rep, blocks: list[Block], page: Page):
    """Only the listed directives, each where it belongs."""
    for block in walk(blocks):
        if block.kind == "quote":
            why = (
                "the app draws the model text from the track, so the example "
                "opens on ':::{scene}', one or two sentences on who writes to "
                "whom and why"
                if page.kind == "article" and page.category == "writing"
                else "a page holds no block quote"
            )
            rep.error(f"line {block.line}: a block quote: {why}", code="OL-C6")
        if block.kind != "directive" or block.name == "dropdown":
            continue
        where = f"line {block.line}"
        if block.name not in DIRECTIVES:
            why = _NOT_A_NOTICE.get(
                block.name, "see docs/reference/components.md for the directives"
            )
            rep.error(
                f"{where}: the {block.name} directive is not a component: {why}",
                code="OL-C7",
            )
        elif block.name == "admonition":
            titles = dict(TITLED_NOTICES)
            if page.kind == "article" and page.category == "how-to":
                titles |= HOW_TO_NOTICES
            wanted = titles.get(block.arg)
            if wanted is None:
                rep.error(
                    f"{where}: the notice titled '{block.arg}': a titled notice is "
                    f"{', '.join(titles)}, and nothing else is titled",
                    code="OL-C8",
                )
            elif options(block).get("class", "").split() != [wanted]:
                rep.error(
                    f"{where}: the {block.arg} notice takes ':class: {wanted}'",
                    code="OL-C9",
                )
        elif why := _place(block, page):
            rep.error(f"{where}: {block.name} on this page: {why}", code="OL-C10")


def nested_directives(blocks: list[Block]):
    """Yield each directive inside another, with the directive straight around it."""
    for outer in walk(blocks):
        if outer.kind != "directive":
            continue
        for inner in outer.children:
            if inner.kind == "directive":
                yield outer, inner


def check_nesting(rep, blocks: list[Block]):
    """A directive inside another opens with a shorter fence, and holds no track."""
    for outer, inner in nested_directives(blocks):
        if inner.fence[:1] == outer.fence[:1] and len(inner.fence) >= len(outer.fence):
            wider = outer.fence[0] * (len(inner.fence) + 1)
            rep.error(
                f"line {inner.line}: the {inner.name} directive opens with "
                f"'{inner.fence}' inside the {outer.name} on line {outer.line}, "
                f"which opens with '{outer.fence}': the {outer.name} ends at the "
                f"closing fence of the {inner.name} and the page below is misread, "
                f"so open and close the {outer.name} with '{wider}'",
                code="OL-C48",
            )
        if inner.name == "audio-examples":
            rep.error(
                f"line {inner.line}: the audio-examples block sits inside the "
                f"{outer.name} on line {outer.line}: a track is read only from "
                f"the top level of the page, so this one is never extracted; "
                f"move the block out of the {outer.name}",
                code="OL-A23",
            )


def check_track_fences(rep, blocks: list[Block]):
    """An audio-examples block opens with colons, never with backticks or tildes."""
    for block in walk(blocks):
        if block.is_directive("audio-examples") and not block.fence.startswith(":"):
            rep.error(
                f"line {block.line}: the audio-examples block opens with "
                f"'{block.fence}': a track is read only from a block fenced with "
                f"colons, so this one is never extracted; write it as "
                f"':::{{audio-examples}}' and close it with ':::'",
                code="OL-A24",
            )


def _is_notice(block: Block) -> bool:
    return block.kind == "directive" and (
        block.name in FREE_NOTICES or block.name in ("admonition", CULTURE_NOTE)
    )


def _words(blocks: list[Block]) -> int:
    total = 0
    for block in walk(blocks):
        if block.kind == "paragraph":
            total += word_count(plain(block.text))
        elif block.kind == "list":
            total += sum(word_count(plain(item)) for item in block.items)
    return total


def check_notices(rep, blocks: list[Block], page: Page):
    """Few free notices, each short, and no notice inside another."""
    for block in walk(blocks):
        if not _is_notice(block):
            continue
        if any(_is_notice(inner) for inner in walk(block.children)):
            rep.error(
                f"line {block.line}: a notice holds another notice", code="OL-C11"
            )
        if block.name in FREE_NOTICES:
            words = _words(block.children)
            if words > LIMITS["notice_max_words"]:
                rep.error(
                    f"line {block.line}: the {block.name} is {words} words (maximum "
                    f"{LIMITS['notice_max_words']})",
                    code="OL-C12",
                )
        elif block.name == CULTURE_NOTE:
            check_culture_note(rep, block)
    for block in walk(blocks):
        if block.is_directive(SCENE):
            check_scene(rep, block)
    if page.kind != "article":
        return
    notes = [b for b in walk(blocks) if b.is_directive(CULTURE_NOTE)]
    if len(notes) > LIMITS["max_culture_notes"]:
        rep.error(
            f"line {notes[LIMITS['max_culture_notes']].line}: {len(notes)} culture "
            f"notes (maximum {LIMITS['max_culture_notes']})",
            code="OL-C13",
        )
    free = [b for b in walk(blocks) if b.kind == "directive" and b.name in FREE_NOTICES]
    if len(free) > LIMITS["max_notices"]:
        rep.warn(
            f"{len(free)} notices (aim for {LIMITS['max_notices']} or fewer): a notice is "
            "read as a break from the text, and the fewer there are the more each "
            "is read",
            code="OL-C14",
        )
    important = [b for b in free if b.name == "important"]
    if len(important) > LIMITS["max_important"]:
        rep.warn(
            f"line {important[1].line}: {len(important)} important notices (aim "
            f"for {LIMITS['max_important']}): one rule of the page is the one not "
            "to miss",
            code="OL-C15",
        )


def check_culture_note(rep, block: Block):
    """A culture note is short, and the build gives it its title.

    Args:
        rep: The page's report.
        block: The ``culture-note`` directive.
    """
    words = _words(block.children)
    if words > LIMITS["culture_note_max_words"]:
        rep.error(
            f"line {block.line}: the culture note is {words} words (maximum "
            f"{LIMITS['culture_note_max_words']})",
            code="OL-C16",
        )
    if block.arg or options(block):
        rep.error(
            f"line {block.line}: a culture note takes no title and no options: "
            "write ':::{culture-note}' on its own line, and the build titles it",
            code="OL-C17",
        )


def check_scene(rep, block: Block):
    """A scene is one or two sentences of text, with no title and no options.

    Args:
        rep: The page's report.
        block: The ``scene`` directive.
    """
    if block.arg or options(block):
        rep.error(
            f"line {block.line}: a scene takes no title and no options: write "
            "':::{scene}' on its own line, then its sentences",
            code="OL-C43",
        )
    if any(child.kind != "paragraph" for child in block.children):
        rep.error(
            f"line {block.line}: a scene holds its sentences and nothing else: no "
            "list, table, quote or directive",
            code="OL-C44",
        )
    text = " ".join(
        plain(child.text) for child in block.children if child.kind == "paragraph"
    )
    count, words = len(sentences(text)), word_count(text)
    most, limit = LIMITS["scene_max_sentences"], LIMITS["scene_max_words"]
    if not text.strip():
        rep.error(
            f"line {block.line}: the scene is empty: one or two sentences on who "
            "writes to whom and why, or who is where",
            code="OL-C45",
        )
    elif count > most or words > limit:
        rep.error(
            f"line {block.line}: the scene is {count} sentences and {words} words "
            f"(maximum {most} sentences and {limit} words)",
            code="OL-C45",
        )


def check_bold_labels(rep, blocks: list[Block]):
    """No paragraph is bold text alone, standing in for a heading."""
    for block in walk(blocks):
        if block.kind == "paragraph" and _BOLD_ONLY.match(block.text.strip()):
            rep.error(
                f"line {block.line}: '{plain(block.text)}' is a paragraph of bold "
                "text: a label that is needed is an H3 the template names, otherwise "
                "leave it out",
                code="OL-C18",
            )


def _level_problem(page: Page, link: str, badge: str) -> str | None:
    linked = page.level_of(link)
    if badge.strip().lower() not in LEVELS:
        return f"'{badge}' is not a level"
    if linked is None:
        return "a level badge follows a link to a page of another level"
    if linked == page.level:
        return f"{link} is a page of this level, which takes no level badge"
    if linked != badge.strip().lower():
        return f"the badge says {badge}, and {link} is a page of {linked.upper()}"
    return None


def check_level_badges(rep, body: str, page: Page, offset: int = 0):
    """A level badge follows a link to another level's page, and names its level."""
    for line_no, line in unfenced_lines(body, offset):
        for m in _ROLE.finditer(line):
            if m[1] != "level":
                continue
            before = _LINK_BEFORE.search(line[: m.start()])
            problem = (
                _level_problem(page, before[2], m[2])
                if before
                else "a level badge follows a link to a page of another level, "
                "and appears nowhere else"
            )
            if problem:
                rep.error(f"line {line_no}: {problem}", code="OL-C19")


def _check_links(rep, page: Page, line: int, where: str, items: list[str]):
    for item in items:
        for m in _LINK.finditer(item):
            link = m[2]
            linked = page.level_of(link)
            badge = re.match(r"\s*\{level\}`", item[m.end() :])
            if linked and page.level and linked != page.level and not badge:
                rep.error(
                    f"line {line}: the {where} link to {link} is followed by its "
                    f"level, {{level}}`{linked.upper()}`",
                    code="OL-C20",
                )


def check_article_links(rep, blocks: list[Block], page: Page):
    """Related articles and Prerequisites: another level's page carries its badge."""
    opening, found = sections(blocks)
    for block in opening:
        if block.is_directive("admonition", "Prerequisites"):
            for inner in walk(block.children):
                if inner.kind == "list":
                    _check_links(rep, page, inner.line, "Prerequisites", inner.items)
    for section in found:
        if section.title == "Related articles":
            for block in section.blocks:
                if block.kind == "list":
                    _check_links(rep, page, block.line, "Related articles", block.items)


def check_register_badges(rep, body: str, blocks: list[Block], offset: int = 0):
    """A register badge stands in a Notes cell and nowhere else."""
    used = sum(line.count("{bdg-light}`") for _, line in unfenced_lines(body, offset))
    in_notes = 0
    for block in walk(blocks):
        if block.kind != "table":
            continue
        columns = [i for i, cell in enumerate(block.header) if plain(cell) == "Notes"]
        for row in block.rows:
            in_notes += sum(
                row[i].count("{bdg-light}`") for i in columns if i < len(row)
            )
    if used > in_notes:
        rep.error(
            f"{used - in_notes} register badge(s) outside a Notes cell: a register "
            "badge holds the register of a phrase, in its Notes cell",
            code="OL-C21",
        )


def check_tabs(rep, blocks: list[Block], page: Page):
    """One tab set at most, of 2 or 3 tabs that each hold the same kind of thing."""
    tab_sets = [b for b in walk(blocks) if b.is_directive("tab-set")]
    if page.kind == "article" and len(tab_sets) > LIMITS["max_tab_sets"]:
        rep.error(
            f"{len(tab_sets)} tab sets (maximum {LIMITS['max_tab_sets']}): show the "
            "rest side by side in one table",
            code="OL-C22",
        )
    low, high = LIMITS["tabs"]
    for tab_set in tab_sets:
        tabs = [b for b in tab_set.children if b.is_directive("tab-item")]
        if len(tabs) != len(tab_set.children):
            rep.error(
                f"line {tab_set.line}: a tab set holds only tab-item blocks",
                code="OL-C23",
            )
        if not low <= len(tabs) <= high:
            rep.error(
                f"line {tab_set.line}: {len(tabs)} tabs (a tab set has {low} to {high})",
                code="OL-C24",
            )
        kinds = set()
        for tab in tabs:
            if word_count(plain(tab.arg)) > LIMITS["tab_label_max_words"]:
                rep.error(
                    f"line {tab.line}: the tab label '{tab.arg}' is "
                    f"{word_count(plain(tab.arg))} words (maximum "
                    f"{LIMITS['tab_label_max_words']})",
                    code="OL-C25",
                )
            for inner in without_table_notes(tab.children):
                if inner.kind == "table":
                    kinds.add("table")
                elif inner.examples:
                    kinds.add("examples")
                else:
                    what = (
                        "a heading"
                        if inner.kind == "heading"
                        else "a notice"
                        if _is_notice(inner)
                        else "an audio block"
                        if inner.is_directive("audio-examples")
                        else f"a {inner.kind}"
                    )
                    rep.error(
                        f"line {inner.line}: the tab '{tab.arg}' holds {what}: a tab "
                        "holds a phrase table or an example block",
                        code="OL-C26",
                    )
        if len(kinds) > 1:
            rep.error(
                f"line {tab_set.line}: the tabs hold different kinds of thing: every "
                "tab holds a phrase table, or every tab an example block",
                code="OL-C27",
            )


def block_lists(blocks: list[Block]):
    """``blocks``, then the blocks inside each directive, at every depth."""
    yield blocks
    for block in walk(blocks):
        if block.children:
            yield block.children


def check_table_notes(rep, blocks: list[Block]):
    """A table cell that ends in a superscript digit has its note under the table.

    The notes stand straight under the table, one paragraph each, and each
    opens with the digit of the cell it explains. Every note's digit ends a
    cell of the table above it.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
    """
    for container in block_lists(blocks):
        for table, notes in table_notes(container):
            marks: list[str] = []
            if table is not None:
                for row in [table.header, *table.rows]:
                    for cell in row:
                        mark = cell_mark(cell)
                        if mark and mark not in marks:
                            marks.append(mark)
            noted: list[str] = []
            for note in notes:
                mark = note_mark(note)
                if table is None:
                    rep.error(
                        f"line {note.line}: the note {mark} stands under no table: "
                        "a note stands straight under the table whose cell ends "
                        "with its digit",
                        code="OL-C47",
                    )
                elif mark not in marks:
                    rep.error(
                        f"line {note.line}: the note {mark} has no cell ending with "
                        f"{mark} in the table above it",
                        code="OL-C47",
                    )
                elif mark in noted:
                    rep.error(
                        f"line {note.line}: a second note {mark}: each digit has "
                        "one note",
                        code="OL-C47",
                    )
                noted.append(mark)
            for mark in marks:
                if mark not in noted:
                    rep.error(
                        f"table (line {table.line}): a cell ends with {mark} and no "
                        f"note explains it: write one paragraph straight under the "
                        f"table that starts with {mark}",
                        code="OL-C46",
                    )


REGISTER_TABS = "register_tabs"
_LABEL_WORD = re.compile(r"\w+")


def register_tab_labels(workspace: Path | None) -> list[str]:
    """The tab labels a language gives its registers, formal first.

    They are ``register_tabs:`` in the workspace's ``open-language.yml``, as in
    ``register_tabs: [Formal (Sie), Informal (du)]``.
    """
    config = workspace / "open-language.yml" if workspace else None
    if config is None or not config.is_file():
        return []
    labels = (yaml.safe_load(config.read_text(encoding="utf-8")) or {}).get(
        REGISTER_TABS
    )
    return [str(label) for label in labels] if isinstance(labels, list) else []


def check_register_tabs(rep, blocks: list[Block], page: Page):
    """A tab set of registers uses the language's labels, in its order (OL-W8).

    A tab set is one of registers when a label shares a word with the labels
    the language gives its registers, such as *formal* or *Sie*. The finding
    cites the language rule that narrows OL-W8, when the language has one.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        page: Where the page sits.
    """
    labels = register_tab_labels(page.workspace)
    if not labels:
        return
    words = {word.casefold() for label in labels for word in _LABEL_WORD.findall(label)}
    rule = rules.narrowing("OL-W8", page.workspace) or "OL-W8"
    for tab_set in (b for b in walk(blocks) if b.is_directive("tab-set")):
        found = [
            plain(tab.arg).strip()
            for tab in tab_set.children
            if tab.is_directive("tab-item")
        ]
        if not any(
            word.casefold() in words
            for label in found
            for word in _LABEL_WORD.findall(label)
        ):
            continue
        if found != labels:
            rep.error(
                f"line {tab_set.line}: the register tabs are labelled "
                f"{', '.join(repr(label) for label in found)}: label them "
                f"{', '.join(repr(label) for label in labels)}, in that order",
                rule=rule,
            )


def cards(blocks: list[Block]) -> list[Card]:
    """Every card of the card grids among ``blocks``, in page order."""
    return [
        Card(
            block.line,
            plain(block.arg),
            options(block),
            block.children,
            any(_SEPARATOR.fullmatch(line.strip()) for line in block.text.splitlines()),
        )
        for grid in walk(blocks)
        if grid.is_directive("grid")
        for block in grid.children
        if block.is_directive("grid-item-card")
    ]


def _title(path: Path) -> str | None:
    if not path.is_file():
        return None
    m = re.search(r"^# (.+?)\s*$", path.read_text(encoding="utf-8"), re.M)
    return plain(m[1]) if m else None


def check_grids(rep, blocks: list[Block], page: Page, limits: dict[str, int]):
    """Every card grid is written one way, and each card names the page it opens.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        page: Where the page sits.
        limits: The words a card's sentence may hold under an H2 that sets its
            own limit, by the H2's title.
    """
    for grid in walk(blocks):
        if not grid.is_directive("grid"):
            continue
        if grid.arg != LIMITS["grid_columns"] or options(grid).get("gutter") != str(
            LIMITS["grid_gutter"]
        ):
            rep.error(
                f"line {grid.line}: a card grid is '::::{{grid}} "
                f"{LIMITS['grid_columns']}' with ':gutter: {LIMITS['grid_gutter']}'",
                code="OL-C28",
            )
        for block in grid.children:
            if not block.is_directive("grid-item-card"):
                rep.error(
                    f"line {block.line}: a card grid holds only cards", code="OL-C29"
                )
    opening, found = sections(blocks)
    groups = [("", opening), *((s.title, s.blocks) for s in found)]
    for title, held in groups:
        limit = limits.get(title, LIMITS["card_max_words"])
        for card in cards(held):
            _check_card(rep, card, page, limit)


def _check_card(rep, card: Card, page: Page, limit: int):
    where = f"line {card.line}"
    if not card.link or card.options.get("link-type") != "doc":
        rep.error(
            f"{where}: the card '{card.title}' takes ':link:' to a page and "
            "':link-type: doc'",
            code="OL-C30",
        )
    extras = {"img-top", "img-bottom", "img-background", "header", "footer"}
    if extras & set(card.options) or card.separated:
        rep.error(
            f"{where}: the card '{card.title}' has a header, a footer or a picture: "
            "a card is a title and one sentence",
            code="OL-C31",
        )
    if card.link:
        target = page.target(card.link)
        title = _title(target) if target else None
        if title is None:
            rep.error(
                f"{where}: the card '{card.title}' links {card.link}, no page",
                code="OL-C32",
            )
        elif title != card.title:
            rep.error(
                f"{where}: the card '{card.title}' is titled as the page it opens, "
                f"'{title}'",
                code="OL-C33",
            )
    text = " ".join(plain(b.text) for b in card.body if b.kind == "paragraph")
    others = [b for b in card.body if b.kind != "paragraph"]
    if others or len(sentences(text)) != 1:
        rep.error(f"{where}: the card '{card.title}' holds one sentence", code="OL-C34")
    if word_count(text) > limit:
        rep.error(
            f"{where}: the card '{card.title}' is {word_count(text)} words "
            f"(maximum {limit})",
            code="OL-C35",
        )


def check_components(rep, body: str, page: Page, offset: int = 0, card_limits=None):
    """Hold a page to the components it may use.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        page: Where the page sits.
        offset: Lines above ``body`` in the file.
        card_limits: The words a card's sentence may hold, by the title of the
            H2 that sets its own limit.

    Returns:
        The page's blocks.
    """
    blocks = parse(body, offset)
    check_markup(rep, body, page, offset)
    check_hidden(rep, blocks)
    check_directives(rep, blocks, page)
    check_nesting(rep, blocks)
    check_track_fences(rep, blocks)
    check_notices(rep, blocks, page)
    check_bold_labels(rep, blocks)
    check_level_badges(rep, body, page, offset)
    check_register_badges(rep, body, blocks, offset)
    check_tabs(rep, blocks, page)
    check_register_tabs(rep, blocks, page)
    check_table_notes(rep, blocks)
    check_grids(rep, blocks, page, card_limits or {})
    if page.kind == "article":
        check_article_links(rep, blocks, page)
    return blocks
