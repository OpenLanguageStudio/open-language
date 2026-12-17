"""The site menu every language repository builds the same way.

The menu is the toctree of the root ``index.md`` and of each level index. The
top level holds only the standard pages in ``TOP_LEVEL_PAGES``: the Introduction
and the Glossary always, How to use and Contributing when the Coursebook has them
(``OPTIONAL_PAGES``). The root page is the Introduction: its toctree lists How to
use, then the levels from A1 to B2, then the Glossary and Contributing
(``BACK_PAGES``), each optional page only when the Coursebook has it.
Each level lists its categories in the order how-to, grammar, writing,
vocabulary, topics. Nothing else goes in the menu. Situation pages have no
category of their own: they sit in the topics groups, next to the word packs of
their field.

A repository may declare sections beside the levels in ``open-language.yml``
(``ol.sections``). The root toctree lists each one's ``<section>/index`` after
the levels and before the Glossary and Contributing, in the order they are
declared. A section index has the section's
title as its H1, ``menu_style: group`` in its front matter so the sidebar draws
it as a top-level group like a level, and its hidden toctree lists the
section's group indexes.

The sidebar names the categories, and no toctree numbers its entries: the
course is not read in a line, so the menu never says first, second, third.

The menu belongs to the whole repository, not to one page, so its errors are
never covered by the baseline.
"""

from __future__ import annotations

import re
from pathlib import Path

from ol.authoring.situations import front_matter
from ol.levels import LEVELS
from ol.sections import config_problems, declared
from ol.workspace import CONFIG_FILE, ROOT_EXCLUDES

CATEGORY_NAMES = {
    "how-to": "How to",
    "grammar": "Grammar",
    "writing": "Writing",
    "vocabulary": "Vocabulary",
    "topics": "Topics",
}
"""Every category, by directory, with the name the sidebar shows, in menu order."""
MENU_CATEGORIES = tuple(CATEGORY_NAMES)
TOP_LEVEL_PAGES = {
    "index": "Introduction",
    "how_to_use": "How to use",
    "glossary": "Glossary",
    "contributing": "Contributing",
}
"""Every top-level page, by name, with its H1, in menu order."""
OPTIONAL_PAGES = frozenset({"how_to_use", "contributing"})
"""The top-level pages a Coursebook may leave out. Each one it has is checked."""
MENU_PAGES = tuple(name for name in TOP_LEVEL_PAGES if name != "index")
BACK_PAGES = frozenset({"glossary", "contributing"})
"""The top-level pages the menu lists below the levels. The others go above them."""

_LEVEL_DIR = re.compile(r"[abc]\d")
_TOCTREE = re.compile(r"^(`{3,}|:{3,})\{toctree\}[^\n]*\n(.*?)^\1", re.S | re.M)
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_EXPLICIT_TITLE = re.compile(r".*<([^<>]+)>$")
_EXTERNAL = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


def toctrees(body: str) -> list[list[str]]:
    """The entries of every toctree in ``body`` that the build reads.

    A toctree inside an HTML comment is not built, so it is not read. An entry
    with an explicit title (``Title <target>``) is read as its target.

    Args:
        body: The page's Markdown.

    Returns:
        One list of entries per toctree, in page order.
    """
    found = []
    for m in _TOCTREE.finditer(_COMMENT.sub("", body)):
        entries = []
        for line in m.group(2).splitlines():
            entry = line.strip()
            if not entry or entry.startswith(":"):
                continue
            if title := _EXPLICIT_TITLE.match(entry):
                entry = title.group(1).strip()
            entries.append(entry)
        found.append(entries)
    return found


def _options(body: str) -> list[list[str]]:
    """The option lines of every toctree in ``body``.

    Args:
        body: The page's Markdown.

    Returns:
        One list of option lines per toctree, in page order.
    """
    return [
        [line.strip() for line in m.group(2).splitlines() if line.startswith(":")]
        for m in _TOCTREE.finditer(_COMMENT.sub("", body))
    ]


def _titles(body: str) -> dict[str, str]:
    """The entries of a page's toctrees that give an explicit title.

    Args:
        body: The page's Markdown.

    Returns:
        Each title, by the page name it points at.
    """
    found = {}
    for m in _TOCTREE.finditer(_COMMENT.sub("", body)):
        for line in m.group(2).splitlines():
            if title := _EXPLICIT_TITLE.match(line.strip()):
                text = line.strip()[: line.strip().rindex("<")].strip()
                found[_target(title.group(1).strip())] = text
    return found


def _target(entry: str) -> str:
    """An entry as a page name: no leading slash, no ``.md``."""
    return entry.lstrip("/").removesuffix(".md")


def _orphan(text: str) -> bool:
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*\n", text, re.S)
    return bool(m and re.search(r"^orphan:\s*true\s*$", m.group(1), re.M | re.I))


_FENCE = re.compile(r"^(`{3,}|:{3,}).*?^\1\s*$", re.S | re.M)


def _has_prose(body: str) -> bool:
    """Whether a paragraph of prose follows the page's H1."""
    h1 = re.search(r"^# .*$", body, re.M)
    rest = _FENCE.sub("", _COMMENT.sub("", body[h1.end() if h1 else 0 :]))
    return any(
        line.strip() and not line.lstrip().startswith(("#", ":", "|", "<", "`"))
        for line in rest.splitlines()
    )


def _check_top_level_pages(problems: dict[str, list[str]], workspace: Path):
    """Each standard page exists, has its H1 and prose, and nothing else is there.

    A page in ``OPTIONAL_PAGES`` may be absent. When it is there, it is held to
    the same checks as the others.
    """
    for name, title in TOP_LEVEL_PAGES.items():
        rel = f"{name}.md"
        page = workspace / rel
        if not page.is_file() and name in OPTIONAL_PAGES:
            continue
        errors = problems.setdefault(rel, [])
        if not page.is_file():
            errors.append(
                f"menu: no {rel} at the top level: every Coursebook has the page "
                f"'{title}', start it from `ol templates "
                f"{'introduction' if name == 'index' else name.replace('_', '-')}.md`"
            )
            continue
        body = page.read_text(encoding="utf-8")
        h1 = re.search(r"^# (.+?)\s*$", body, re.M)
        if not h1 or h1.group(1) != title:
            found = f"'{h1.group(1)}'" if h1 else "no H1"
            errors.append(f"menu: the H1 of {rel} is '{title}' (found {found})")
        if not _has_prose(body):
            errors.append(
                f"menu: {rel} has no prose below its H1: write at least one paragraph"
            )
    for page in sorted(workspace.glob("*.md")):
        if page.name in ROOT_EXCLUDES or page.stem in TOP_LEVEL_PAGES:
            continue
        if page.name == "terminology.md":
            problems.setdefault(page.name, []).append(
                "menu: terminology.md is now glossary.md: rename the file, keep its "
                "label, and list glossary in the toctree of index.md"
            )
            continue
        problems.setdefault(page.name, []).append(
            f"menu: {page.name} is not a standard top-level page: the top level "
            f"holds only {', '.join(f'{n}.md' for n in TOP_LEVEL_PAGES)}, move "
            "its content into one of them and remove it"
        )


def _single_toctree(problems: dict[str, list[str]], rel: str, body: str):
    """The entries of a menu page's one toctree, or None without one."""
    trees = toctrees(body)
    if not trees:
        problems.setdefault(rel, []).append(
            "menu: no toctree: this page holds the menu, add one"
        )
        return None
    if len(trees) > 1:
        problems.setdefault(rel, []).append(
            f"menu: {len(trees)} toctrees: keep the menu in the first toctree and "
            "remove the others"
        )
    return trees[0]


def _check_root(problems: dict[str, list[str]], workspace: Path) -> set[str]:
    """Check the root toctree and return the levels and sections it lists."""
    rel = "index.md"
    index = workspace / rel
    errors = problems.setdefault(rel, [])
    if not index.is_file():
        errors.append(
            "menu: no index.md at the top level: the Introduction page holds the menu"
        )
        return set()
    body = index.read_text(encoding="utf-8")
    entries = _single_toctree(problems, rel, body)
    if entries is None:
        return set()
    sections = list(declared(workspace))
    listed_sections: list[str] = []
    if ":hidden:" not in _options(body)[0]:
        errors.append(
            "menu: the toctree of the Introduction page is hidden: add :hidden:"
        )

    listed: list[str] = []
    pages: list[str] = []
    seen: set[str] = set()
    first_level: str | None = None
    back_page: str | None = None
    for entry in entries:
        if _EXTERNAL.match(entry):
            errors.append(f"menu: external link '{entry}' in the menu: remove it")
            continue
        target = _target(entry)
        if target in seen:
            errors.append(f"menu: '{entry}' is listed twice: remove the second one")
            continue
        seen.add(target)
        parts = target.split("/")
        if len(parts) == 2 and parts[1] == "index" and _LEVEL_DIR.fullmatch(parts[0]):
            level = parts[0]
            if level not in LEVELS:
                errors.append(
                    f"menu: '{entry}' is not a level from A1 to B2: the Coursebook "
                    "has no levels above B2, remove it"
                )
                continue
            if not (workspace / level / "index.md").is_file():
                errors.append(f"menu: '{entry}' has no page {target}.md: remove it")
                continue
            if listed and LEVELS.index(level) < LEVELS.index(listed[-1]):
                errors.append(
                    f"menu: '{entry}' comes after '{listed[-1]}/index': list the "
                    "levels in order from A1 to B2"
                )
            if back_page:
                errors.append(
                    f"menu: top-level page '{back_page}' comes before '{entry}': "
                    "move it below the last level"
                )
                back_page = None
            if listed_sections:
                errors.append(
                    f"menu: '{entry}' comes after '{listed_sections[-1]}/index': "
                    "list the sections after the levels"
                )
            listed.append(level)
            first_level = first_level or entry
        elif len(parts) == 2 and parts[1] == "index" and parts[0] in sections:
            section = parts[0]
            if not (workspace / section / "index.md").is_file():
                errors.append(f"menu: '{entry}' has no page {target}.md: remove it")
                continue
            if listed_sections and sections.index(section) < sections.index(
                listed_sections[-1]
            ):
                errors.append(
                    f"menu: '{entry}' comes after '{listed_sections[-1]}/index': "
                    f"list the sections in the order {CONFIG_FILE} declares them, "
                    f"{', '.join(sections)}"
                )
            if back_page:
                errors.append(
                    f"menu: top-level page '{back_page}' comes before '{entry}': "
                    "move it below the last section"
                )
                back_page = None
            listed_sections.append(section)
            first_level = first_level or entry
        elif (
            len(parts) == 2
            and parts[1] == "index"
            and (workspace / parts[0] / "index.md").is_file()
        ):
            errors.append(
                f"menu: '{entry}' is not a level or a section: declare "
                f"{parts[0]}/ under 'sections:' in {CONFIG_FILE}, with its title, "
                "or remove it"
            )
        elif len(parts) == 1 and target in MENU_PAGES:
            if target in OPTIONAL_PAGES and not (workspace / f"{target}.md").is_file():
                errors.append(f"menu: '{entry}' has no page {target}.md: remove it")
                continue
            pages.append(target)
            if target in BACK_PAGES:
                back_page = back_page or entry
            elif first_level:
                errors.append(
                    f"menu: top-level page '{entry}' comes after '{first_level}': "
                    "move it above the first level"
                )
        elif len(parts) == 1:
            errors.append(
                f"menu: '{entry}' is not a standard top-level page: the menu "
                f"lists only {', '.join(MENU_PAGES)} and the levels, remove it"
            )
        else:
            errors.append(
                f"menu: '{entry}' is not a top-level page or a level index: the "
                "menu lists only those, remove it"
            )
    for name in MENU_PAGES:
        if name in OPTIONAL_PAGES and not (workspace / f"{name}.md").is_file():
            continue
        if name not in pages:
            where = "below" if name in BACK_PAGES else "above"
            errors.append(
                f"menu: '{name}' is missing from the toctree: "
                f"list it {where} the levels"
            )
    present = [name for name in MENU_PAGES if name in pages]
    if pages != present:
        errors.append(
            f"menu: list the top-level pages in the order {', '.join(MENU_PAGES)}"
        )
    return set(listed) | set(listed_sections)


def check_section_index(
    problems: dict[str, list[str]], workspace: Path, section: str, title: str
):
    """Check a section index: its H1, its menu style and a hidden toctree.

    Args:
        problems: The errors so far, by file.
        workspace: The language repository's root.
        section: The section's directory.
        title: The section's title in ``open-language.yml``.
    """
    rel = f"{section}/index.md"
    index = workspace / section / "index.md"
    errors = problems.setdefault(rel, [])
    body = index.read_text(encoding="utf-8")
    h1 = re.search(r"^# (.+?)\s*$", body, re.M)
    if not h1 or h1.group(1) != title:
        found = f"'{h1.group(1)}'" if h1 else "no H1"
        errors.append(
            f"menu: the H1 of a section index is the section's title in "
            f"{CONFIG_FILE}, '{title}' (found {found})"
        )
    if front_matter(body).get("menu_style") != "group":
        errors.append(
            "menu: a section index needs 'menu_style: group' in its front "
            "matter: without it the sidebar draws the section as a plain entry, "
            "not as a group like the levels"
        )
    entries = _single_toctree(problems, rel, body)
    if entries is None:
        return
    if ":hidden:" not in _options(body)[0]:
        errors.append(
            "menu: the toctree of a section page is hidden: add :hidden:, its "
            "cards show it"
        )
    seen: set[str] = set()
    for entry in entries:
        target = _target(entry)
        parts = target.split("/")
        if len(parts) != 2 or parts[1] != "index":
            errors.append(
                f"menu: '{entry}' is not a group index: a section lists only the "
                "index of each of its groups, <group>/index, remove it"
            )
            continue
        if not (workspace / section / f"{target}.md").is_file():
            errors.append(f"menu: '{entry}' has no page {section}/{target}.md")
            continue
        if target in seen:
            errors.append(f"menu: '{entry}' is listed twice: remove the second one")
        seen.add(target)


def _check_level(problems: dict[str, list[str]], workspace: Path, level: str):
    """Check one level index's toctree and its category directories."""
    directory = workspace / level
    rel = f"{level}/index.md"
    errors = problems.setdefault(rel, [])
    for d in sorted(p for p in directory.iterdir() if p.is_dir()):
        if d.name.startswith((".", "_")) or d.name in MENU_CATEGORIES:
            continue
        errors.append(
            f"menu: category directory {level}/{d.name}/ is not one of "
            f"{', '.join(MENU_CATEGORIES)}: move its articles into one of them "
            "and remove it"
        )
    index = directory / "index.md"
    if not index.is_file():
        return
    body = index.read_text(encoding="utf-8")
    entries = _single_toctree(problems, rel, body)
    if entries is None:
        return
    if ":hidden:" not in _options(body)[0]:
        errors.append(
            "menu: the toctree of a level page is hidden: add :hidden:, the "
            "Categories cards show it"
        )
    for target, title in _titles(body).items():
        name = target.removesuffix("/index")
        if name in MENU_CATEGORIES and title != CATEGORY_NAMES[name]:
            errors.append(
                f"menu: '{title}' names the {name} category in the sidebar: the "
                f"sidebar name is {CATEGORY_NAMES[name]}"
            )
    allowed = [f"{c}/index" for c in MENU_CATEGORIES]
    previous: str | None = None
    seen: set[str] = set()
    for entry in entries:
        target = _target(entry)
        if target not in allowed:
            errors.append(
                f"menu: '{entry}' is not a category index: a level lists only "
                f"{', '.join(allowed)}, remove it"
            )
            continue
        if target in seen:
            errors.append(f"menu: '{entry}' is listed twice: remove the second one")
            continue
        seen.add(target)
        if previous and allowed.index(target) < allowed.index(previous):
            errors.append(
                f"menu: '{entry}' comes after '{previous}': list the categories "
                f"in the order {', '.join(MENU_CATEGORIES)}"
            )
        previous = target


def _check_category_names(problems: dict[str, list[str]], workspace: Path, level: str):
    """A category index has the bare category name as its H1.

    Args:
        problems: The errors so far, by file.
        workspace: The language repository's root.
        level: The level whose categories are checked.
    """
    for category in MENU_CATEGORIES:
        index = workspace / level / category / "index.md"
        if not index.is_file():
            continue
        h1 = re.search(r"^# (.+?)\s*$", index.read_text(encoding="utf-8"), re.M)
        title = CATEGORY_NAMES[category]
        if not h1 or h1.group(1) != title:
            found = f"'{h1.group(1)}'" if h1 else "no H1"
            problems.setdefault(f"{level}/{category}/index.md", []).append(
                f"menu: the H1 of a category index is the category name, '{title}' "
                f"(found {found})"
            )


def _check_numbering(problems: dict[str, list[str]], workspace: Path):
    """No toctree numbers its entries.

    Args:
        problems: The errors so far, by file.
        workspace: The language repository's root.
    """
    pages = [*sorted(workspace.glob("*.md"))]
    sections = declared(workspace)
    for directory in sorted(workspace.iterdir()):
        if directory.is_dir() and (
            _LEVEL_DIR.fullmatch(directory.name) or directory.name in sections
        ):
            pages += sorted(directory.rglob("*.md"))
    for page in pages:
        if page.name in ROOT_EXCLUDES:
            continue
        options = _options(page.read_text(encoding="utf-8"))
        if any(line.startswith(":numbered:") for tree in options for line in tree):
            problems.setdefault(page.relative_to(workspace).as_posix(), []).append(
                "menu: a toctree uses :numbered:: the sidebar shows no section "
                "numbers, remove it"
            )


def check_menu(workspace: Path) -> dict[str, list[str]]:
    """Check the site menu of a language repository.

    Args:
        workspace: The language repository's root.

    Returns:
        The errors, by file or directory relative to the workspace. A file
        without errors is left out.
    """
    problems: dict[str, list[str]] = {}
    _check_top_level_pages(problems, workspace)
    _check_numbering(problems, workspace)
    listed = _check_root(problems, workspace)
    for d in sorted(p for p in workspace.iterdir() if p.is_dir()):
        if not _LEVEL_DIR.fullmatch(d.name):
            continue
        if d.name not in LEVELS:
            problems.setdefault(f"{d.name}/", []).append(
                f"menu: {d.name}/ is not a level from A1 to B2: the Coursebook "
                "has no levels above B2, remove the directory"
            )
            continue
        rel = f"{d.name}/index.md"
        index = d / "index.md"
        if not index.is_file():
            problems.setdefault(rel, []).append(
                f"menu: {d.name}/ has no index.md: add the level index"
            )
        else:
            if _orphan(index.read_text(encoding="utf-8")):
                problems.setdefault(rel, []).append(
                    "menu: marked 'orphan: true': remove it and list "
                    f"{d.name}/index in the top-level index.md toctree"
                )
            if d.name not in listed:
                problems.setdefault(rel, []).append(
                    f"menu: {d.name}/index is not in the top-level index.md "
                    "toctree: list it there, in order from A1 to B2"
                )
        _check_level(problems, workspace, d.name)
        _check_category_names(problems, workspace, d.name)
    for problem in config_problems(workspace):
        problems.setdefault(CONFIG_FILE, []).append(f"menu: {problem}")
    for section, title in declared(workspace).items():
        d = workspace / section
        if not d.is_dir():
            continue
        rel = f"{section}/index.md"
        if not (d / "index.md").is_file():
            problems.setdefault(rel, []).append(
                f"menu: {section}/ has no index.md: add the section index, "
                f"with the H1 '{title}'"
            )
            continue
        if _orphan((d / "index.md").read_text(encoding="utf-8")):
            problems.setdefault(rel, []).append(
                "menu: marked 'orphan: true': remove it and list "
                f"{section}/index in the top-level index.md toctree"
            )
        if section not in listed:
            problems.setdefault(rel, []).append(
                f"menu: {section}/index is not in the top-level index.md "
                "toctree: list it there, after the levels and before the Glossary"
            )
        check_section_index(problems, workspace, section, title)
    return {rel: errors for rel, errors in problems.items() if errors}
