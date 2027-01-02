"""A page's Markdown, read as blocks the page standard can measure.

The checks in ``standard.py`` and ``glossary.py`` count words, sentences,
headings and table columns. They read the page through MyST's own Markdown
parser, so a line inside a fence is never mistaken for a heading or a table.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt
from markdown_it.rules_block.table import escapedSplit
from markdown_it.token import Token
from mdit_py_plugins.colon_fence import colon_fence_plugin
from mdit_py_plugins.deflist import deflist_plugin

from ol.authoring.specs_data import SPECS

_PARSER = MarkdownIt("commonmark").enable("table")
_PARSER.use(colon_fence_plugin).use(deflist_plugin)

_DIRECTIVE = re.compile(r"\{([a-z-]+)\}\s*(.*)")
_OPTION = re.compile(r"^:[a-z-]+:")
_NOT_PROSE = {"audio-examples", "toctree", "glossary", "code-block", "related-articles"}

ROLE = re.compile(r"\{([a-z-]+)\}`([^`]*)`")
EXPLICIT_TARGET = re.compile(r"^(.*?)\s*<([^<>]+)>$", re.S)
_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_LINK_TARGET = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
_MARKUP = re.compile(r"(?<!\\)[*`]+|(?<![\w\\])_+|_+(?![\w])")
_ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|])")
# A sentence ends at . ! ? or …, then any closing marks, then a space, before a
# capital or a digit that opening marks may precede. French sets a no-break
# space inside « » (« Oui. »), so a closing » may follow one, and an opening «
# may be followed by one.
_SENTENCE_END = re.compile(
    r"(?<=[.!?…])(?:[\u00a0\u202f]?[\"'”’)\]»])*\s+"
    r"(?=(?:[\"'“„(\[«][\u00a0\u202f]?)*[A-ZÀ-ÖØ-ÞŒ0-9])"
)
_WORD = re.compile(r"\w")


@dataclass
class Block:
    """One top-level piece of a page."""

    kind: str
    line: int
    text: str = ""
    level: int = 0
    name: str = ""
    arg: str = ""
    items: list[str] = field(default_factory=list)
    header: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    widths: list[tuple[int, int]] = field(default_factory=list)
    """Each body row of a table, as its line and the cells written on it.

    The parser fills a short row with empty cells and drops the cells past the
    header's, so ``rows`` always has the header's width. ``widths`` keeps what
    the source says.
    """
    children: list[Block] = field(default_factory=list)
    fence: str = ""
    """The run of colons or backticks a directive opens with, such as ``:::``."""

    def is_directive(self, name: str, arg: str | None = None) -> bool:
        """Whether this is the directive ``name``, with ``arg`` when it is given."""
        return (
            self.kind == "directive"
            and self.name == name
            and (arg is None or self.arg == arg)
        )

    @property
    def examples(self) -> bool:
        """Whether this is an ``:::{ol-examples}`` box."""
        return self.is_directive("ol-examples")


@dataclass
class Section:
    """An H2 and everything up to the next H2."""

    title: str
    line: int
    blocks: list[Block]

    def walk(self):
        """Every block of the section, with those inside directives."""
        return walk(self.blocks)


def walk(blocks: list[Block]):
    """Yield ``blocks`` and every block nested inside them."""
    for block in blocks:
        yield block
        yield from walk(block.children)


def _consume(tokens: list[Token], start: int) -> int:
    """The index just past the token closing the one at ``start``."""
    level = tokens[start].level
    i = start + 1
    while tokens[i].level != level or tokens[i].nesting != -1:
        i += 1
    return i + 1


def _inline(token: Token) -> str:
    return " ".join(token.content.split())


def written_cells(line: str) -> int:
    """How many cells a pipe table row is written with.

    Cells are split at each ``|`` that is not escaped as ``\\|``, and a pipe
    at the start or end of the row opens or closes it, as the Markdown parser
    reads a row.

    Args:
        line: One row of a pipe table, as written.

    Returns:
        The number of cells.
    """
    cells = escapedSplit(line.strip())
    if cells and cells[0] == "":
        cells.pop(0)
    if cells and cells[-1] == "":
        cells.pop()
    return len(cells)


def _table(tokens: list[Token], line: int, lines: list[str], offset: int) -> Block:
    block = Block("table", line)
    row: list[str] = []
    in_header = False
    for i, token in enumerate(tokens):
        if token.type == "thead_open":
            in_header = True
        elif token.type == "tbody_open":
            in_header = False
        elif token.type == "tr_open":
            row = []
        elif token.type in ("th_open", "td_open"):
            row.append(_inline(tokens[i + 1]))
        elif token.type == "tr_close":
            if in_header:
                block.header = row
            else:
                block.rows.append(row)
        if token.type == "tr_open" and not in_header and token.map:
            first = token.map[0]
            block.widths.append((offset + first + 1, written_cells(lines[first])))
    return block


def _list(tokens: list[Token], line: int) -> Block:
    block = Block("list", line)
    item_level = tokens[0].level + 1
    for token in tokens:
        if token.type == "list_item_open" and token.level == item_level:
            block.items.append("")
        elif token.type == "inline":
            block.items[-1] = f"{block.items[-1]} {_inline(token)}".strip()
    return block


def _directive(token: Token, line: int) -> Block:
    m = _DIRECTIVE.fullmatch(token.info.strip())
    if not m:
        return Block("code", line, token.content)
    block = Block(
        "directive",
        line,
        token.content,
        name=m[1],
        arg=m[2].strip(),
        fence=token.markup,
    )
    if m[1] not in _NOT_PROSE and not block.examples:
        lines = token.content.split("\n")
        options = 0
        while options < len(lines) and _OPTION.match(lines[options]):
            options += 1
        block.children = parse("\n".join(lines[options:]), line + options)
    return block


_TARGET = re.compile(r"\([^()\s]+\)=")
"""A MyST target on a line of its own, such as ``(a1-grammar-dativ)=``."""


def parse(body: str, offset: int = 0) -> list[Block]:
    """Read a page's Markdown into its top-level blocks.

    Args:
        body: The Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Returns:
        The blocks, in page order.
    """
    tokens = _PARSER.parse(body)
    # The parser splits lines at "\n" alone, after turning "\r\n" and "\r"
    # into "\n", and its line numbers count them that way.
    lines = re.sub(r"\r\n?", "\n", body).split("\n")
    blocks: list[Block] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        line = offset + (token.map[0] if token.map else 0) + 1
        end = i + 1
        if token.type == "heading_open":
            level = int(token.tag[1])
            blocks.append(Block("heading", line, _inline(tokens[i + 1]), level=level))
            end = _consume(tokens, i)
        elif token.type == "paragraph_open":
            text = _inline(tokens[i + 1])
            if not _TARGET.fullmatch(text.strip()):
                # A MyST target, such as a page's label, is not a paragraph.
                blocks.append(Block("paragraph", line, text))
            end = _consume(tokens, i)
        elif token.type == "table_open":
            end = _consume(tokens, i)
            blocks.append(_table(tokens[i:end], line, lines, offset))
        elif token.type in ("bullet_list_open", "ordered_list_open"):
            end = _consume(tokens, i)
            blocks.append(_list(tokens[i:end], line))
        elif token.type == "blockquote_open":
            end = _consume(tokens, i)
            quoted = [_inline(t) for t in tokens[i:end] if t.type == "inline"]
            blocks.append(Block("quote", line, " ".join(quoted)))
        elif token.type == "dl_open":
            end = _consume(tokens, i)
        elif token.type in ("colon_fence", "fence"):
            blocks.append(_directive(token, line))
        i = end
    return blocks


def sections(blocks: list[Block]) -> tuple[list[Block], list[Section]]:
    """Split a page at its H2s.

    Args:
        blocks: The page's blocks.

    Returns:
        What stands between the H1 and the first H2, then the H2 sections.
    """
    opening: list[Block] = []
    found: list[Section] = []
    for block in blocks:
        if block.kind == "heading" and block.level == 1:
            continue
        if block.kind == "heading" and block.level == 2:
            found.append(Section(plain(block.text), block.line, []))
        elif found:
            found[-1].blocks.append(block)
        else:
            opening.append(block)
    return opening, found


def _role_text(m: re.Match) -> str:
    text = m[2]
    if m[1] == "stack":
        return text.partition(" | ")[0]
    target = EXPLICIT_TARGET.match(text)
    return target[1] if target else text


def plain(text: str) -> str:
    """The words of inline Markdown, without its markup.

    Args:
        text: Inline Markdown.

    Returns:
        The text as a reader sees it.
    """
    text = ROLE.sub(_role_text, text)
    text = _LINK.sub(r"\1", text)
    return " ".join(_ESCAPE.sub(r"\1", _MARKUP.sub("", text)).split())


NOTE_MARKS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
"""The superscript digits that mark a table cell for a note under the table."""
CELL_MARK = re.compile(f"([{NOTE_MARKS}]+)$")
NOTE_MARK = re.compile(f"([{NOTE_MARKS}]+)\\s")


def cell_mark(cell: str) -> str | None:
    """The superscript digits a table cell ends with, or None."""
    m = CELL_MARK.search(cell.strip())
    return m[1] if m else None


def note_mark(block: Block) -> str | None:
    """The superscript digits a paragraph opens with, which make it a note."""
    if block.kind != "paragraph":
        return None
    m = NOTE_MARK.match(block.text)
    return m[1] if m else None


def table_notes(blocks: list[Block]):
    """Each table in ``blocks`` with the notes straight under it.

    A note is a paragraph that opens with superscript digits. The notes of a
    table follow it directly, one paragraph each. A note under anything else
    is yielded with None for its table.

    Yields:
        A table or None, and its notes.
    """
    table: Block | None = None
    notes: list[Block] = []
    for block in blocks:
        if note_mark(block):
            notes.append(block)
            continue
        if table is not None or notes:
            yield table, notes
        table, notes = (block, []) if block.kind == "table" else (None, [])
    if table is not None or notes:
        yield table, notes


def without_table_notes(blocks: list[Block]) -> list[Block]:
    """``blocks`` without the notes that stand straight under a table."""
    under = {
        id(note) for table, notes in table_notes(blocks) if table for note in notes
    }
    return [block for block in blocks if id(block) not in under]


def link_targets(text: str) -> list[str]:
    """Where each Markdown link in ``text`` goes."""
    return _LINK_TARGET.findall(text)


def word_count(text: str) -> int:
    """The words in plain text. A lone symbol such as an arrow is not a word."""
    return sum(1 for word in text.split() if _WORD.search(word))


def sentences(text: str) -> list[str]:
    """Split plain text into sentences.

    A full stop ends a sentence unless it closes an abbreviation in
    ``sentence_abbreviations`` in ``specs.yml``.

    Args:
        text: Plain text.

    Returns:
        The sentences, each with at least one word.
    """
    parts = _SENTENCE_END.split(guard_abbreviations(text))
    restored = [unguard_abbreviations(p) for p in parts]
    return [p for p in restored if word_count(p)]


def guard_abbreviations(text: str) -> str:
    """Hide the full stop and space of each abbreviation, so neither ends a sentence.

    Args:
        text: Plain text.

    Returns:
        The text with every abbreviation in ``sentence_abbreviations`` guarded;
        ``unguard_abbreviations`` gives it back.
    """
    for abbreviation in SPECS["common"]["sentence_abbreviations"]:
        text = re.sub(
            rf"(?<!\w){re.escape(abbreviation)}\s",
            lambda m: m[0].replace(".", "\0").replace(" ", "\1"),
            text,
            flags=re.I,
        )
    return text


def unguard_abbreviations(text: str) -> str:
    """Give back the full stops and spaces ``guard_abbreviations`` hid.

    Args:
        text: Guarded text, or part of it.

    Returns:
        The text as it was.
    """
    return text.replace("\0", ".").replace("\1", " ")
