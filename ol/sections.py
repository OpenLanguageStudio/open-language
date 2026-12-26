"""Sections: parts of a Coursebook that stand beside the levels.

A language repository may declare sections in ``open-language.yml``, each by
its directory with the title the sidebar shows::

    sections:
      citizenship:
        title: Citizenship test
        closing_sections: [Questions]

``closing_sections`` is optional: the headings a page of the section may close
with, after the words and before Related articles, each at most once.

A section is not a level. Its pages are held to the rules of topics pages:
each is a word pack, or a Situation page when its front matter has a
``how-to:`` list. The section index lists group indexes, as a level's topics
index does, and the groups hold the pages. Wherever a check needs a level, a
section page is read as a page of ``SECTION_LEVEL``.

A section page is labelled ``<section>-<name>``, a group index
``<section>-<group>-index`` and the section index ``<section>-index``. Its
track is addressed ``<section>/topics/<name>``. Section pages carry no running
number in their file names.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from ol.levels import LEVELS
from ol.workspace import CONFIG_FILE

SECTION_LEVEL = "b1"
"""The level a section page is read as wherever a check needs one."""
CATEGORY = "topics"
"""The category whose rules a section page is held to."""
CONFIG_KEY = "sections"
"""The key of ``open-language.yml`` that declares the sections."""

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@lru_cache(maxsize=8)
def read_sections(
    config: Path, stamp: int
) -> tuple[dict[str, str], tuple[str, ...], dict[str, tuple[str, ...]]]:
    """Read the sections of one ``open-language.yml``, once for each version of it.

    Args:
        config: The file.
        stamp: Its modification time, so a changed file is read again.

    Returns:
        The sections declared well, by directory, what is wrong with the
        others, and the closing sections each declares.
    """
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {}, (), {}
    raw = data.get(CONFIG_KEY) if isinstance(data, dict) else None
    if raw is None:
        return {}, (), {}
    if not isinstance(raw, dict):
        return (
            {},
            (
                f"'{CONFIG_KEY}:' is a mapping of section directories, such as "
                "'citizenship: {title: Citizenship test}'",
            ),
            {},
        )
    found: dict[str, str] = {}
    problems: list[str] = []
    closings: dict[str, tuple[str, ...]] = {}
    for name, value in raw.items():
        title = value.get("title") if isinstance(value, dict) else None
        if not isinstance(name, str) or not NAME.fullmatch(name):
            problems.append(
                f"section '{name}' is not a directory name of lower-case letters "
                "and digits joined by hyphens"
            )
        elif name in LEVELS or name in ("index", "_build"):
            problems.append(f"section '{name}' has the name of a level or page")
        elif not isinstance(title, str) or not title.strip():
            problems.append(f"section '{name}' has no 'title:'")
        else:
            found[name] = title.strip()
            closing = value.get("closing_sections", [])
            if isinstance(closing, list) and all(
                isinstance(h, str) and h.strip() for h in closing
            ):
                closings[name] = tuple(h.strip() for h in closing)
            else:
                problems.append(
                    f"section '{name}': 'closing_sections:' is a list of headings, "
                    "such as '[Questions]'"
                )
    return found, tuple(problems), closings


def sections_and_problems(
    workspace: Path | None,
) -> tuple[dict[str, str], tuple[str, ...]]:
    """The sections of a workspace and their problems, as ``read_sections`` gives them.

    Args:
        workspace: The language repository's root, or None.

    Returns:
        The sections by directory and the problems, both empty without a
        workspace or a configuration file.
    """
    found, problems = read_workspace(workspace)[:2]
    return found, problems


def read_workspace(workspace: Path | None):
    """Everything ``read_sections`` gives for a workspace.

    Args:
        workspace: The language repository's root, or None.

    Returns:
        The sections, their problems and their closing sections, all empty
        without a workspace or a configuration file.
    """
    if workspace is None:
        return {}, (), {}
    config = Path(workspace) / CONFIG_FILE
    if not config.is_file():
        return {}, (), {}
    return read_sections(config.resolve(), config.stat().st_mtime_ns)


def closing_sections(workspace: Path | None, section: str | None) -> tuple[str, ...]:
    """The headings a page of a section may close with, after the words.

    Args:
        workspace: The language repository's root.
        section: The section's directory, or None for a page outside them.

    Returns:
        The headings, in the order declared; none for a section that declares
        none, or for no section.
    """
    if section is None:
        return ()
    return read_workspace(workspace)[2].get(section, ())


def declared(workspace: Path | None) -> dict[str, str]:
    """The sections a repository declares, by directory, with their titles.

    Args:
        workspace: The language repository's root.

    Returns:
        Each section's title by its directory, in the order of
        ``open-language.yml``. A section declared wrongly is left out.
    """
    return dict(sections_and_problems(workspace)[0])


def config_problems(workspace: Path | None) -> tuple[str, ...]:
    """What is wrong with the ``sections:`` key of ``open-language.yml``.

    Args:
        workspace: The language repository's root.

    Returns:
        One message for each problem, none when the key is right or absent.
    """
    return sections_and_problems(workspace)[1]


def section_of(parts, workspace: Path | None) -> str | None:
    """The section a page belongs to.

    Args:
        parts: The page's path below the workspace, without ``.md``.
        workspace: The language repository's root.

    Returns:
        The section's directory, or None for a page outside the sections.
    """
    if not parts or len(parts) < 2:
        return None
    return parts[0] if parts[0] in declared(workspace) else None


def level_of(parts, workspace: Path | None) -> str | None:
    """The level a page counts as.

    Args:
        parts: The page's path below the workspace, without ``.md``.
        workspace: The language repository's root.

    Returns:
        The page's own level, ``SECTION_LEVEL`` for a page of a section, or
        None for a page outside both.
    """
    if not parts:
        return None
    if parts[0] in LEVELS:
        return parts[0]
    return SECTION_LEVEL if section_of(parts, workspace) else None


def as_level_path(parts, workspace: Path | None) -> tuple[str, ...] | None:
    """A section page's path as the topics page it is checked as.

    ``citizenship/federal-states/berlin`` is read as
    ``b1/topics/federal-states/berlin``. Any other path is returned unchanged.

    Args:
        parts: The page's path below the workspace, without ``.md``.
        workspace: The language repository's root.

    Returns:
        The path the page is checked as, or None when ``parts`` is None.
    """
    if parts is None:
        return None
    parts = tuple(parts)
    if section_of(parts, workspace):
        return (SECTION_LEVEL, CATEGORY, *parts[1:])
    return parts


def track_address(section: str, name: str) -> str:
    """The address of a section page's track, ``<section>/topics/<name>``.

    Args:
        section: The section's directory.
        name: The page's file name, without ``.md``.

    Returns:
        The address, such as ``citizenship/topics/elections``.
    """
    return f"{section}/{CATEGORY}/{name}"


def page_label(parts) -> str:
    """The label a section page gets: ``<section>-<name>`` for a page.

    A group index is ``<section>-<group>-index`` and the section index
    ``<section>-index``, its path joined by hyphens.

    Args:
        parts: The page's path below the workspace, without ``.md``.

    Returns:
        The label, such as ``citizenship-berlin``.
    """
    if parts[-1] == "index":
        return "-".join(parts)
    return f"{parts[0]}-{parts[-1]}"


def is_section_label(label: str, workspace: Path | None) -> bool:
    """Whether a label has the shape of a section page's.

    Args:
        label: The label, such as ``citizenship-berlin``.
        workspace: The language repository's root, which declares the sections.

    Returns:
        True when the label starts with a declared section and a hyphen.
    """
    return any(
        label.startswith(f"{name}-") and len(label) > len(name) + 1
        for name in declared(workspace)
    )
