"""A comma before a word that joins two clauses (OL-W41).

"My head hurts, and my back hurts." takes no comma, and neither does "J'ai
faim, et je suis fatigué." A comma before a joining word (``JOINS``, in
English, German, Spanish and French) stays where it ends a list ("shops,
offices, and strangers"), and German keeps the comma that closes an inserted clause before *und* or *oder* ("Er
sagte, dass er kommt, und ging."). Both have another comma earlier in the
sentence, so a comma before a joining word is reported only when it is the
first comma since the sentence began: since the start of the paragraph, list
item or example line, or the last ``.``, ``!``, ``?``, ``:`` or ``;``.
A comma after a single word ("Yes, and you?") follows an interjection or a
name, not a clause, and passes.

Prose, ``ol-examples`` boxes and track lines are read, in English and in the
language taught. Code, headings, tables, directive lines and HTML comments
are not.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

#: The words that join two clauses, in every language of the coursebook:
#: English, German (*und*, *oder*), Spanish (*y*, *e*, *o*, *u*) and French
#: (*et*, *ou*; *où*, "where", joins no clauses).
JOINS = ("and", "or", "und", "oder", "y", "e", "o", "u", "et", "ou")

COMMA_JOIN = re.compile(r",\s+(" + "|".join(JOINS) + r")\s")
# Punctuation that starts a sentence or a clause over, when a space follows.
BOUNDARY = re.compile(r"[.!?:;](?=\s|$)")
# Link targets, inline code and role targets hold dots and commas that are
# not the sentence's punctuation.
MASKED = re.compile(r"\]\([^)]*\)|`[^`]*`|<[^>\n]*>")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
BLOCK = re.compile(r"^(:{3,})\{(?:ol-examples|audio-examples)\}")
OPTION = re.compile(r"^:[\w-]+:")

Unit = list[tuple[int, str]]
"""Lines read as one run of text: (file line, text)."""


def units(body: str, offset: int = 0) -> Iterator[Unit]:
    """Yield each run of text a sentence can span, as :func:`runs` reads them."""
    for unit in runs(body, offset):
        yield unit[1]


def runs(body: str, offset: int = 0) -> Iterator[tuple[str, Unit]]:
    """Yield each run of text a sentence can span, with its kind.

    A prose paragraph or list item is one run of kind ``prose``, over however
    many lines it is wrapped. In an examples box or a track, consecutive
    sentence lines are one run (``sentence``) and consecutive translation lines
    (``: ...``) another (``translation``), so a passage wrapped over lines reads
    as written.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Yields:
        Each run's kind, and its lines with their file line numbers.
    """
    run: Unit = []
    kind = None
    fence = None  # the colons that close the examples box or track being read
    in_fence = in_comment = False
    for number, line in enumerate(body.splitlines(), offset + 1):
        s = line.strip()
        if in_comment or s.startswith("<!--"):
            in_comment = "-->" not in s
            new, text = None, None
        elif in_fence or s.startswith("```"):
            if s.startswith("```"):
                in_fence = not in_fence
            new, text = None, None
        elif fence:
            if s == fence:
                fence = None
                new, text = None, None
            elif not s or OPTION.match(s):
                new, text = None, None
            elif s.startswith(":"):
                new, text = "translation", s[1:].strip()
            else:
                new, text = "sentence", s
        elif opened := BLOCK.match(s):
            fence = opened.group(1)
            new, text = None, None
        elif not s or s.startswith(("#", "|", ":")):
            new, text = None, None
        elif LIST_ITEM.match(line):
            new, text = "item", s
        else:
            new, text = "prose", s
        if run and (new != kind or new in (None, "item")):
            yield kind, run
            run = []
        kind = "prose" if new == "item" else new
        if text:
            run.append((number, text))
    if run:
        yield kind, run


def clause_commas(run: Unit) -> Iterator[tuple[int, str]]:
    """Find each comma in ``run`` that joins two clauses.

    Args:
        run: Lines read as one run of text.

    Yields:
        The file line of the comma and the joining word after it.
    """
    starts = []
    text = ""
    for number, part in run:
        starts.append((len(text), number))
        text += part + " "
    masked = MASKED.sub(lambda m: "x" * len(m.group()), text)
    for m in COMMA_JOIN.finditer(masked):
        begun = 0
        for b in BOUNDARY.finditer(masked, 0, m.start()):
            begun = b.end()
        lead = masked[begun : m.start()]
        # One word before the comma is an interjection or a name ("Yes, and
        # you?"), not a clause.
        if "," not in lead and len(lead.split()) > 1:
            line = max(number for start, number in starts if start <= m.start())
            yield line, m.group(1)


def check_clause_commas(rep, body: str, offset: int = 0):
    """Report each comma before a word that joins two clauses (OL-W41).

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.
    """
    for run in units(body, offset):
        for line, word in clause_commas(run):
            rep.error(
                f"line {line}: comma before '{word}' joins two clauses: drop the "
                "comma or split the sentence (a comma before a joining word only "
                "ends a list of three or more)",
                rule="OL-W41",
                line=line,
            )
