#!/usr/bin/env python3
"""Validate Open Language docs articles / indexes against the authoring templates.

Usage:
    ol validate [--workspace /path/to/<language>] [--type TYPE] FILE [FILE...]

- FILE paths must live under <workspace>/<level>/<category>/... ; the
  content type is inferred from the path (how-to/grammar/writing/
  vocabulary/topics) unless --type is given. A page under topics/ whose
  front matter has a how-to: list is a situation page, and is checked as
  one (ADR 6).
- index.md files get index checks (toctree present, entries resolve, no orphan
  articles, no CEFR level in the title, no References section); other .md files
  get article checks per specs.yml.
- Every :::{audio-examples} block is read by ol.blocks and reported with each
  refusal code it earns (an option the block does not take, a bad :track:
  address, missing examples, a duplicate that writes, a sentence given twice).
  A block that writes its track also needs a :title:, an example count or
  model-text length within the limits in specs.yml, and no dash in its
  :title-en:. Refusals that need every page (a track written twice, a
  duplicate of a track nobody writes) are reported by `ol validate`.
- Every page is checked for what its front matter and boxes promise
  (ol/authoring/on_page.py): a description that fits and matches
  og:description, every keyword on the page, and every examples box line
  given by a track on the page.
- Prose is checked for stock machine-writing vocabulary (specs.yml
  ai_vocabulary). Example blocks, tables and code are not prose.
- Prose, example boxes and track lines are checked for a comma before a word
  that joins two clauses (ol/authoring/commas.py).
- Article structure: no CEFR level or category prefix in the title, no
  hand-numbered headings, no external-reading or "See also" section, at most
  `max_prerequisites` Prerequisites links, no Related articles link to another article of the same
  subcategory (its index links them all), and, in a flat category directory,
  none to the article's toctree neighbour (the build links neighbours).
  A vocabulary or topics pack of other than about `pack_words` words is
  warned about unless its series is a `closed_sets` one, and writing,
  vocabulary and topics file names end in a running number.
- The components (docs/reference/components.md): only the listed directives
  and roles, each on the pages it belongs to, the limits on notices, badges,
  tabs and card grids, and no collapsible. See
  ol/authoring/components.py.
- The page standard (docs/reference/page-standard.md): the opening, headings,
  tables, plain language, the sections of each category, the level and
  Introduction pages, and the glossary. See ol/authoring/standard.py and
  ol/authoring/glossary.py.
- A link in the text to a page that does not exist yet is a wanted page: it
  fails nothing, and `ol wanted` lists it (ol/authoring/wanted.py).
- Stub files (< 200 bytes of body) are reported as STUB, not failed line by line.
- Every finding carries a code (ol/authoring/codes.yml, or a writing rule's
  ID) and marks a line, and a page bends a finding with
  `<!-- OL-S1 bent: reason -->`: on the line above it for that line, anywhere
  else for the page. See docs/reference/linting.md.

Exit code: 1 if any ERROR, else 0. Dependency: PyYAML.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

from ol import sections
from ol.authoring import (
    codes,
    labels,
    learner_text,
    on_page,
    packs,
    phrasing,
    related,
    rules,
    situations,
    skills,
    standard,
    tags,
)
from ol.authoring.codes import Finding
from ol.authoring.commas import check_clause_commas
from ol.authoring.components import Page, check_components, unfenced_lines
from ol.authoring.french import check_spacing
from ol.authoring.glossary import check_glossary_page
from ol.authoring.specs_data import SPECS
from ol.authoring.wanted import page_links
from ol.blocks import Block, BlockFormatError, BlockReader, Box, Refusal
from ol.workspace import find_workspace, page_path

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

CATEGORIES = ("how-to", "grammar", "writing", "vocabulary", "topics")
"""Every category, by directory."""
PAGE_TYPES = (*CATEGORIES, situations.PAGE_TYPE)
"""Every type of article, each with its rules in ``specs.yml``.

A situation page is no category of its own: it lives in topics, and its
``how-to:`` front matter makes it a situation (see :func:`infer_context`).
"""
RETIRED_CATEGORIES = {
    "situations": "a situation page lives in a topics group, "
    "<level>/topics/<group>/<name>.md, marked by its how-to: front matter",
}
"""Category directories no longer read, each with where its pages went."""
STUB_BODY_BYTES = SPECS["common"]["stub_body_bytes"]


class Report:
    """The findings on one page.

    Every finding carries a code: a check names its own with ``code=``
    (``codes.yml``), and a check that enforces a writing rule names the rule
    with ``rule=`` instead, so the message starts with the rule's ID
    (``OL-W26: em dash on line 4``). A finding marks the line ``line=`` gives,
    else the line its message names, else its code's anchor (see
    :mod:`ol.authoring.codes`). An error given ``baseline=False`` fails its page
    even when the page is in the baseline, and sets ``unbaselined``.
    """

    def __init__(self, path: Path, workspace: Path | None = None):
        self.path = path
        self.workspace = workspace
        self.findings: list[Finding] = []
        self._source: str | None = None

    @property
    def source(self) -> str:
        """The page's source, read once, or nothing when there is no file."""
        if self._source is None:
            try:
                self._source = self.path.read_text(encoding="utf-8")
            except OSError:
                self._source = ""
        return self._source

    def anchor(self, anchor: str | None) -> int:
        """The line ``anchor`` names on this page (see ``codes.anchor_line``)."""
        return codes.anchor_line(self.source, anchor)

    def add(
        self,
        level: str,
        msg: str,
        rule: str | None = None,
        code: str | None = None,
        line: int | None = None,
        baseline: bool = True,
    ):
        """Record a finding. Prefer :meth:`error`, :meth:`warn` and :meth:`info`."""
        anchor = None
        if rule is not None:
            code = rules.require(rule, self.workspace)
        elif code is None:
            raise TypeError("a finding names its check with code= or rule=")
        else:
            anchor = codes.require(code).anchor
        if line is None:
            line = codes.line_in(msg)
        if line is None:
            line = self.anchor(anchor)
        self.findings.append(Finding(level, code, msg, line, baseline=baseline))

    def error(
        self,
        msg,
        rule: str | None = None,
        baseline: bool = True,
        code: str | None = None,
        line: int | None = None,
    ):
        self.add("ERROR", msg, rule, code, line, baseline)

    def warn(self, msg, rule: str | None = None, code=None, line: int | None = None):
        self.add("WARN", msg, rule, code, line)

    def info(self, msg, rule: str | None = None, code=None, line: int | None = None):
        self.add("INFO", msg, rule, code, line)

    @property
    def items(self) -> list[tuple[str, str]]:
        """Each finding as (level, message with its code in front)."""
        return [(f.level, f.text) for f in self.findings]

    @property
    def unbaselined(self) -> bool:
        """Whether an error that fails the page even in the baseline remains."""
        return any(not f.baseline for f in self.findings)

    @property
    def failed(self):
        return any(f.level == "ERROR" for f in self.findings)


def read_page(path: Path) -> str:
    """A page's source as the checks read it, without its bend comments."""
    return rules.strip_bends(path.read_text(encoding="utf-8"))


def split_frontmatter(text: str):
    """Return (frontmatter_dict_or_None, body). Tolerates BOM."""
    text = text.lstrip("﻿")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return None, text
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return {"__parse_error__": str(e)}, text[m.end() :]
    return fm or {}, text[m.end() :]


def infer_context(path: Path, workspace: Path | None):
    """Infer (workspace, level, page type) from <workspace>/<level>/<category>/...

    The page type is the category, except that a page under topics/ whose
    front matter has a ``how-to:`` list is a situation page. A page of a
    section ``open-language.yml`` declares is read as a topics page of
    ``ol.sections.SECTION_LEVEL``.

    The workspace, when not given, is the nearest folder above the file that
    holds open-language.yml.
    """
    ws = workspace or find_workspace(path)
    parts = page_path(path, ws) if ws else None
    if parts is None:
        return ws, None, None
    parts = sections.as_level_path(parts, ws)
    level = parts[0] if len(parts) > 1 else None
    category = parts[1] if len(parts) > 2 else None
    if category is not None and category not in CATEGORIES:
        category = None
    if situations.in_home(parts) and path.is_file():
        fm = situations.front_matter(read_page(path))
        if situations.is_situation(parts, fm):
            category = situations.PAGE_TYPE
    return ws, level, category


def language_config(workspace: Path | None) -> dict:
    """The workspace's open-language.yml, or nothing when it has none."""
    if workspace:
        cfg = workspace / "open-language.yml"
        if cfg.exists():
            return yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
    return {}


def page_name(path: Path, workspace: Path | None = None) -> str:
    """Return the page's name in the build: its path below the workspace without .md.

    Args:
        path: The page's file.
        workspace: The language repository's root.

    Returns:
        The name, or the file's stem when it is not under the workspace.
    """
    parts = page_path(path, workspace) if workspace else None
    if parts is None:
        return path.stem
    return "/".join(parts)


def read_blocks(
    rep: Report, path: Path, text: str, workspace: Path | None
) -> list[Block] | None:
    """Read the page's blocks, reporting a block that cannot be read.

    Args:
        rep: The page's report.
        path: The page's file.
        text: The page's Markdown.
        workspace: The language repository's root.

    Returns:
        The blocks, or None when a block cannot be read.
    """
    try:
        return BlockReader().find(page_name(path, workspace), text)
    except BlockFormatError as exc:
        rep.error(f"audio-examples: {exc}", code="OL-A1")
        return None


def check_refusals(rep: Report, block: Block):
    """Report each refusal the block earns on its own, with its code.

    Args:
        rep: The page's report.
        block: The block.
    """
    for code in block.refusals:
        rep.error(
            f"audio-examples (line {block.line}): {code}: {Refusal.DETAILS[code]}",
            code="OL-A2",
        )


def check_audio_block(rep: Report, block: Block, ctype: str | None):
    """Report a block's refusals and check the limits a block that writes must meet.

    Args:
        rep: The page's report.
        block: The block.
        ctype: The page's category, which decides the model-text check.
    """
    where = f"audio-examples (line {block.line})"
    check_refusals(rep, block)
    if not block.writes:
        return
    if not block.title:
        rep.error(
            f"{where}: missing required :title: (native title, spoken in the intro)",
            code="OL-A3",
        )
    if not block.title_en:
        rep.warn(
            f"{where}: no :title-en: (store title falls back to the native title)",
            code="OL-A4",
        )
    limits = SPECS["common"]

    # Store titles follow the "Accusative Case (German A1)" style, which has no
    # dash. A published title keeps its dash in the app when the block gives no
    # :title-en: at all.
    if re.search(r"[\u2013\u2014]| - ", block.title_en or ""):
        rep.error(
            f"{where}: :title-en: contains a dash ({block.title_en!r}): store "
            "titles use no dashes",
            rule="OL-W26",
        )

    if ctype == situations.PAGE_TYPE:
        situations.check_situation_track(rep, block, where)
        return
    if ctype == "how-to" and block.mode != "examples":
        rep.warn(
            f"{where}: a how-to track is ':mode: examples' with one presenter, "
            f"not {block.mode}: dialogues belong to the scene pages",
            code="OL-A5",
        )
    if block.mode in ("passage", "correspondence"):
        if ctype == "writing":
            words = sum(len(example.sentence.split()) for example in block.examples)
            if words < limits["min_model_text_words"]:
                rep.error(
                    f"{where}: model text is {words} words (minimum "
                    f"{limits['min_model_text_words']}): shorter texts make a "
                    "track too short for the stores",
                    code="OL-A6",
                )
        return
    if block.mode == "dialogue":
        return
    if ctype in packs.PACK_CATEGORIES:
        floor = SPECS["types"][ctype]["min_track_examples"]
        if len(block.examples) < floor:
            rep.warn(
                f"{where}: {len(block.examples)} examples (a pack's track runs "
                f"long, {floor} or more: about six lines a verb)",
                code="OL-A7",
            )
        return
    lo, hi = limits["min_audio_examples"], limits["max_audio_examples"]
    if not lo <= len(block.examples) <= hi:
        rep.error(
            f"{where}: {len(block.examples)} examples (a track carries {lo} to "
            f"{hi}; aim for about 20)",
            code="OL-A8",
        )


def first_label(page: str, workspace: Path | None) -> str:
    """The label a page gets when it is first written.

    Args:
        page: The page's name, such as ``citizenship/federal-states/berlin``.
        workspace: The language repository's root, which declares the sections.

    Returns:
        The label: ``citizenship-berlin`` for a page of a section, the page's
        path joined by hyphens for any other.
    """
    parts = page.split("/")
    if sections.section_of(parts, workspace):
        return sections.page_label(parts)
    return labels.label_of(page)


def check_label(rep: Report, body: str, path: Path, workspace: Path | None, offset=0):
    """The page has one label, above its title, that no other page has.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        path: The page's file.
        workspace: The language repository's root.
        offset: Lines above ``body`` in the file.
    """
    if not workspace or page_path(path, workspace) is None:
        return
    found = labels.page_label(body)
    if found is None:
        wanted = first_label(page_name(path, workspace), workspace)
        rep.error(
            f"the page has no label: put '({wanted})=' on the line above its title, "
            "its path when it is first written, and never change it",
            code="OL-L1",
        )
        return
    line, label = found
    if not labels.LABEL.fullmatch(label):
        rep.error(
            f"line {line + offset}: label '{label}' is lower-case letters and digits "
            "joined by hyphens",
            code="OL-L2",
        )
    others = [
        name
        for name in labels.label_index(workspace).get(label, [])
        if name != page_name(path, workspace)
    ]
    if others:
        rep.error(
            f"line {line + offset}: label '{label}' is also the label of "
            f"{', '.join(others)}: every page has its own",
            code="OL-L3",
        )


def check_doc_links(
    rep: Report, body: str, path: Path, workspace: Path | None, offset: int = 0
):
    """Check each link in the text that names a page.

    A page is linked by its label, ``[the dative](#a1-grammar-cases-dativ)``,
    never by its path. A link to a label no page has yet, in the shape of a
    page's path, is a wanted page: it fails nothing, and ``ol wanted`` lists
    them all for review. Every link carries its own text, so a link with none
    is warned about, and is an error when its page does not exist, since the
    build would have no title to write. A missing label close to one that
    exists is a broken link.

    Args:
        rep: The page's report.
        body: The page's Markdown.
        path: The page's file.
        workspace: The language repository's root.
        offset: Lines above ``body`` in the file.
    """
    if not workspace:
        return
    docname = page_name(path, workspace)
    index = labels.label_index(workspace)
    own = {label for label, names in index.items() if docname in names}
    existing = labels.targets(workspace)
    for line, text, page in page_links(body, docname, offset):
        known = [label for label, names in index.items() if page in names]
        if known or (workspace / f"{page}.md").is_file():
            label = known[0] if known else first_label(page, workspace)
            rep.error(
                f"line {line}: a link by path to {page}: link a page by its label, "
                f"[{text or '...'}](#{label}), which stays when the page moves",
                code="OL-L4",
            )
        else:
            rep.error(
                f"line {line}: a link by path to {page}, which does not exist: link "
                f"a page not written yet by the label it will have, "
                f"[{text or '...'}](#{first_label(page, workspace)})",
                code="OL-L5",
            )
    for line_no, line in unfenced_lines(body, offset):
        for m in labels.LABEL_LINK.finditer(line):
            text, label = m[1], m[2]
            if label in existing:
                if not text.strip():
                    rep.warn(
                        f"line {line_no}: the link to {label} has no text: give "
                        "every link its own words, as in [the dative](#...)",
                        rule="OL-W17",
                    )
                continue
            if label in own or not labels.is_page_label(label, workspace):
                continue
            near = labels.near_label(label, existing)
            if near:
                rep.error(
                    f"line {line_no}: broken link to {label}, did you mean {near}?",
                    code="OL-L6",
                )
            elif not text.strip():
                rep.error(
                    f"line {line_no}: the link to {label}, a page not written yet, "
                    "has no text: give it its own words, which show as plain text "
                    "until the page exists",
                    rule="OL-W17",
                )
            else:
                rep.info(
                    f"line {line_no}: wanted page {label}: no page has this label yet",
                    rule="OL-W3",
                )


TARGET_TITLE = "target-title"


def check_target_title(rep: Report, fm: dict | None, spec: dict):
    """The title in the other language, drawn under the H1 as its subtitle.

    It is in the language taught under an English H1, and in English under an
    H1 that opens on a word in the language taught, such as ``# *sein* & *haben*``.

    Args:
        rep: The page's report.
        fm: The page's front matter.
        spec: The category's entry in ``specs.yml``.
    """
    value = (fm or {}).get(TARGET_TITLE)
    if value is None:
        if spec.get("require_target_title"):
            rep.warn(
                f"no '{TARGET_TITLE}:' in the front matter: name the goal in the "
                "language taught, as in 'target-title: Sich vorstellen', and the "
                "build draws it under the title",
                rule="OL-W7",
                line=rep.anchor("title"),
            )
        return
    if not isinstance(value, str) or not value.strip() or "\n" in value.strip():
        rep.error(
            f"front matter '{TARGET_TITLE}:' is one line of text, the title in "
            "the other language",
            code="OL-F7",
        )
    elif "\u2014" in value:
        rep.error(
            f"front matter '{TARGET_TITLE}:' has an em dash",
            rule="OL-W26",
            line=rep.anchor(f"front-matter:{TARGET_TITLE}"),
        )


def check_common(rep: Report, body: str, offset: int = 0):
    """Convention checks shared by articles and indexes.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.
    """

    def at(pattern: str, flags=0) -> int | None:
        """The file line of the first match of ``pattern`` in the body, or None."""
        m = re.search(pattern, body, flags)
        return body.count("\n", 0, m.start()) + offset + 1 if m else None

    if line := at(r"\{practice\}"):
        rep.error(
            "contains a {practice} block: ChatGPT practice sections are banned "
            "(keep learners on our platforms)",
            code="OL-S74",
            line=line,
        )
    if line := at("<!--"):
        rep.error(
            "contains an HTML comment: comments leak into the built HTML",
            code="OL-S75",
            line=line,
        )
    if line := at(r"content agents?", re.I):
        rep.error(
            "mentions 'content agents': tooling wording is never reader-facing",
            code="OL-S76",
            line=line,
        )
    if line := at(r"\ba\d-outline\.yml", re.I):
        rep.error(
            "references a private planning file (outline yml) in user-facing content",
            code="OL-S77",
            line=line,
        )
    if line := at(r"(:::|```)\{seealso\}"):
        rep.error(
            "uses a seealso block: use a Prerequisites admonition (true dependency) "
            "or Related articles (everything else)",
            code="OL-S78",
            line=line,
        )
    if line := at(r"\{\{"):
        rep.error("unfilled {{PLACEHOLDER}} left in file", code="OL-S79", line=line)
    if line := at(r"\b(TODO|FIXME)\b"):
        rep.error(
            "contains a TODO or FIXME note: notes for authors leak into the built HTML",
            code="OL-S80",
            line=line,
        )
    for i, line in enumerate(body.splitlines(), offset + 1):
        # Sphinx generates prev/next navigation from the toctree and the theme
        # renders it in the page footer. Hand-written neighbour links duplicate
        # it and go stale whenever the curriculum order changes.
        if re.match(r"^\s*[-*]\s*\**(next|previous|prev)\b[^:\n]{0,20}:", line, re.I):
            rep.error(
                f"manual navigation link on line {i} - never hand-write "
                "'Previous'/'Next' links; Sphinx generates prev/next from the "
                "toctree automatically. Related articles is for non-adjacent "
                "links only",
                rule="OL-W32",
            )
            break
    for i, line in enumerate(body.splitlines(), offset + 1):
        if "\u2014" in line:
            # Frozen store titles inside audio-examples options may carry em
            # dashes (published track titles are never retitled); prose may not.
            if re.match(r"^:title(-en)?:", line.strip()):
                continue
            rep.error(
                f"em dash on line {i}: never use em dashes; restructure the sentence",
                rule="OL-W26",
            )
            break
    check_clause_commas(rep, body, offset)


# Stock openers. Any of these becomes "the phrase every article starts with",
# which is the failure mode regardless of whether it says "you" (OL-W27).
_STOCK_OPENER = re.compile(
    r"^\s*(after this (page|article)|by the end of th|in this (page|article)"
    r"|(this (page|article) )?(will )?teach(es)? you|learn how to|get started with"
    r"|welcome to|this (page|article) (shows|gives|helps) you)",
    re.I,
)


def check_direct_address(rep: Report, body: str, offset: int = 0):
    """OL-W27: body prose does not talk about the course or the page.

    Only the LEAD paragraph is checked here, for a stock opener ("After this
    page ...", "Learn how to ..."), and headings in the standard's checks.
    Generic and instructional "you" is allowed anywhere, so the rest of the
    body is left to the review rubric.
    """
    text, first = lead_paragraph(body, offset)
    if not text:
        return
    if _STOCK_OPENER.match(text):
        rep.error(
            f"lead paragraph uses a stock opener ('{text[:40]}...') - open on the "
            "content itself: the situation, the pattern, or the key word. Swapping "
            "one formula for another is the same problem",
            rule="OL-W27",
            line=first,
        )


def lead_paragraph(body: str, offset: int = 0) -> tuple[str, int | None]:
    """The first paragraph of plain prose under the H1, and its first line.

    Directive blocks, option lines, tables, quotes and list items are skipped.

    Args:
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.

    Returns:
        The paragraph's lines joined by spaces, and its first file line, or
        ``("", None)`` when there is no H1 or no prose under it.
    """
    m = re.search(r"^# ([^\n]+)\n+", body, re.M)
    if not m:
        return "", None
    lead, depth, first = [], 0, None
    above = body.count("\n", 0, m.end())
    for number, line in enumerate(body[m.end() :].splitlines(), above + offset + 1):
        s = line.strip()
        if s.startswith("#"):
            break
        if s.startswith(":::"):
            depth += -1 if (depth and re.fullmatch(r":{3,}", s)) else 1
            continue
        if depth or s.startswith((":", "|", ">", "-", "*")):
            continue
        if not s:
            if lead:
                break
            continue
        lead.append(s)
        first = first or number
    return " ".join(lead), first


EXTERNAL_SECTION = re.compile(
    r"^## (References|Additional reading|Further reading|See also)\s*$", re.M | re.I
)
CATEGORY_PREFIX = re.compile(rf"({'|'.join(PAGE_TYPES)})\s*[:\u2013-]", re.I)
NUMBERED_HEADING = re.compile(r"\d+[.)]\s")
PREREQUISITES = re.compile(r"^:::\{admonition\} Prerequisites\n(.*?)^:::", re.M | re.S)


def check_article_headings(rep: Report, body: str, offset: int = 0):
    """Titles and sections carry no navigation the path or the build provides."""
    h1s = headings(body, 1)
    if h1s and re.search(r"\b[ABC][12]\b", h1s[0]):
        rep.error(
            f"title '{h1s[0]}' contains the CEFR level: the article's path carries it",
            code="OL-S9",
        )
    if h1s and CATEGORY_PREFIX.match(h1s[0]):
        rep.error(
            f"title '{h1s[0]}' has a category prefix: the article's path carries it",
            code="OL-S10",
        )
    if m := EXTERNAL_SECTION.search(body):
        rep.error(
            f"'{m.group(1)}' section in an article: links to other articles go "
            "under Related articles, and external reading belongs in the level index",
            code="OL-S46",
            line=body.count("\n", 0, m.start()) + offset + 1,
        )
    for number, line in enumerate(body.splitlines(), offset + 1):
        h = line.lstrip("#").strip()
        if line.startswith(("## ", "### ")) and NUMBERED_HEADING.match(h):
            rep.error(
                f"numbered heading '{h}': never number sections by hand",
                rule="OL-W32",
                line=number,
            )
            break


def check_prerequisites(rep: Report, body: str, offset: int = 0):
    """A Prerequisites admonition names only the article's true dependencies."""
    limit = SPECS["common"]["max_prerequisites"]
    for m in PREREQUISITES.finditer(body):
        count = m.group(1).count("](")
        if count > limit:
            rep.error(
                f"{count} prerequisites (maximum {limit}): list only what the "
                "article cannot be read without",
                code="OL-S39",
                line=body.count("\n", 0, m.start()) + offset + 1,
            )


def with_closing_sections(spec: dict, headings: tuple[str, ...]) -> dict:
    """``spec`` with optional sections added before Related articles.

    A section declared in ``open-language.yml`` may name the sections its pages
    close with (``closing_sections``), such as the catalogue questions under a
    citizenship test page.
    """
    parts = list(spec["sections"])
    at = next(
        (
            i
            for i, part in enumerate(parts)
            if part.get("heading") == "Related articles"
        ),
        len(parts),
    )
    extra = [{"heading": h, "count": [0, 1]} for h in headings]
    return {**spec, "sections": [*parts[:at], *extra, *parts[at:]]}


def toctree_entries(body: str) -> list[str] | None:
    """The entries of every toctree in ``body``, in order, or None without one.

    A topics group index lists its packs in one toctree and its Situation
    pages in a second, and Sphinx reads them all.
    """
    trees = re.findall(r"```\{toctree\}\s*\n(.*?)```", body, re.S)
    if not trees:
        return None
    return [
        line.strip()
        for tree in trees
        for line in tree.splitlines()
        if line.strip() and not line.strip().startswith(":")
    ]


def related_links(
    body: str, path: Path, workspace: Path | None, offset: int = 0
) -> list[tuple[str, Path]]:
    """Each page a page lists under Related articles, as written and as a file.

    Args:
        body: The page's Markdown, without its front matter.
        path: The page's file.
        workspace: The language repository's root.
        offset: Lines above ``body`` in the file.

    Returns:
        Each label with the file of the page that has it.
    """
    if not workspace:
        return []
    index = labels.label_index(workspace)
    links = []
    for _line, label in related.directive_entries(body, offset):
        for name in index.get(label, [])[:1]:
            links.append((label, workspace / f"{name}.md"))
    return links


def check_related_sources(
    rep: Report,
    body: str,
    fm: dict | None,
    path: Path,
    workspace: Path | None,
    offset: int = 0,
):
    """Related articles are listed by label in the directive, never in front matter.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        fm: The page's front matter.
        path: The page's file.
        workspace: The language repository's root.
        offset: Lines above ``body`` in the file.
    """
    index = labels.label_index(workspace) if workspace else None
    related.check_entries(rep, fm, body, page_name(path, workspace), index, offset)


def subcategory(path: Path, workspace: Path | None) -> tuple[str, ...] | None:
    """The subcategory a page sits in, or None in a flat category directory.

    A subcategory is a directory below a category, such as a1/grammar/articles/.
    """
    parts = page_path(path, workspace) if workspace else None
    if parts is None or len(parts) < 4 or parts[1] not in CATEGORIES:
        return None
    return parts[:3]


def check_related_neighbours(
    rep: Report, links: list[tuple[str, Path]], path: Path, workspace: Path | None
):
    """Related articles in a flat category directory skips toctree neighbours.

    The theme already renders previous and next links from the toctree, so a
    neighbour under Related articles repeats them. Only the category index in
    the article's own directory is read. Inside a subcategory the neighbours
    fall under check_related_subcategory.
    """
    index = path.parent / "index.md"
    if not index.exists() or subcategory(path, workspace):
        return
    entries = toctree_entries(index.read_text(encoding="utf-8")) or []
    if path.stem not in entries:
        return
    i = entries.index(path.stem)
    neighbours = {
        (path.parent / f"{entries[j]}.md").resolve()
        for j in (i - 1, i + 1)
        if 0 <= j < len(entries)
    }
    for link, target in links:
        if target.resolve() in neighbours:
            rep.error(
                f"Related articles links {link}, next to this article in the "
                "toctree: the build already links it as previous or next",
                rule="OL-W32",
                line=rep.anchor("heading:Related articles"),
            )


def check_related_subcategory(
    rep: Report, links: list[tuple[str, Path]], path: Path, workspace: Path | None
):
    """Related articles never links another article of the same subcategory.

    The directory already says they belong together, and the subcategory's
    index links them all. The index itself is not an article.
    """
    own = subcategory(path, workspace)
    if own is None:
        return
    for link, target in links:
        if target.stem != "index" and subcategory(target, workspace) == own:
            rep.error(
                f"Related articles links {link}, an article in the same "
                "subcategory: its index already links it",
                code="OL-L10",
            )


_EXAMPLES_DIV = re.compile(r"^:::\{ol-examples\}\s*$")
_ROLE = re.compile(r"\{([a-z-]+)\}`[^`]+`")


def find_example_blocks(body: str, offset: int = 0):
    """Yield (line number, [lines]) per ``:::{ol-examples}`` box.

    ``offset`` is the number of lines above ``body`` in the file.
    """
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        if not _EXAMPLES_DIV.match(lines[i].strip()):
            i += 1
            continue
        start = i
        i += 1
        block: list[str] = []
        while i < len(lines) and lines[i].strip() != ":::":
            block.append(lines[i])
            i += 1
        yield start + 1 + offset, block
        i += 1


def check_example_blocks(rep: Report, body: str, offset: int = 0):
    """Size and marking limits for inline example blocks.

    A block is one passage in the marking scheme: the reader has to hold every
    marked role in it at once, so the limits count distinct roles, not marks.
    """
    limits = SPECS["common"]
    for line_no, block in find_example_blocks(body, offset):
        where = f"examples block (line {line_no})"
        box = check_box(rep, where, block)
        pairs = sum(1 for ln in block if ln.startswith(": "))
        if pairs > limits["max_examples_per_block"]:
            rep.error(
                f"{where}: {pairs} examples (maximum "
                f"{limits['max_examples_per_block']}; aim for 3 and move the rest "
                "to the audio track)",
                code="OL-C36",
            )
        roles = set()
        sentences = set()
        for ln in block:
            if not ln.strip() or ln.startswith(":"):
                continue
            named = BlockReader.NAMED_LINE.fullmatch(ln.strip())
            said = named.group(2) if box.mode == "dialogue" and named else None
            spoken = BlockReader.spoken(said or ln)
            if spoken in sentences:
                rep.error(
                    f"{where}: gives the sentence {spoken[:50]!r} twice", code="OL-C37"
                )
            sentences.add(spoken)
            in_line = set(_ROLE.findall(ln))
            roles |= in_line
            if len(in_line) > limits["max_roles_per_sentence"]:
                rep.error(
                    f"{where}: {len(in_line)} different marks in one sentence "
                    f"(maximum {limits['max_roles_per_sentence']}): {ln.strip()[:50]!r}",
                    code="OL-C38",
                )
        if len(roles) > limits["max_roles_per_block"]:
            rep.error(
                f"{where}: {len(roles)} different marks in one block (maximum "
                f"{limits['max_roles_per_block']})",
                code="OL-C39",
            )


def check_box(rep: Report, where: str, block: list[str]) -> Box:
    """An examples box names who says it and, in a dialogue, is one short exchange.

    A box in the default mode names its one presenter by slug. A ``dialogue``
    box names its two, and has 2 to 4 lines, each opening with the slug of a
    presenter it names (``Box``).

    Args:
        rep: The page's report.
        where: The box, for the message.
        block: The lines inside the box.

    Returns:
        The box as read.
    """
    options, start = BlockReader().options(block)
    box = Box.read(options, block[start:])
    for problem in box.problems:
        rep.error(f"{where}: {problem}", code="OL-C40")
    return box


def prose_lines(body: str, offset: int = 0):
    """Yield (line number, text) for running prose.

    Skips what is not the author's own English: example and audio blocks
    (target language and its glosses), code fences, tables, headings and
    directive option lines.
    """
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s == ":::{audio-examples}" or _EXAMPLES_DIV.match(s):
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                i += 1
        elif s.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                i += 1
        elif s and not s.startswith(("#", "|", ":")):
            yield i + 1 + offset, lines[i]
        i += 1


_AI_VOCABULARY = re.compile(
    r"\b(" + "|".join(SPECS["common"]["ai_vocabulary"]) + r")\b", re.I
)


def check_ai_vocabulary(rep: Report, body: str, offset: int = 0):
    """Stock machine-writing vocabulary in prose is an error.

    The list holds only words with no honest use in a grammar explanation.
    Words that also gloss German ("in order to" for um ... zu, "not only" for
    nicht nur) are left to the review rubric, which can read the context.
    """
    for line_no, line in prose_lines(body, offset):
        m = _AI_VOCABULARY.search(line)
        if m:
            rep.error(
                f"stock phrase '{m.group(1)}' on line {line_no}: say it plainly",
                rule="OL-W23",
            )


_DISCLOSURE = re.compile(
    r"\b(AI|text-to-speech|TTS|synthetic|computer-generated|machine-generated)"
    r"[- ](voices?|speech|audio|recordings?|presenters?|speakers?)\b"
    r"|\b(fictional|invented|made-up) (presenters?|characters?|people|speakers?)\b",
    re.I,
)


def check_disclosures(rep: Report, body: str, offset: int = 0):
    """No line of the page discloses how its audio or cast was made (OL-W31).

    The app says so. A page that does repeats it on every page and goes stale
    when the production changes.
    """
    for line_no, line in prose_lines(body, offset):
        if m := _DISCLOSURE.search(line):
            rep.error(
                f"line {line_no}: '{m.group(0)}' is a disclosure line: the app "
                "tells the reader how its voices and presenters are made",
                rule="OL-W31",
            )


def headings(body: str, level: int = 2):
    prefix = "#" * level + " "
    return [
        line[len(prefix) :].strip()
        for line in body.splitlines()
        if line.startswith(prefix)
    ]


def validate_article(path: Path, ctype: str, workspace: Path | None) -> Report:
    rep = Report(path, workspace)
    spec = SPECS["types"].get(ctype)
    if spec is None:
        rep.error(f"unknown content type: {ctype}", code="OL-S83")
        return rep
    common = SPECS["common"]
    text = read_page(path)
    if text.startswith("﻿"):
        rep.warn("file starts with a BOM (\\ufeff): remove it", code="OL-S81")
    fm, body = split_frontmatter(text)

    if len(body.strip()) < STUB_BODY_BYTES:
        rep.info("STUB: not yet authored (skipping template checks)", code="OL-S82")
        for block in read_blocks(rep, path, text, workspace) or []:
            check_refusals(rep, block)
        # even stubs must not leak notes into the built HTML
        if "<!--" in body:
            rep.error(
                "stub contains an HTML comment: comments leak into the built HTML",
                code="OL-S75",
            )
        return rep

    # frontmatter
    if fm is None:
        rep.error("missing YAML frontmatter (--- block)", code="OL-F1")
    elif "__parse_error__" in fm:
        rep.error(f"frontmatter does not parse: {fm['__parse_error__']}", code="OL-F2")
    else:
        if "html_meta" in fm:
            rep.error(
                "top-level 'html_meta' is deprecated: nest it under 'myst:'",
                code="OL-F3",
            )
        hm = (fm.get("myst") or {}).get("html_meta") or fm.get("html_meta") or {}
        desc = hm.get("description", "")
        if not desc:
            rep.error("html_meta.description missing/empty", code="OL-F4")
        if not hm.get("keywords"):
            rep.error("html_meta.keywords missing/empty", code="OL-F6")
        check_target_title(rep, fm, spec)

    offset = text.count("\n", 0, len(text) - len(body))
    check_common(rep, body, offset)
    check_components(rep, body, Page("article", path, workspace, ctype), offset)

    # H1: exactly one, no blockquote subtitle beneath it, followed by prose
    # except on a pack, which goes straight to its first section
    h1s = headings(body, 1)
    if len(h1s) != 1:
        rep.error(f"expected exactly one H1, found {len(h1s)}", code="OL-S11")
    if re.search(r"^# [^\n]+\n+> ", body, re.M):
        rep.error(
            "blockquote subtitle under the H1: subtitles were removed; "
            "English titles are self-explanatory",
            code="OL-S12",
        )
    if not spec.get("no_lead") and re.search(r"^# [^\n]+\n+#{1,6} ", body, re.M):
        rep.error(
            "H1 is immediately followed by a heading with no intro paragraph: "
            "add at least one sentence of plain prose under the title before any subheading",
            code="OL-S13",
        )

    check_article_headings(rep, body, offset)
    check_prerequisites(rep, body, offset)
    track_tags = tags.load_tags(workspace)
    tags.check_file(rep, track_tags)
    tags.check_article_tags(rep, fm if isinstance(fm, dict) else None, track_tags)
    own = page_path(path, workspace) if workspace else None
    skills.check_article_skills(
        rep,
        fm if isinstance(fm, dict) else None,
        workspace,
        sections.level_of(own, workspace),
        required=sections.section_of(own, workspace) is None,
    )
    fm_dict = fm if isinstance(fm, dict) else None
    links = related_links(body, path, workspace, offset)
    check_related_neighbours(rep, links, path, workspace)
    check_related_subcategory(rep, links, path, workspace)
    check_related_sources(rep, body, fm_dict, path, workspace, offset)
    check_direct_address(rep, body, offset)
    check_example_blocks(rep, body, offset)
    check_ai_vocabulary(rep, body, offset)
    check_disclosures(rep, body, offset)
    phrasing.check_matters_and_counts(rep, body, offset)
    phrasing.check_lead_template(
        rep, *lead_paragraph(body, offset), language_config(workspace).get("language")
    )

    parts = page_path(path, workspace) if workspace else None
    section = sections.section_of(parts, workspace)
    closing = sections.closing_sections(workspace, section)
    if closing and ctype == sections.CATEGORY:
        spec = with_closing_sections(spec, closing)
    level = sections.level_of(parts, workspace) or (parts[0] if parts else None)
    config = language_config(workspace)
    found = standard.check_article(
        rep,
        body,
        fm,
        ctype,
        spec,
        {
            "language": config.get("language"),
            "translation_headers": config.get("translation_headers") or [],
            "level": level,
            "workspace": workspace,
            "offset": offset,
            "path": path,
        },
    )
    if ctype == situations.PAGE_TYPE:
        situations.check_how_to_front_matter(rep, fm, path, workspace)
    elif ctype == situations.HOME:
        situations.check_unmarked_situation(rep, body, offset)

    # standardized example format
    n_divs = len(re.findall(r"^:::\{ol-examples\}", body, re.M))
    if spec.get("require_examples_div") and n_divs == 0:
        rep.error(
            "no ':::{ol-examples}' box: example pairs must use the "
            "standardized definition-list format",
            code="OL-C41",
        )
    # legacy bullet example pairs (native line + italic translation line)
    if re.search(r"^- [^\n]*\n  \*[^\n]*\*\s*$", body, re.M):
        rep.warn(
            "bullet-style example pairs found: convert to the ol-examples "
            "definition-list format",
            code="OL-C42",
        )

    if spec.get("require_summary_admonitions"):
        standard.check_summary(rep, found)
    if (
        spec.get("require_common_mistakes")
        and "admonition} Common mistakes" not in body
    ):
        rep.error(
            "Summary lacks ':::{admonition} Common mistakes' block", code="OL-S49"
        )

    if "pack_words" in spec:
        packs.check_size(rep, standard.word_table_words(found, spec), spec, path)

    # english filename rule
    if spec.get("english_filename") and re.search(r"[äöüß]", path.stem):
        rep.error("filename must be English kebab-case (found umlaut/ß)", code="OL-S86")
    if (
        spec.get("numbered_filename")
        and not section
        and not re.search(r"-\d+$", path.stem)
    ):
        rep.error(
            f"filename '{path.stem}' needs a running number (at-the-beach-1): "
            "the next article on the same theme continues it",
            code="OL-S87",
        )

    # audio-examples blocks
    blocks = read_blocks(rep, path, text, workspace)
    if blocks is not None:
        if len(blocks) < spec.get("min_audio_examples", 0):
            rep.error(
                f"needs >= {spec['min_audio_examples']} audio-examples block(s), "
                f"found {len(blocks)} (every article carries its track)",
                code="OL-A9",
            )
        for block in blocks:
            check_audio_block(rep, block, ctype)
            tags.check_block_tags(rep, block, track_tags)
            if section:
                check_section_track(rep, block, section)
        if ctype == situations.PAGE_TYPE:
            situations.check_situation_tracks(rep, len(blocks))
        learner_text.LearnerText.check_line_length(
            rep, level, blocks, find_example_blocks(body, offset)
        )
        learner_text.LearnerText.check_coverage(rep, level, blocks, body)

    if common.get("check_doc_links"):
        check_doc_links(rep, body, path, workspace, offset)
    check_label(rep, body, path, workspace, offset)
    check_spacing(rep, body, offset, language_config(workspace).get("language_code"))

    return rep


def check_section_track(rep: Report, block: Block, section: str):
    """A section page's track is addressed ``<section>/topics/<name>``.

    Args:
        rep: The page's report.
        block: One of the page's audio-examples blocks.
        section: The section the page belongs to.
    """
    if block.address is None:
        return
    if block.level != section or block.category != sections.CATEGORY:
        name = block.page.rsplit("/", 1)[-1]
        rep.warn(
            f"audio-examples (line {block.line}): :track: {block.address} is not "
            f"a track of the {section} section: a section page's track is "
            f"{section}/{sections.CATEGORY}/<name>, such as "
            f"{sections.track_address(section, name)}",
            code="OL-A22",
        )


def validate_index(path: Path, ctype: str | None, workspace: Path | None) -> Report:
    rep = Report(path, workspace)
    text = read_page(path)
    fm, body = split_frontmatter(text)
    offset = text.count("\n", 0, len(text) - len(body))
    check_common(rep, body, offset)
    check_components(rep, body, Page("index", path, workspace), offset)
    standard.check_index_sidebar(rep, fm)

    # title rules: no CEFR level in category/subcategory index titles
    h1s = headings(body, 1)
    is_level_index = (
        workspace is not None
        and path.resolve().parent.parent == workspace.resolve()
        and path.parent.name not in sections.declared(workspace)
    )
    if h1s and not is_level_index and re.match(r"^[ABC][12]\b", h1s[0]):
        rep.error(
            f"index title '{h1s[0]}' contains the CEFR level: use the bare "
            "section name (e.g. 'Grammar')",
            code="OL-I39",
        )

    # References/Additional reading placement
    if not is_level_index and re.search(
        r"^## (References|Additional reading)", body, re.M
    ):
        rep.error(
            "external-links section belongs in the LEVEL index "
            "(<level>/index.md, '## Additional reading'), not here",
            code="OL-I1",
        )

    entries = toctree_entries(body)
    if entries is None:
        rep.error("no toctree found", code="OL-I2")
        return rep
    if is_level_index:
        standard.check_level_index(rep, body, path.parent.name, offset, fm)
    else:
        standard.check_category_index(
            rep,
            body,
            offset,
            section=workspace is not None
            and path.resolve().parent.parent == workspace.resolve()
            and path.parent.name in sections.declared(workspace),
        )
    if not entries:
        rep.error("toctree is empty", code="OL-I3")
    directory = path.parent
    for e in entries:
        if not (
            (directory / f"{e}.md").exists()
            or (directory / e).with_suffix(".md").exists()
        ):
            rep.error(f"toctree entry does not resolve: {e}", code="OL-I4")
    listed = set(entries)
    for f in sorted(directory.glob("*.md")):
        if f.name != "index.md" and f.stem not in listed:
            rep.warn(f"article not in toctree (orphan): {f.name}", code="OL-I5")
    for d in sorted(p for p in directory.iterdir() if p.is_dir()):
        if (d / "index.md").exists() and f"{d.name}/index" not in listed:
            rep.warn(f"subcategory not in toctree: {d.name}/index", code="OL-I6")
    if ctype and SPECS["types"].get(ctype, {}).get("ordered"):
        rep.info(
            "ordered category: toctree order IS the learning sequence: review deliberately",
            code="OL-I7",
        )
    if SPECS["common"].get("check_doc_links"):
        check_doc_links(rep, body, path, workspace, offset)
    check_label(rep, body, path, workspace, offset)
    return rep


def validate_introduction(path: Path, workspace: Path) -> Report:
    """Hold the top-level index.md to the Introduction page's structure."""
    rep = Report(path, workspace)
    text = read_page(path)
    fm, body = split_frontmatter(text)
    offset = text.count("\n", 0, len(text) - len(body))
    check_common(rep, body, offset)
    standard.check_index_sidebar(rep, fm)
    limits = SPECS["introduction_page"]
    check_components(
        rep,
        body,
        Page("introduction", path, workspace),
        offset,
        {
            "Levels": limits["level_card_max_words"],
            "Categories": limits["category_card_max_words"],
        },
    )
    standard.check_introduction(rep, body, workspace, offset)
    return rep


def validate_glossary_page(path: Path, workspace: Path) -> Report:
    """Hold the Glossary page to the glossary's rules."""
    rep = Report(path, workspace)
    text = read_page(path)
    _fm, body = split_frontmatter(text)
    offset = text.count("\n", 0, len(text) - len(body))
    check_common(rep, body, offset)
    check_components(rep, body, Page("glossary", path, workspace), offset)
    check_glossary_page(rep, body, workspace, offset)
    return rep


def validate_standard_page(path: Path, workspace: Path, kind: str) -> Report:
    """Hold the How to use and Contributing pages to the components they may use."""
    rep = Report(path, workspace)
    text = read_page(path)
    _fm, body = split_frontmatter(text)
    offset = text.count("\n", 0, len(text) - len(body))
    check_components(rep, body, Page(kind, path, workspace), offset)
    return rep


def validate_file(
    path: Path,
    workspace: Path | None = None,
    ctype: str | None = None,
    more=None,
) -> Report:
    """Validate one article or index file and return its report.

    The bends the page declares are applied last: see :func:`apply_bends`.

    Args:
        path: The page's file.
        workspace: The language repository's root, found from ``path`` if None.
        ctype: The page's category, read from its path if None.
        more: A function given the report to add findings that need more than
            the page, before the bends are applied.
    """
    ws, _level, category = infer_context(path, workspace)
    rep = check_file(path, ws, ctype or category)
    if more is not None:
        more(rep)
    apply_bends(rep, rep.source, ws)
    return rep


def check_file(path: Path, ws: Path | None, ctype: str | None) -> Report:
    """Every check the page's kind is held to, and the ones every page is."""
    rep = check_kind(path, ws, ctype)
    check_on_page(rep, path, ws, ctype)
    return rep


def check_on_page(rep: Report, path: Path, ws: Path | None, ctype: str | None):
    """What the page's front matter and boxes promise is on the page.

    A stub is not checked: it is not written yet.
    """
    text = read_page(path)
    fm, body = split_frontmatter(text)
    if len(body.strip()) < STUB_BODY_BYTES:
        return
    fm = fm if isinstance(fm, dict) and "__parse_error__" not in fm else None
    offset = text.count("\n", 0, len(text) - len(body))
    on_page.check_description(rep, fm, SPECS["common"]["description_max_chars"])
    on_page.check_keywords(rep, fm, body, path, ctype)
    try:
        blocks = BlockReader().find(page_name(path, ws), text)
    except BlockFormatError:
        return
    on_page.check_box_lines(rep, body, blocks, offset)


def check_kind(path: Path, ws: Path | None, ctype: str | None) -> Report:
    """Every check the page's kind is held to."""
    parts = page_path(path, ws) if ws else None
    if parts == ("index",):
        return validate_introduction(path, ws)
    if parts == ("glossary",):
        return validate_glossary_page(path, ws)
    if parts in (("how_to_use",), ("contributing",)):
        return validate_standard_page(path, ws, parts[0])
    if path.name == "index.md":
        return validate_index(path, ctype, ws)
    if ctype is None:
        rep = Report(path, ws)
        if parts and len(parts) > 2 and parts[1] in RETIRED_CATEGORIES:
            rep.error(
                f"{parts[0]}/{parts[1]}/ is no longer a category: "
                f"{RETIRED_CATEGORIES[parts[1]]}",
                code="OL-S84",
            )
        elif parts and len(parts) > 2:
            rep.error(
                f"{parts[0]}/{parts[1]}/ is not a category: move the article into "
                f"one of {', '.join(f'{c}/' for c in CATEGORIES)}",
                code="OL-S84",
            )
        else:
            rep.error("cannot infer content type from path; pass --type", code="OL-S85")
        return rep
    return validate_article(path, ctype, ws)


def known_code(code: str, workspace: Path | None) -> bool:
    """Whether ``code`` is a check's code or a writing rule's ID."""
    return code in codes.CODES or code in rules.known(workspace)


def apply_bends(rep: Report, text: str, workspace: Path | None):
    """Drop the findings each bend covers, and list every bend.

    A bend is ``<!-- OL-S1 bent: reason -->``, naming a check's code or a
    writing rule. On a line of its own directly above a line of text it covers
    that line, anywhere else the whole page (``rules.bends``). Bending a global
    rule also bends the language rules that narrow it. Each bend is listed as
    information, so it shows in the output whether or not it hid a finding, and one
    that hides nothing is a stale bend, warned about. A bend of a code nothing
    defines, or with no reason, is an error. The bends' own findings are never
    bent.

    Args:
        rep: The page's report.
        text: The page's source.
        workspace: The language repository's root.
    """
    declared = rules.bends(text)
    if not declared:
        return
    valid = []
    for bend in declared:
        if not known_code(bend.code, workspace):
            rep.error(
                f"line {bend.line}: bends {bend.code}, which is no check's code and "
                "no writing rule: see ol validate --list-codes",
                code="OL-B1",
            )
        elif not bend.reason:
            rep.error(
                f"line {bend.line}: the bend of {bend.code} gives no reason",
                code="OL-B2",
            )
        else:
            valid.append(bend)
    used: set[int] = set()
    kept = []
    for finding in rep.findings:
        covering = [
            i
            for i, bend in enumerate(valid)
            if not finding.code.startswith("OL-B")
            and rules.covers(bend.code, finding.code, workspace)
            and bend.target in (None, finding.line)
        ]
        used.update(covering)
        if not covering:
            kept.append(finding)
    rep.findings = kept
    for i, bend in enumerate(valid):
        scope = f" on line {bend.target}" if bend.target else ""
        rep.info(
            f"line {bend.line}: {bend.code} {BENT}{scope}: {bend.reason}", code="OL-B3"
        )
        if i not in used:
            where = f"line {bend.target}" if bend.target else "this page"
            rep.warn(
                f"line {bend.line}: the bend of {bend.code} hides no finding on "
                f"{where}: remove it, or put it on the line directly above the "
                "line it bends",
                code="OL-B4",
            )


BENT = "bent"


def page_bends(rep: Report) -> list[str]:
    """The bends listed in a report, as printed."""
    return [f.text for f in rep.findings if f.code == "OL-B3"]


def report_status(rep: Report) -> str:
    """OK, STUB or FAIL, as printed in the summary line."""
    if rep.failed:
        return "FAIL"
    return "STUB" if any(f.code == "OL-S82" for f in rep.findings) else "OK"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="language workspace root (contains open-language.yml)",
    )
    ap.add_argument(
        "--type",
        choices=PAGE_TYPES,
        default=None,
        help="override content type inferred from path",
    )
    args = ap.parse_args(argv)

    any_error = False
    for path in args.files:
        if not path.exists():
            print(f"ERROR {path}: file not found")
            any_error = True
            continue
        rep = validate_file(path, args.workspace, args.type)
        status = report_status(rep)
        print(f"[{status}] {path}")
        for lvl, msg in rep.items:
            print(f"    {lvl}: {msg}")
        any_error |= rep.failed
    return 1 if any_error else 0


if __name__ == "__main__":
    sys.exit(main())
