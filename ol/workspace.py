"""Where a language workspace keeps its pages.

A language repository keeps its pages at its top level, with ``conf.py`` next to
``open-language.yml``. The workspace root is the source Sphinx builds, and every
path to a page (its name, its level and category, a site-root link) is read
from there.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Hashable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

CONFIG_FILE = "open-language.yml"

ROOT_EXCLUDES = frozenset({"_build", ".venv", ".github", "README.md", "AGENTS.md"})
"""Files and folders at the top of a workspace that are never pages."""


def find_workspace(path: Path) -> Path | None:
    """Return the workspace a page belongs to.

    Args:
        path: A file in the workspace.

    Returns:
        The nearest folder above ``path`` that holds ``open-language.yml``, or
        None.
    """
    for parent in path.resolve().parents:
        if (parent / CONFIG_FILE).is_file():
            return parent
    return None


def page_path(path: Path, workspace: Path) -> tuple[str, ...] | None:
    """Return a page's path below the workspace, without ``.md``.

    Args:
        path: The page's file.
        workspace: The language repository's root.

    Returns:
        The parts of the path, or None when the file is outside the workspace.
    """
    try:
        relative = path.resolve().relative_to(workspace.resolve())
    except ValueError:
        return None
    return relative.with_suffix("").parts


def markdown_files(workspace: Path) -> list[Path]:
    """Every Markdown file of a workspace that may be a page, in path order.

    A folder or file whose name starts with ``.`` or ``_`` holds no page, nor
    does anything in ``ROOT_EXCLUDES``, so the walk never opens ``.git``,
    ``.venv`` or ``_build``.

    Args:
        workspace: The language repository's root.

    Returns:
        The files.
    """
    root = os.fspath(workspace)

    def kept(name: str, folder: str) -> bool:
        return not name.startswith((".", "_")) and not (
            folder == root and name in ROOT_EXCLUDES
        )

    found = []
    for folder, folders, files in os.walk(root):
        folders[:] = [name for name in folders if kept(name, folder)]
        found += [
            Path(folder, name)
            for name in files
            if name.endswith(".md") and kept(name, folder)
        ]
    return sorted(found)


RUN: ContextVar[dict[Hashable, object] | None] = ContextVar("run", default=None)
"""What ``held`` has read in the current ``one_run``, or None outside one."""


@contextmanager
def one_run() -> Iterator[None]:
    """Read the workspace once for everything inside the block.

    ``ol validate`` checks every page inside one run, and pages do not change
    while it runs, so what ``held`` reads is kept until the block ends. Outside
    a run each call reads again, so an editor's language server sees a page as
    soon as it is written. A run inside a run is the same run.

    Returns:
        A context manager, also usable as a decorator.
    """
    if RUN.get() is not None:
        yield
        return
    token = RUN.set({})
    try:
        yield
    finally:
        RUN.reset(token)


def held[T](key: Hashable, read: Callable[[], T]) -> T:
    """What ``read`` returns, read once per ``key`` within ``one_run``.

    Args:
        key: What is read, such as ``("pages", workspace)``.
        read: Reads it.

    Returns:
        The value, read now outside a run, or first inside one.
    """
    values = RUN.get()
    if values is None:
        return read()
    if key not in values:
        values[key] = read()
    return values[key]  # type: ignore[return-value]
