"""The writing rules, read from their files, and the bends a page declares.

The global rules are ``docs/reference/writing-rules.md`` in this repository,
shipped inside the package so every language repository checks against the
rules of the release it pins. A language's own rules are
``standards/writing-<language code>.md`` in its repository. Each rule opens
with its ID in bold, as in ``**OL-W26.**`` or ``**DE-W1. Sie and du in tabs.**``.

A check that enforces a rule names it, and the ID must be one the rules file
defines: :func:`require` raises otherwise, so a check never cites a rule that
does not exist.

A page bends a rule, or any check by its code (``ol.authoring.codes``), with
a comment::

    <!-- OL-W8 bent: this page compares the two registers line by line -->

On a line of its own directly above a line of text, the bend suppresses the
findings of that rule on that line only. Anywhere else, it suppresses them on
the whole page. Every bend is listed in the output, so every bend stays
visible, and the build removes the comment.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

RULES_FILE = "writing-rules.md"
PACKAGED = Path(__file__).resolve().parent / RULES_FILE
SOURCE = Path(__file__).resolve().parents[2] / "docs" / "reference" / RULES_FILE

RULE_ID = r"[A-Z]{2,}-W\d+"
# A rule opens a paragraph with its ID in bold: **OL-W26.** or **DE-W1. Title.**
DEFINITION = re.compile(rf"^\*\*({RULE_ID})\.(.*?)\*\*(.*)$", re.M)
NARROWS = re.compile(rf"\bNarrows ({RULE_ID})\b")
# A bend names a writing rule or the code of a check (codes.CODE).
BEND = re.compile(r"<!--\s*([A-Z]{2,}-[A-Z]+\d+) bent:\s*(.*?)\s*-->", re.S)


class UnknownRule(KeyError):
    """A check cites a rule ID that no rules file defines."""


def global_rules_file() -> Path:
    """The global rules shipped with the package, or the repository's copy."""
    return PACKAGED if PACKAGED.is_file() else SOURCE


def parse(text: str) -> dict[str, str]:
    """Every rule a rules file defines, by ID, with the paragraph that opens it.

    Args:
        text: The rules file's Markdown.

    Returns:
        The rule's opening paragraph by ID, in the order the file gives them.
    """
    rules: dict[str, str] = {}
    for match in DEFINITION.finditer(text):
        start = match.start()
        end = text.find("\n\n", start)
        rules[match.group(1)] = text[start : end if end != -1 else len(text)]
    return rules


@cache
def global_rules() -> dict[str, str]:
    """The global rules, OL-W1 onwards."""
    return parse(global_rules_file().read_text(encoding="utf-8"))


def language_rules_file(workspace: Path | None) -> Path | None:
    """The language repository's own rules file, when it has one."""
    if workspace is None:
        return None
    config = workspace / "open-language.yml"
    code = None
    if config.is_file():
        code = (yaml.safe_load(config.read_text(encoding="utf-8")) or {}).get(
            "language_code"
        )
    path = workspace / "standards" / f"writing-{code}.md"
    return path if code and path.is_file() else None


@cache
def _language_rules(path: Path | None) -> dict[str, str]:
    return parse(path.read_text(encoding="utf-8")) if path else {}


def language_rules(workspace: Path | None) -> dict[str, str]:
    """The rules of the language taught in ``workspace``, by ID."""
    return _language_rules(language_rules_file(workspace))


def known(workspace: Path | None = None) -> dict[str, str]:
    """Every rule a page in ``workspace`` is held to: the global ones and its own."""
    return {**global_rules(), **language_rules(workspace)}


def require(rule: str, workspace: Path | None = None) -> str:
    """Return ``rule`` when a rules file defines it, else raise UnknownRule."""
    if rule not in known(workspace):
        raise UnknownRule(f"{rule} is not defined in any writing rules file")
    return rule


def narrowing(rule: str, workspace: Path | None) -> str | None:
    """The language rule that narrows a global rule, if the language has one."""
    for rule_id, text in language_rules(workspace).items():
        if rule in NARROWS.findall(text):
            return rule_id
    return None


def covers(bent: str, rule: str, workspace: Path | None) -> bool:
    """Whether bending ``bent`` bends ``rule``: itself, or a language rule narrowing it."""
    return rule == bent or bent in NARROWS.findall(
        language_rules(workspace).get(rule, "")
    )


@dataclass(frozen=True)
class Bend:
    """A bend comment: where it is, what it bends, why, and the line it scopes.

    ``target`` is the line the bend stands directly above, or None when the
    bend covers the whole page.
    """

    line: int
    code: str
    reason: str
    target: int | None


def _alone(text: str, start: int, end: int) -> bool:
    """Whether ``text[start:end]`` has nothing but white space beside it on its lines."""
    before = text[text.rfind("\n", 0, start) + 1 : start]
    after_end = text.find("\n", end)
    after = text[end : after_end if after_end != -1 else len(text)]
    return not before.strip() and not after.strip()


def bends(text: str) -> list[Bend]:
    """Every bend a page declares, with the line each one scopes.

    A bend on lines of its own scopes the next line, past any other bends
    stacked under it, when that line has text. Any other bend, one beside text
    or followed by a blank line, covers the whole page.
    """
    matches = list(BEND.finditer(text))
    lines = text.splitlines()
    # The lines taken up by bends that stand on lines of their own.
    own: set[int] = set()
    for match in matches:
        if _alone(text, match.start(), match.end()):
            first = text.count("\n", 0, match.start())
            own.update(range(first, text.count("\n", 0, match.end()) + 1))
    found = []
    for match in matches:
        line = text.count("\n", 0, match.start()) + 1
        target = None
        if _alone(text, match.start(), match.end()):
            nxt = text.count("\n", 0, match.end()) + 1
            while nxt in own:
                nxt += 1
            if nxt < len(lines) and lines[nxt].strip():
                target = nxt + 1
        found.append(Bend(line, match.group(1), match.group(2), target))
    return found


def strip_bends(text: str) -> str:
    """The page without its bend comments, keeping every line where it was."""
    return BEND.sub(lambda match: "\n" * match.group(0).count("\n"), text)
