#!/usr/bin/env python3
"""Validate Open Language docs articles / indexes against the authoring templates.

Usage:
    ol validate [--workspace /path/to/<language>] [--type TYPE] FILE [FILE...]

- FILE paths must live under <workspace>/<level>/<category>/... ; the
  content type is inferred from the path (how-to/situations/grammar/
  writing/vocabulary/topics) unless --type is given.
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
- Prose is checked for stock machine-writing vocabulary (specs.yml
  ai_vocabulary). Example blocks, tables and code are not prose.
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

Exit code: 1 if any ERROR, else 0. Dependency: PyYAML.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

from ol.authoring import (
    labels,
    packs,
    related,
    rules,
    situations,
    skills,
    standard,
    tags,
)
from ol.authoring.components import Page, check_components, unfenced_lines
from ol.authoring.glossary import check_terminology
from ol.authoring.specs_data import SPECS
from ol.authoring.wanted import page_links
from ol.blocks import Block, BlockFormatError, BlockReader, Box, Refusal
from ol.levels import LEVELS
from ol.workspace import find_workspace, page_path

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

CATEGORIES = ("how-to", "situations", "grammar", "writing", "vocabulary", "topics")
STUB_BODY_BYTES = SPECS["common"]["stub_body_bytes"]


class Report:
    """The findings on one page.

    A finding that enforces a writing rule names it with ``rule=``, and the
    message then starts with the rule's ID (``OL-W26: em dash on line 4``).
    An error given ``baseline=False`` fails its page even when the page is
    in the baseline, and sets ``unbaselined``.
    """

    def __init__(self, path: Path, workspace: Path | None = None):
        self.path = path
        self.workspace = workspace
        self.items: list[tuple[str, str]] = []
        self.unbaselined = False

    def error(self, msg, rule: str | None = None, baseline: bool = True):
        self.items.append(("ERROR", rules.cite(rule, msg, self.workspace)))
        if not baseline:
            self.unbaselined = True

    def warn(self, msg, rule: str | None = None):
        self.items.append(("WARN", rules.cite(rule, msg, self.workspace)))

    def info(self, msg, rule: str | None = None):
        self.items.append(("INFO", rules.cite(rule, msg, self.workspace)))

    @property
    def failed(self):
        return any(lvl == "ERROR" for lvl, _ in self.items)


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
    """Infer (workspace, level, category) from <workspace>/<level>/<category>/...

    The workspace, when not given, is the nearest folder above the file that
    holds open-language.yml.
    """
    ws = workspace or find_workspace(path)
    parts = page_path(path, ws) if ws else None
    if parts is None:
        return ws, None, None
    level = parts[0] if len(parts) > 1 else None
    category = parts[1] if len(parts) > 2 else None
    if category is not None and category not in CATEGORIES:
        category = None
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
        rep.error(f"audio-examples: {exc}")
        return None


def check_refusals(rep: Report, block: Block):
    """Report each refusal the block earns on its own, with its code.

    Args:
        rep: The page's report.
        block: The block.
    """
    for code in block.refusals:
        rep.error(
            f"audio-examples (line {block.line}): {code}: {Refusal.DETAILS[code]}"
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
            f"{where}: missing required :title: (native title, spoken in the intro)"
        )
    if not block.title_en:
        rep.warn(f"{where}: no :title-en: (store title falls back to the native title)")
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

    if ctype == "situations":
        situations.check_situation_track(rep, block, where)
        return
    if ctype == "how-to" and block.mode != "examples":
        rep.warn(
            f"{where}: a how-to track is ':mode: examples' with one presenter, "
            f"not {block.mode}: dialogues belong to the scene pages"
        )
    if block.mode in ("passage", "correspondence"):
        if ctype == "writing":
            words = sum(len(example.sentence.split()) for example in block.examples)
            if words < limits["min_model_text_words"]:
                rep.error(
                    f"{where}: model text is {words} words (minimum "
                    f"{limits['min_model_text_words']}): shorter texts make a "
                    "track too short for the stores"
                )
        return
    if block.mode == "dialogue":
        return
    if ctype in packs.PACK_CATEGORIES:
        floor = SPECS["types"][ctype]["min_track_examples"]
        if len(block.examples) < floor:
            rep.warn(
                f"{where}: {len(block.examples)} examples (a pack's track runs "
                f"long, {floor} or more: about six lines a verb)"
            )
        return
    lo, hi = limits["min_audio_examples"], limits["max_audio_examples"]
    if not lo <= len(block.examples) <= hi:
        rep.error(
            f"{where}: {len(block.examples)} examples (a track carries {lo} to "
            f"{hi}; aim for about 20)"
        )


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
        wanted = labels.label_of(page_name(path, workspace))
        rep.error(
            f"the page has no label: put '({wanted})=' on the line above its title, "
            "its path when it is first written, and never change it"
        )
        return
    line, label = found
    if not labels.LABEL.fullmatch(label):
        rep.error(
            f"line {line + offset}: label '{label}' is lower-case letters and digits "
            "joined by hyphens"
        )
    others = [
        name
        for name in labels.label_index(workspace).get(label, [])
        if name != page_name(path, workspace)
    ]
    if others:
        rep.error(
            f"line {line + offset}: label '{label}' is also the label of "
            f"{', '.join(others)}: every page has its own"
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
    for line, text, page in page_links(body, docname, offset):
        known = [label for label, names in index.items() if page in names]
        if known or (workspace / f"{page}.md").is_file():
            label = known[0] if known else labels.label_of(page)
            rep.error(
                f"line {line}: a link by path to {page}: link a page by its label, "
                f"[{text or '...'}](#{label}), which stays when the page moves"
            )
        else:
            rep.error(
                f"line {line}: a link by path to {page}, which does not exist: link "
                f"a page not written yet by the label it will have, "
                f"[{text or '...'}](#{labels.label_of(page)})"
            )
    for line_no, line in unfenced_lines(body, offset):
        for m in labels.LABEL_LINK.finditer(line):
            text, label = m[1], m[2]
            if label in index:
                if not text.strip():
                    rep.warn(
                        f"line {line_no}: the link to {label} has no text: give "
                        "every link its own words, as in [the dative](#...)",
                        rule="OL-W17",
                    )
                continue
            if label in own or not labels.PAGE_LABEL.fullmatch(label):
                continue
            near = labels.near_label(label, index)
            if near:
                rep.error(
                    f"line {line_no}: broken link to {label}, did you mean {near}?"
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
            )
        return
    if not isinstance(value, str) or not value.strip() or "\n" in value.strip():
        rep.error(
            f"front matter '{TARGET_TITLE}:' is one line of text, the title in "
            "the other language"
        )
    elif "\u2014" in value:
        rep.error(f"front matter '{TARGET_TITLE}:' has an em dash", rule="OL-W26")


def check_common(rep: Report, body: str):
    """Convention checks shared by articles and indexes."""
    if "{practice}" in body:
        rep.error(
            "contains a {practice} block: ChatGPT practice sections are banned "
            "(keep learners on our platforms)"
        )
    if "<!--" in body:
        rep.error("contains an HTML comment: comments leak into the built HTML")
    if re.search(r"content agents?", body, re.I):
        rep.error("mentions 'content agents': tooling wording is never reader-facing")
    if re.search(r"\ba\d-outline\.yml", body, re.I):
        rep.error(
            "references a private planning file (outline yml) in user-facing content"
        )
    if ":::{seealso}" in body or "```{seealso}" in body:
        rep.error(
            "uses a seealso block: use a Prerequisites admonition (true dependency) "
            "or Related articles (everything else)"
        )
    if "{{" in body:
        rep.error("unfilled {{PLACEHOLDER}} left in file")
    if re.search(r"\b(TODO|FIXME)\b", body):
        rep.error(
            "contains a TODO or FIXME note: notes for authors leak into the built HTML"
        )
    for i, line in enumerate(body.splitlines(), 1):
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
    for i, line in enumerate(body.splitlines(), 1):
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


_SECOND_PERSON = re.compile(r"\byou(?:r|rs|rself)?\b", re.I)
# Stock openers. Any of these becomes "the phrase every article starts with",
# which is the failure mode regardless of whether it says "you" (OL-W27).
_STOCK_OPENER = re.compile(
    r"^\s*(after this (page|article)|by the end of th|in this (page|article)"
    r"|(this (page|article) )?(will )?teach(es)? you|learn how to|get started with"
    r"|welcome to|this (page|article) (shows|gives|helps) you)",
    re.I,
)


def check_direct_address(rep: Report, body: str):
    """OL-W27: body prose does not address the reader.

    Only the LEAD paragraph is checked here, and headings in the standard's
    checks. Admonitions, example translations and glosses legitimately keep
    "you" (it is the English of du/Sie), and generic "you" describing real
    German use is allowed, so a whole-file sweep would be all false positives.
    """
    m = re.search(r"^# [^\n]+\n+", body, re.M)
    if not m:
        return
    lead, depth = [], 0
    for line in body[m.end() :].splitlines():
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
    text = " ".join(lead)
    if not text:
        return
    if _STOCK_OPENER.match(text):
        rep.error(
            f"lead paragraph uses a stock opener ('{text[:40]}...') - open on the "
            "content itself: the situation, the pattern, or the key word. Swapping "
            "one formula for another is the same problem",
            rule="OL-W27",
        )
    elif _SECOND_PERSON.search(text):
        # WARN, not ERROR: generic "you" describing real German use is allowed, and
        # a lead may legitimately quote the word ("two words for *you*") or an
        # article title ("builds on introducing yourself"). A human decides.
        rep.warn(
            "lead paragraph uses 'you' - fine if it describes what a German "
            "speaker does, wrong if it addresses the reader about the course "
            "('you will learn', 'the forms you already know'). Check it",
            rule="OL-W27",
        )


EXTERNAL_SECTION = re.compile(
    r"^## (References|Additional reading|Further reading|See also)\s*$", re.M | re.I
)
CATEGORY_PREFIX = re.compile(rf"({'|'.join(CATEGORIES)})\s*[:\u2013-]", re.I)
NUMBERED_HEADING = re.compile(r"\d+[.)]\s")
PREREQUISITES = re.compile(r"^:::\{admonition\} Prerequisites\n(.*?)^:::", re.M | re.S)


def check_article_headings(rep: Report, body: str):
    """Titles and sections carry no navigation the path or the build provides."""
    h1s = headings(body, 1)
    if h1s and re.search(r"\b[ABC][12]\b", h1s[0]):
        rep.error(
            f"title '{h1s[0]}' contains the CEFR level: the article's path carries it"
        )
    if h1s and CATEGORY_PREFIX.match(h1s[0]):
        rep.error(
            f"title '{h1s[0]}' has a category prefix: the article's path carries it"
        )
    if m := EXTERNAL_SECTION.search(body):
        rep.error(
            f"'{m.group(1)}' section in an article: links to other articles go "
            "under Related articles, and external reading belongs in the level index"
        )
    for h in headings(body, 2) + headings(body, 3):
        if NUMBERED_HEADING.match(h):
            rep.error(
                f"numbered heading '{h}': never number sections by hand",
                rule="OL-W32",
            )
            break


def check_prerequisites(rep: Report, body: str):
    """A Prerequisites admonition names only the article's true dependencies."""
    limit = SPECS["common"]["max_prerequisites"]
    for m in PREREQUISITES.finditer(body):
        count = m.group(1).count("](")
        if count > limit:
            rep.error(
                f"{count} prerequisites (maximum {limit}): list only what the "
                "article cannot be read without"
            )


def toctree_entries(body: str) -> list[str] | None:
    """The entries of the first toctree in ``body``, or None without one."""
    m = re.search(r"```\{toctree\}\s*\n(.*?)```", body, re.S)
    if not m:
        return None
    return [
        line.strip()
        for line in m.group(1).splitlines()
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
                "subcategory: its index already links it"
            )


_EXAMPLES_DIV = re.compile(r"^:::\{ol-examples\}\s*$")
_ROLE = re.compile(r"\{([a-z-]+)\}`[^`]+`")


def find_example_blocks(body: str):
    """Yield (line number, [lines]) per ``:::{ol-examples}`` box."""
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
        yield start + 1, block
        i += 1


def check_example_blocks(rep: Report, body: str):
    """Size and marking limits for inline example blocks.

    A block is one passage in the marking scheme: the reader has to hold every
    marked role in it at once, so the limits count distinct roles, not marks.
    """
    limits = SPECS["common"]
    for line_no, block in find_example_blocks(body):
        where = f"examples block (line {line_no})"
        box = check_box(rep, where, block)
        pairs = sum(1 for ln in block if ln.startswith(": "))
        if pairs > limits["max_examples_per_block"]:
            rep.error(
                f"{where}: {pairs} examples (maximum "
                f"{limits['max_examples_per_block']}; aim for 3 and move the rest "
                "to the audio track)"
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
                rep.error(f"{where}: gives the sentence {spoken[:50]!r} twice")
            sentences.add(spoken)
            in_line = set(_ROLE.findall(ln))
            roles |= in_line
            if len(in_line) > limits["max_roles_per_sentence"]:
                rep.error(
                    f"{where}: {len(in_line)} different marks in one sentence "
                    f"(maximum {limits['max_roles_per_sentence']}): {ln.strip()[:50]!r}"
                )
        if len(roles) > limits["max_roles_per_block"]:
            rep.error(
                f"{where}: {len(roles)} different marks in one block (maximum "
                f"{limits['max_roles_per_block']})"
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
        rep.error(f"{where}: {problem}")
    return box


def prose_lines(body: str):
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
            yield i + 1, lines[i]
        i += 1


_AI_VOCABULARY = re.compile(
    r"\b(" + "|".join(SPECS["common"]["ai_vocabulary"]) + r")\b", re.I
)


def check_ai_vocabulary(rep: Report, body: str):
    """Stock machine-writing vocabulary in prose is an error.

    The list holds only words with no honest use in a grammar explanation.
    Words that also gloss German ("in order to" for um ... zu, "not only" for
    nicht nur) are left to the review rubric, which can read the context.
    """
    for line_no, line in prose_lines(body):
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


def check_disclosures(rep: Report, body: str):
    """No line of the page discloses how its audio or cast was made (OL-W31).

    The app says so. A page that does repeats it on every page and goes stale
    when the production changes.
    """
    for line_no, line in prose_lines(body):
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
        rep.error(f"unknown content type: {ctype}")
        return rep
    common = SPECS["common"]
    text = read_page(path)
    if text.startswith("﻿"):
        rep.warn("file starts with a BOM (\\ufeff): remove it")
    fm, body = split_frontmatter(text)

    if len(body.strip()) < STUB_BODY_BYTES:
        rep.info("STUB: not yet authored (skipping template checks)")
        for block in read_blocks(rep, path, text, workspace) or []:
            check_refusals(rep, block)
        # even stubs must not leak notes into the built HTML
        if "<!--" in body:
            rep.error(
                "stub contains an HTML comment: comments leak into the built HTML"
            )
        return rep

    # frontmatter
    if fm is None:
        rep.error("missing YAML frontmatter (--- block)")
    elif "__parse_error__" in fm:
        rep.error(f"frontmatter does not parse: {fm['__parse_error__']}")
    else:
        if "html_meta" in fm:
            rep.error("top-level 'html_meta' is deprecated: nest it under 'myst:'")
        hm = (fm.get("myst") or {}).get("html_meta") or fm.get("html_meta") or {}
        desc = hm.get("description", "")
        if not desc:
            rep.error("html_meta.description missing/empty")
        elif len(desc) > common["description_max_chars"]:
            rep.error(
                f"html_meta.description is {len(desc)} characters (maximum "
                f"{common['description_max_chars']})"
            )
        if not hm.get("keywords"):
            rep.error("html_meta.keywords missing/empty")
        check_target_title(rep, fm, spec)

    check_common(rep, body)
    offset = text.count("\n", 0, len(text) - len(body))
    check_components(rep, body, Page("article", path, workspace, ctype), offset)

    # H1: exactly one, no blockquote subtitle beneath it, followed by prose
    # except on a pack, which goes straight to its first section
    h1s = headings(body, 1)
    if len(h1s) != 1:
        rep.error(f"expected exactly one H1, found {len(h1s)}")
    if re.search(r"^# [^\n]+\n+> ", body, re.M):
        rep.error(
            "blockquote subtitle under the H1: subtitles were removed; "
            "English titles are self-explanatory"
        )
    if not spec.get("no_lead") and re.search(r"^# [^\n]+\n+#{1,6} ", body, re.M):
        rep.error(
            "H1 is immediately followed by a heading with no intro paragraph: "
            "add at least one sentence of plain prose under the title before any subheading"
        )

    check_article_headings(rep, body)
    check_prerequisites(rep, body)
    track_tags = tags.load_tags(workspace)
    tags.check_file(rep, track_tags)
    tags.check_article_tags(rep, fm if isinstance(fm, dict) else None, track_tags)
    own = page_path(path, workspace) if workspace else None
    skills.check_article_skills(
        rep,
        fm if isinstance(fm, dict) else None,
        workspace,
        own[0] if own and own[0] in LEVELS else None,
    )
    fm_dict = fm if isinstance(fm, dict) else None
    links = related_links(body, path, workspace, offset)
    check_related_neighbours(rep, links, path, workspace)
    check_related_subcategory(rep, links, path, workspace)
    check_related_sources(rep, body, fm_dict, path, workspace, offset)
    check_direct_address(rep, body)
    check_example_blocks(rep, body)
    check_ai_vocabulary(rep, body)
    check_disclosures(rep, body)

    parts = page_path(path, workspace) if workspace else None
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
            "level": parts[0] if parts else None,
            "workspace": workspace,
            "offset": offset,
            "path": path,
        },
    )
    if ctype == "situations":
        situations.check_how_to_front_matter(rep, fm, path, workspace)

    # standardized example format
    n_divs = len(re.findall(r"^:::\{ol-examples\}", body, re.M))
    if spec.get("require_examples_div") and n_divs == 0:
        rep.error(
            "no ':::{ol-examples}' box: example pairs must use the "
            "standardized definition-list format"
        )
    # legacy bullet example pairs (native line + italic translation line)
    if re.search(r"^- [^\n]*\n  \*[^\n]*\*\s*$", body, re.M):
        rep.warn(
            "bullet-style example pairs found: convert to the ol-examples "
            "definition-list format"
        )

    if spec.get("require_summary_admonitions"):
        standard.check_summary(rep, found)
    if (
        spec.get("require_common_mistakes")
        and "admonition} Common mistakes" not in body
    ):
        rep.error("Summary lacks ':::{admonition} Common mistakes' block")

    if "pack_words" in spec:
        packs.check_size(rep, standard.word_table_words(found, spec), spec, path)

    # english filename rule
    if spec.get("english_filename") and re.search(r"[äöüß]", path.stem):
        rep.error("filename must be English kebab-case (found umlaut/ß)")
    if spec.get("numbered_filename") and not re.search(r"-\d+$", path.stem):
        rep.error(
            f"filename '{path.stem}' needs a running number (at-the-beach-1): "
            "the next article on the same theme continues it"
        )

    # audio-examples blocks
    blocks = read_blocks(rep, path, text, workspace)
    if blocks is not None:
        if len(blocks) < spec.get("min_audio_examples", 0):
            rep.error(
                f"needs >= {spec['min_audio_examples']} audio-examples block(s), "
                f"found {len(blocks)} (every article carries its track)"
            )
        for block in blocks:
            check_audio_block(rep, block, ctype)
            tags.check_block_tags(rep, block, track_tags)
        if ctype == "situations":
            situations.check_situation_tracks(rep, len(blocks))

    if common.get("check_doc_links"):
        check_doc_links(rep, body, path, workspace, offset)
    check_label(rep, body, path, workspace, offset)

    return rep


def validate_index(path: Path, ctype: str | None, workspace: Path | None) -> Report:
    rep = Report(path, workspace)
    text = read_page(path)
    fm, body = split_frontmatter(text)
    offset = text.count("\n", 0, len(text) - len(body))
    check_common(rep, body)
    check_components(rep, body, Page("index", path, workspace), offset)
    standard.check_index_sidebar(rep, fm)

    # title rules: no CEFR level in category/subcategory index titles
    h1s = headings(body, 1)
    is_level_index = (
        workspace is not None and path.resolve().parent.parent == workspace.resolve()
    )
    if h1s and not is_level_index and re.match(r"^[ABC][12]\b", h1s[0]):
        rep.error(
            f"index title '{h1s[0]}' contains the CEFR level: use the bare "
            "section name (e.g. 'Grammar')"
        )

    # References/Additional reading placement
    if not is_level_index and re.search(
        r"^## (References|Additional reading)", body, re.M
    ):
        rep.error(
            "external-links section belongs in the LEVEL index "
            "(<level>/index.md, '## Additional reading'), not here"
        )

    entries = toctree_entries(body)
    if entries is None:
        rep.error("no toctree found")
        return rep
    if is_level_index:
        standard.check_level_index(rep, body, path.parent.name, offset, fm)
    else:
        standard.check_category_index(rep, body, offset)
    if not entries:
        rep.error("toctree is empty")
    directory = path.parent
    for e in entries:
        if not (
            (directory / f"{e}.md").exists()
            or (directory / e).with_suffix(".md").exists()
        ):
            rep.error(f"toctree entry does not resolve: {e}")
    listed = set(entries)
    for f in sorted(directory.glob("*.md")):
        if f.name != "index.md" and f.stem not in listed:
            rep.warn(f"article not in toctree (orphan): {f.name}")
    for d in sorted(p for p in directory.iterdir() if p.is_dir()):
        if (d / "index.md").exists() and f"{d.name}/index" not in listed:
            rep.warn(f"subcategory not in toctree: {d.name}/index")
    if ctype and SPECS["types"].get(ctype, {}).get("ordered"):
        rep.info(
            "ordered category: toctree order IS the learning sequence: review deliberately"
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
    check_common(rep, body)
    standard.check_index_sidebar(rep, fm)
    offset = text.count("\n", 0, len(text) - len(body))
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


def validate_terminology(path: Path, workspace: Path) -> Report:
    """Hold the Terminology page to the glossary's rules."""
    rep = Report(path, workspace)
    text = read_page(path)
    _fm, body = split_frontmatter(text)
    check_common(rep, body)
    offset = text.count("\n", 0, len(text) - len(body))
    check_components(rep, body, Page("terminology", path, workspace), offset)
    check_terminology(rep, body, workspace, offset)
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
    path: Path, workspace: Path | None = None, ctype: str | None = None
) -> Report:
    """Validate one article or index file and return its report.

    The bends the page declares are applied last: see :func:`apply_bends`.
    """
    ws, _level, category = infer_context(path, workspace)
    rep = check_file(path, ws, ctype or category)
    apply_bends(rep, path.read_text(encoding="utf-8"), ws)
    return rep


def check_file(path: Path, ws: Path | None, ctype: str | None) -> Report:
    """Every check the page's kind is held to."""
    parts = page_path(path, ws) if ws else None
    if parts == ("index",):
        return validate_introduction(path, ws)
    if parts == ("terminology",):
        return validate_terminology(path, ws)
    if parts in (("how_to_use",), ("contributing",)):
        return validate_standard_page(path, ws, parts[0])
    if path.name == "index.md":
        return validate_index(path, ctype, ws)
    if ctype is None:
        rep = Report(path, ws)
        if parts and len(parts) > 2:
            rep.error(
                f"{parts[0]}/{parts[1]}/ is not a category: move the article into "
                f"one of {', '.join(f'{c}/' for c in CATEGORIES)}"
            )
        else:
            rep.error("cannot infer content type from path; pass --type")
        return rep
    return validate_article(path, ctype, ws)


BENT = "bent"


def apply_bends(rep: Report, text: str, workspace: Path | None):
    """Drop the findings of each rule the page bends, and list every bend.

    A bend is ``<!-- OL-W8 bent: reason -->``. Bending a global rule also
    bends the language rules that narrow it. Each bend is reported as
    information, so it shows in the output whether or not it hid a finding.
    A bend of a rule no rules file defines, or with no reason, is an error.

    Args:
        rep: The page's report.
        text: The page's source.
        workspace: The language repository's root.
    """
    declared = rules.bends(text)
    if not declared:
        return
    known = rules.known(workspace)
    valid = []
    for line, rule, reason in declared:
        if rule not in known:
            rep.error(f"line {line}: bends {rule}, which no writing rules file defines")
        elif not reason:
            rep.error(f"line {line}: the bend of {rule} gives no reason")
        else:
            valid.append((line, rule, reason))
    kept = []
    for level, msg in rep.items:
        cited = rules.cited(msg)
        if cited and any(rules.covers(bent, cited, workspace) for _, bent, _ in valid):
            continue
        kept.append((level, msg))
    rep.items = kept
    for line, rule, reason in valid:
        rep.info(f"line {line}: {rule} {BENT}: {reason}")


def page_bends(rep: Report) -> list[str]:
    """The bends listed in a report, as printed."""
    return [
        msg
        for level, msg in rep.items
        if level == "INFO" and re.search(rf": {rules.RULE_ID} {BENT}: ", msg)
    ]


def report_status(rep: Report) -> str:
    """OK, STUB or FAIL, as printed in the summary line."""
    if rep.failed:
        return "FAIL"
    return "STUB" if any("STUB" in m for _, m in rep.items) else "OK"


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
        choices=CATEGORIES,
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
