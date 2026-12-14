"""The code of every check, read from ``codes.yml``, and the line a finding points at.

Every finding ``ol validate`` reports carries a code: a writing rule's ID when
the check enforces one (``OL-W26``, see :mod:`ol.authoring.rules`), otherwise
the check's own code from ``codes.yml`` (``OL-S1``). A check names its code,
``rep.error(..., code="OL-S1")``, and :func:`require` raises when
``codes.yml`` does not define it.

A finding points at a line, so an editor can mark it and a bend on the line
above can bend it. A message that names its line (``line 12: ...``) points
there. Otherwise the code's ``anchor`` in ``codes.yml`` says where: the title,
the lead, the first toctree, a front matter key or a heading. A finding about
the whole page points at line 1.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

CODES_PATH = Path(__file__).resolve().parent / "codes.yml"
CODE = r"[A-Z]{2,}-[A-Z]+\d+"
SEVERITIES = ("error", "warning", "info")
# The level a Report records for each severity.
LEVELS = {"error": "ERROR", "warning": "WARN", "info": "INFO"}
SEVERITY = {level: severity for severity, level in LEVELS.items()}

_LINE = re.compile(r"\bline (\d+)\b")
_FENCE = re.compile(r"^\s*(```|~~~)")


class UnknownCode(KeyError):
    """A check names a code that codes.yml does not define."""


@dataclass(frozen=True)
class Code:
    """One check: its code, what it holds a page to, its severity and anchor."""

    code: str
    summary: str
    severity: str
    anchor: str | None = None


def _load() -> dict[str, Code]:
    data = yaml.safe_load(CODES_PATH.read_text(encoding="utf-8")) or {}
    return {
        code: Code(code, entry["summary"], entry["severity"], entry.get("anchor"))
        for code, entry in data.items()
    }


CODES = _load()


def require(code: str) -> Code:
    """The check with ``code``, or UnknownCode when codes.yml has none."""
    try:
        return CODES[code]
    except KeyError:
        raise UnknownCode(f"{code} is not defined in codes.yml") from None


def sort_key(code: str) -> tuple[str, int]:
    """Order codes by family, then number: OL-S2 before OL-S10."""
    prefix, number = re.fullmatch(r"(.*?)(\d+)", code).groups()
    return prefix, int(number)


def line_in(message: str) -> int | None:
    """The line a message names, as in ``line 12: ...``, or None."""
    match = _LINE.search(message)
    return int(match.group(1)) if match else None


def strip_line(message: str) -> str:
    """The message without a leading ``line 12: `` the editor shows anyway."""
    return re.sub(r"^line \d+: ", "", message)


@dataclass(frozen=True)
class Finding:
    """One finding on a page: its level, code, message and the line it marks."""

    level: str
    code: str
    message: str
    line: int
    column: int = 1
    # False for an error that fails its page even when the page is in the baseline.
    baseline: bool = True

    @property
    def text(self) -> str:
        """The message with its code in front, as printed."""
        return f"{self.code}: {self.message}"

    @property
    def severity(self) -> str:
        """error, warning or info."""
        return SEVERITY[self.level]


def _front_matter_end(lines: list[str]) -> int:
    """The index of the line that closes the front matter, or -1 without one."""
    if not lines or lines[0].lstrip("﻿").strip() != "---":
        return -1
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return i
    return -1


def _body_lines(lines: list[str], start: int):
    """Yield (index, line) for each line from ``start`` outside a code fence."""
    fenced = False
    for i in range(start, len(lines)):
        if _FENCE.match(lines[i]):
            fenced = not fenced
            continue
        if not fenced:
            yield i, lines[i]


def anchor_line(text: str, anchor: str | None) -> int:
    """The line ``anchor`` names on the page, from 1, or 1 when it has none.

    Args:
        text: The page's source.
        anchor: ``title``, ``lead``, ``toctree``, ``front-matter:<key>`` or
            ``heading:<text>``.

    Returns:
        The line number.
    """
    if not anchor:
        return 1
    lines = text.splitlines()
    end = _front_matter_end(lines)
    if anchor.startswith("front-matter:"):
        key = anchor.split(":", 1)[1]
        for name in dict.fromkeys((key, key.rsplit(".", 1)[-1])):
            pattern = re.compile(rf"^\s*{re.escape(name)}\s*:")
            for i in range(1, max(end, 0)):
                if pattern.match(lines[i]):
                    return i + 1
        return 1
    body = list(_body_lines(lines, end + 1))
    if anchor == "toctree":
        found = next((i for i, line in body if "{toctree}" in line), None)
        if found is None:
            found = next(
                (i for i, line in enumerate(lines) if "{toctree}" in line), None
            )
        return found + 1 if found is not None else 1
    if anchor.startswith("heading:"):
        wanted = anchor.split(":", 1)[1]
        heading = re.compile(rf"^#{{1,6}} {re.escape(wanted)}\s*$")
        return next((i + 1 for i, line in body if heading.match(line)), 1)
    title = next((i for i, line in body if line.startswith("# ")), None)
    if title is None:
        return 1
    if anchor == "title":
        return title + 1
    if anchor == "lead":
        for i, line in body:
            s = line.strip()
            if i > title and s and not s.startswith(("#", ":", "(", "<!--", "`")):
                return i + 1
        return title + 1
    raise ValueError(f"unknown anchor {anchor!r}")
