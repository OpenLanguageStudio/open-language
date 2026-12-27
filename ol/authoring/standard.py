"""The page standard's measurable rules, as read from ``docs/reference/page-standard.md``.

Each function checks one part of the standard and reports to a page's report.
The limits are in ``specs.yml``. The rules that belong to the menu are in
``menu.py`` and the glossary's are in ``glossary.py``.
"""

from __future__ import annotations

import re
from itertools import pairwise
from pathlib import Path

from ol.authoring.components import (
    CULTURE_NOTE,
    FREE_NOTICES,
    SCENE,
    WHEN_TO_USE,
    cards,
    options,
    taught_role,
)
from ol.authoring.glossary import check_terms, lead_links, load_terms, prose
from ol.authoring.menu import MENU_CATEGORIES
from ol.authoring.packs import PACK_CATEGORIES, title_without_numbers, without_ranks
from ol.authoring.page import (
    Block,
    Section,
    link_targets,
    parse,
    plain,
    sections,
    sentences,
    walk,
    without_table_notes,
    word_count,
)
from ol.authoring.situations import (
    SITUATIONS_BOX,
    check_retired_boxes,
    check_situation,
    check_situation_opening,
    check_situations_box,
)
from ol.authoring.skills import DIRECTIVE as SKILLS
from ol.authoring.skills import list_problem as skills_list_problem
from ol.authoring.specs_data import SPECS
from ol.levels import LEVELS

COMMON = SPECS["common"]
CLOSING = ("Summary", "Related articles")
"""The sections that close an article, after its body."""
RETIRED_TRACK_HEADING = "hear it in practice"
"""A heading no page has: the app labels every track itself."""
TEMPLATE_HEADINGS = frozenset(
    {
        part["heading"]
        for spec in SPECS["types"].values()
        for part in spec.get("sections", ())
        if "heading" in part
    }
    | {
        heading
        for spec in SPECS["types"].values()
        for heading in spec.get("word_table_headings", ())
    }
    | set(CLOSING)
)
"""Headings the templates name. They are English, whatever words they share
with the language taught."""
CULTURE_NOTE_HEADING = "Culture note"
SIDEBAR_KEY = "html_theme.sidebar_secondary.remove"

_SECOND_PERSON = re.compile(r"\byou(?:r|rs|rself)?\b", re.I)
_DIGIT = re.compile(r"\d")
_CLOSING_PUNCTUATION = re.compile(r"[.,:;!?…]$")
_WORD = re.compile(r"[^\W\d_]+")
_EMPHASIS = re.compile(
    r"(?<![\\*])\*{1,3}(?:[^*\\]|\\.)+\*{1,3}|\{[a-z-]+\}`[^`]*`|`[^`]*`"
)
_QUOTED = re.compile(r"[\"“„][^\"”“]*[\"”“]")
_OPTION = re.compile(r"^:[a-z-]+:")
_NOT_BASE_FORM = re.compile(r"[^su]s$|\w{3}ing$", re.I)
_EMPTY_CELL = re.compile(r"[\s\u2013\u2014-]*")


def heading_blocks(blocks: list[Block]) -> list[Block]:
    """Every heading of a page, in order."""
    return [block for block in blocks if block.kind == "heading"]


def _section(found: list[Section], title: str) -> Section | None:
    return next((section for section in found if section.title == title), None)


def _keywords(fm: dict | None) -> list[str]:
    meta = ((fm or {}).get("myst") or {}).get("html_meta") or {}
    keywords = meta.get("keywords") or ""
    if isinstance(keywords, list):
        return [str(keyword).strip() for keyword in keywords]
    return [keyword.strip() for keyword in str(keywords).split(",")]


def _learner_phrasings(fm, language, level, category) -> list[str]:
    """The keywords that say what the page is about, not where it sits."""
    name = (language or "").lower()
    generic = {
        name,
        f"{name} learning",
        f"{name} language",
        f"{name} grammar",
        (level or "").lower(),
        (category or "").lower(),
    }
    return [k.lower() for k in _keywords(fm) if k and k.lower() not in generic]


def _no_lead(category) -> bool:
    """Whether the category's pages go straight from the title to the first H2."""
    return bool(SPECS["types"].get(category, {}).get("no_lead"))


def _opening_paragraph_left_out(opening, category) -> bool:
    """Whether the opening has no opening paragraph, as its category allows.

    A category with ``optional_opening_paragraph`` has none when its second
    block is no paragraph.
    """
    spec = SPECS["types"].get(category, {})
    optional = spec.get("optional_opening_paragraph")
    return bool(optional) and (len(opening) < 2 or opening[1].kind != "paragraph")


def _is_examples_box(block: Block) -> bool:
    return block.is_directive("ol-examples")


def _opening_paragraph(opening: list[Block]) -> tuple[list[Block], int]:
    """The opening paragraph's blocks, and where the blocks after it start.

    The opening paragraph may lead into an inline examples box, as a sentence
    leads into a displayed example, and go on in a paragraph after it. The box
    and the paragraph that goes on are part of it.

    Args:
        opening: The blocks between the H1 and the first H2.

    Returns:
        The paragraphs of the opening paragraph, and the index of the first
        block after it.
    """
    held = [opening[1]]
    i = 2
    while i < len(opening) and _is_examples_box(opening[i]):
        i += 1
        if i < len(opening) and opening[i].kind == "paragraph":
            held.append(opening[i])
            i += 1
    return held, i


def check_opening(rep, opening, fm, language, level, category):
    """The lead, the opening paragraph and the optional Prerequisites.

    A how-to article may leave out the opening paragraph, the paragraph that
    states the page's one idea. A word pack has no lead either: its title says
    what the pack is, so nothing stands between the title and the first H2.
    The word counts are for the reviewer, so they warn.

    Args:
        rep: The page's report.
        opening: The blocks between the H1 and the first H2.
        fm: The front matter.
        language: The language taught.
        level: The page's level.
        category: The page's category.
    """
    if _no_lead(category):
        for block in opening:
            rep.error(
                f"line {block.line}: a {category} page goes straight from its "
                "title to its first section: nothing stands between them",
                code="OL-S28",
            )
        return
    if not opening or opening[0].kind != "paragraph":
        rep.error(
            "the first thing under the title is the lead paragraph: one or two "
            "sentences on what the page covers",
            code="OL-S29",
        )
        return
    lead = opening[0]
    lead_text = plain(lead.text)
    lead_words = word_count(lead_text)
    low, high = COMMON["lead_min_words"], COMMON["lead_max_words"]
    most = COMMON["lead_max_sentences"]
    if not low <= lead_words <= high:
        rep.warn(
            f"line {lead.line}: lead paragraph is {lead_words} words (aim for "
            f"{low} to {high})",
            code="OL-S30",
        )
    count = len(sentences(lead_text))
    if count > most:
        rep.warn(
            f"line {lead.line}: lead paragraph is {count} sentences (aim for "
            f"{most} or fewer)",
            code="OL-S31",
        )
    if lead_links(lead.text):
        rep.error(
            f"line {lead.line}: the lead holds no links: link the term at its "
            "first use in the body",
            code="OL-S32",
        )
    phrasings = _learner_phrasings(fm, language, level, category)
    if phrasings and not any(p in lead_text.lower() for p in phrasings):
        rep.warn(
            f"line {lead.line}: the lead paragraph uses none of the phrasings in "
            "html_meta.keywords: use the main one a learner would search with",
            code="OL-S33",
        )
    if category == "situations":
        return

    left_out = _opening_paragraph_left_out(opening, category)
    start = 1
    if left_out:
        pass
    elif len(opening) < 2 or opening[1].kind != "paragraph":
        rep.error(
            "the second paragraph under the title is the opening paragraph: the "
            "one idea of the page in plain language",
            code="OL-S34",
        )
    else:
        held, start = _opening_paragraph(opening)
        words = sum(word_count(plain(block.text)) for block in held)
        high = COMMON["opening_paragraph_max_words"]
        if words > high:
            rep.warn(
                f"line {held[0].line}: opening paragraph is {words} words (aim "
                f"for {high} or fewer)",
                code="OL-S35",
            )
        if lead_words + words > COMMON["opening_max_words"]:
            rep.warn(
                f"the lead and opening paragraph are {lead_words + words} words "
                f"together (aim for {COMMON['opening_max_words']} or fewer)",
                code="OL-S36",
            )
    for block in opening[start:]:
        if block.is_directive("admonition", "Prerequisites"):
            continue
        # Text for readers of one language reads as part of the opening.
        if block.is_directive("for-readers"):
            continue
        if category == "how-to" and (
            block.is_directive(SITUATIONS_BOX)
            or block.is_directive("admonition", WHEN_TO_USE)
        ):
            continue
        also = (
            f", the {WHEN_TO_USE} notice and the {SITUATIONS_BOX} box"
            if category == "how-to"
            else ""
        )
        rep.error(
            f"line {block.line}: only a Prerequisites admonition{also} stands "
            "between the opening paragraph, with its examples box, and the first H2",
            code="OL-S37",
        )


def check_prerequisites_place(rep, opening, found, category=None):
    """Prerequisites stand after the opening paragraphs, before the first H2.

    So does a how-to article's When to use it notice.
    """
    if _no_lead(category):
        limit = 0
    else:
        limit = 1 if _opening_paragraph_left_out(opening, category) else 2
    titles = ["Prerequisites"] + ([WHEN_TO_USE] if category == "how-to" else [])

    def placed(block):
        return any(block.is_directive("admonition", title) for title in titles)

    misplaced = [block for block in opening[:limit] if placed(block)]
    for section in found:
        misplaced += [block for block in section.walk() if placed(block)]
    for block in misplaced:
        what = (
            "Prerequisites go"
            if block.arg == "Prerequisites"
            else f"the {block.arg} notice goes"
        )
        rep.error(
            f"line {block.line}: {what} after the lead and the opening "
            "paragraph, before the first H2",
            code="OL-S38",
        )


SUBTITLE = "subtitle"
_RAW_SUBTITLE = re.compile(r"<p\b[^>]*\bol-target-title\b", re.I)
_ITALICS = re.compile(r"(?<![\\*\w])\*(?!\*)([^*\n]+?)(?<!\\)\*(?![*\w])")


def check_subtitles(rep, body: str, blocks: list[Block], offset: int = 0):
    """A heading's subtitle is the subtitle directive, straight under an H2 or H3.

    Args:
        rep: The page's report.
        body: The page's Markdown.
        blocks: The page's blocks.
        offset: Lines above ``body`` in the file.
    """
    for i, line in enumerate(body.splitlines(), offset + 1):
        if _RAW_SUBTITLE.search(line):
            rep.error(
                f"line {i}: a subtitle written in HTML: write ':::{{subtitle}} "
                "<text>' and ':::' straight under the heading",
                code="OL-S24",
            )
    top = set()
    for i, block in enumerate(blocks):
        if not block.is_directive(SUBTITLE):
            continue
        top.add(id(block))
        before = blocks[i - 1] if i else None
        if before is None or before.kind != "heading" or before.level not in (2, 3):
            rep.error(
                f"line {block.line}: a subtitle stands straight under an H2 or H3 "
                "heading: the title's subtitle is 'target-title:' in the front matter",
                code="OL-S25",
            )
        if not block.arg.strip() or block.text.strip():
            rep.error(
                f"line {block.line}: a subtitle is one line, written ':::{{subtitle}} "
                "<text>', with nothing inside",
                code="OL-S26",
            )
    for block in walk(blocks):
        if block.is_directive(SUBTITLE) and id(block) not in top:
            rep.error(
                f"line {block.line}: a subtitle stands straight under an H2 or H3 "
                "heading, never inside another block",
                code="OL-S27",
            )


def check_taught_in_prose(rep, blocks: list[Block], code: str | None):
    """Words in the language taught inside English prose are written with their role.

    An italic phrase in prose whose words all come from the page's examples and
    none from its English is in the language taught. Written with the role
    named by the language's code, ``{de}`Soll ich …?```, it is drawn with its
    language, and a translator of the prose leaves it as it is. This warns.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        code: The language's code, or None when the repository sets none.
    """
    if not code:
        return
    taught, english = taught_words(blocks)
    found = []
    for _line, text in prose(blocks):
        for m in _ITALICS.finditer(text):
            words = [w.lower() for w in _WORD.findall(plain(m[1]))]
            if words and all(w in taught and w not in english for w in words):
                found.append(m[1])
    if found:
        shown = ", ".join(f"*{phrase}*" for phrase in found[:3])
        more = f" and {len(found) - 3} more" if len(found) > 3 else ""
        rep.warn(
            f"{len(found)} phrases in the language taught are in italics in the "
            f"prose ({shown}{more}): write each with the {{{code}}} role, as in "
            f"{{{code}}}`{found[0]}`",
            code="OL-S40",
        )


def check_title(rep, title, ctype=None, spec=None, path=None):
    """The H1 is short and has no number. ``validate`` checks level and category.

    A word pack's title may carry its ranks or its pack number, and nothing
    else with a digit (``packs.title_without_numbers``). A pack title's ranks,
    such as ": 11 to 20", are left out of its word count.
    """
    limit = COMMON["h1_max_words"]
    counted = without_ranks(title) if ctype in PACK_CATEGORIES else title
    if word_count(counted) > limit:
        ranks = "" if counted == title else ", not counting its ranks"
        rep.error(
            f"title '{title}' is {word_count(counted)} words{ranks} (maximum {limit})",
            code="OL-S1",
        )
    rest = title
    if ctype in PACK_CATEGORIES and path is not None:
        rest = title_without_numbers(rep, title, spec or {}, ctype, path)
    if not _DIGIT.search(rest):
        return
    if ctype in PACK_CATEGORIES:
        rep.error(
            f"title '{title}' has a number: a pack title carries only its ranks, "
            "as in 'Regular verbs: 11 to 20', or its pack number, as in 'Family 1'",
            code="OL-S2",
        )
    else:
        rep.error(f"title '{title}' has a number: a title carries none", code="OL-S3")


_ING_VERBS = {"bring", "cling", "fling", "ring", "sing", "sling", "spring", "sting"}
_ING_VERBS |= {"string", "swing", "wring"}
_NOT_A_VERB = {"a", "an", "the", "my", "your", "our", "some", "this", "these"}
_NOT_A_VERB |= {"that", "those", "what", "when", "where", "which", "who", "how"}


def check_how_to_title(rep, title):
    """A how-to title finishes the phrase "How to ...", so it opens on a verb.

    A first word ending in -ing ("Ordering food") or a word that cannot be a
    verb ("The weather") is reported. Any other word is taken to be a verb.
    """
    words = _WORD.findall(title)
    first = words[0].lower() if words else ""
    if first.endswith("ing") and first not in _ING_VERBS:
        rep.error(
            f"title '{title}' opens on '{words[0]}': a how-to title finishes "
            '"How to ...", so write the verb in its base form, as in '
            "'Introduce yourself'",
            code="OL-S4",
        )
    elif first in _NOT_A_VERB:
        rep.error(
            f"title '{title}' opens on '{words[0]}': a how-to title finishes "
            "\"How to ...\", so it opens on a verb, as in 'Order food and drink'",
            code="OL-S5",
        )


def taught_words(blocks: list[Block]) -> tuple[set[str], set[str]]:
    """The words in the language taught on a page, and the page's English words.

    An example gives its sentence in the language taught and its translation in
    English. Prose outside emphasis and roles is English too.

    Args:
        blocks: The page's blocks.

    Returns:
        The lower-case words of each.
    """
    taught: set[str] = set()
    english: set[str] = set()
    for block in walk(blocks):
        if block.examples or block.is_directive("audio-examples"):
            for line in block.text.splitlines():
                if _OPTION.match(line) or not line.strip():
                    continue
                words = _WORD.findall(plain(line.lstrip(": ")).lower())
                (english if line.startswith(":") else taught).update(words)
    for _, text in prose(blocks):
        english.update(_WORD.findall(plain(_EMPHASIS.sub(" ", text)).lower()))
    return taught, english


def check_headings(rep, blocks, parent_title):
    """Heading levels, caps, length, wording and what a heading may repeat."""
    taught, english = taught_words(blocks)
    parents = {1: parent_title}
    counts = {2: 0, 3: 0}
    for block in heading_blocks(blocks):
        where = f"line {block.line}"
        text = plain(block.text)
        if block.level == 1:
            continue
        if block.level > 3:
            rep.error(
                f"{where}: H{block.level} '{text}': only H1, H2 and H3 exist",
                code="OL-S14",
            )
            continue
        counts[block.level] += 1
        if text.casefold() == RETIRED_TRACK_HEADING:
            rep.error(
                f"{where}: 'Hear it in practice' is no longer a heading: the app "
                "labels every track. Put the track at the end of the section it "
                "practises.",
                baseline=False,
                code="OL-S15",
            )
            continue
        if word_count(text) > COMMON["heading_max_words"]:
            rep.error(
                f"{where}: heading '{text}' is {word_count(text)} words (maximum "
                f"{COMMON['heading_max_words']})",
                code="OL-S16",
            )
        if _DIGIT.search(text):
            rep.error(f"{where}: heading '{text}' has a number", code="OL-S17")
        if _CLOSING_PUNCTUATION.search(text):
            rep.error(f"{where}: heading '{text}' ends in punctuation", code="OL-S18")
        if _SECOND_PERSON.search(_QUOTED.sub(" ", _EMPHASIS.sub(" ", block.text))):
            rep.error(f"{where}: heading '{text}' addresses the reader", rule="OL-W27")
        parent = parents.get(block.level - 1, "")
        if text.lower() == parent.lower():
            rep.error(
                f"{where}: heading '{text}' repeats the heading above it", code="OL-S19"
            )
        parents[block.level] = text
        if text in TEMPLATE_HEADINGS:
            continue
        unmarked = _EMPHASIS.sub(" ", block.text)
        for word in _WORD.findall(plain(unmarked)):
            if word.lower() in taught and word.lower() not in english:
                rep.error(
                    f"{where}: the word '{word}' in heading '{text}' is in the "
                    "language taught: put it in italics",
                    code="OL-S20",
                )
    if counts[2] > COMMON["max_h2"]:
        rep.warn(
            f"{counts[2]} H2 (aim for {COMMON['max_h2']} or fewer): a page that "
            "needs more may be two pages",
            code="OL-S21",
        )
    if counts[3] > COMMON["max_h3"]:
        rep.warn(f"{counts[3]} H3 (aim for {COMMON['max_h3']} or fewer)", code="OL-S22")


def _h3_allowed(section: Section, ctype: str) -> bool:
    if ctype == "grammar":
        return section.title not in SPECS["types"]["grammar"]["no_h3_sections"]
    if ctype == "how-to":
        return section.title == "Key phrases"
    if "word_table_headings" in SPECS["types"].get(ctype, {}):
        return section.title == "The words"
    return False


def check_h3_places(rep, found, ctype):
    """An H3 stands only where the category's template names one."""
    for section in found:
        if _h3_allowed(section, ctype):
            continue
        for block in section.blocks:
            if block.kind == "heading" and block.level == 3:
                rep.error(
                    f"line {block.line}: H3 '{plain(block.text)}' under "
                    f"'{section.title}': a {ctype} article has no H3 there",
                    code="OL-S23",
                )


def check_table(rep, block, ctype, translation_headers):
    """One table's columns and header row, and a Notes column with notes in it."""
    where = f"table (line {block.line})"
    limit = COMMON["table_max_columns"]
    if ctype == "grammar":
        limit = COMMON["forms_table_max_columns"]
    elif ctype in PACK_CATEGORIES:
        limit = SPECS["types"][ctype]["word_table_columns"][1]
    columns = len(block.header)
    if columns > limit:
        rep.error(f"{where}: {columns} columns (maximum {limit})", code="OL-S56")
    if not any(cell.strip() for cell in block.header):
        rep.error(f"{where}: the header row is empty", code="OL-S57")
    elif not block.header[0].strip() and ctype != "grammar":
        rep.error(
            f"{where}: the first header cell is empty: only a table of forms "
            "in a grammar article leaves it empty",
            code="OL-S58",
        )
    elif not all(cell.strip() for cell in block.header[1:]):
        rep.error(
            f"{where}: a column has an empty header cell: name every column, and "
            "put a translation under its phrase with the stack role",
            code="OL-S59",
        )
    for line, cells in block.widths:
        if cells != columns:
            rep.error(
                f"line {line}: the row has {cells} cells and the header {columns}: "
                "every row has a cell for each column, an empty one where a form "
                "does not exist, and a '|' inside a cell is written '\\|'",
                code="OL-S108",
            )
    for cell in block.header:
        if translation_headers.search(plain(cell)):
            rep.error(
                f"{where}: '{plain(cell)}' is a column for the translation: put "
                "the translation under its phrase with the stack role, and "
                "anything else in a Notes column",
                code="OL-S60",
            )
    if ctype in PACK_CATEGORIES:
        return
    notes = [i for i, cell in enumerate(block.header) if plain(cell) == "Notes"]
    if (
        notes
        and block.rows
        and all(
            i >= len(row) or _EMPTY_CELL.fullmatch(plain(row[i]))
            for row in block.rows
            for i in notes
        )
    ):
        rep.error(
            f"{where}: every Notes cell is empty: a table is for phrases with "
            "something to note, so write these in an ol-examples block, where "
            "they can be played",
            rule="OL-W11",
        )


def check_tables(rep, blocks, ctype, extra_headers):
    """Every table on the page.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        ctype: The article's category.
        extra_headers: The language repository's own translation headers.
    """
    words = [*COMMON["translation_headers"], *extra_headers]
    alternatives = "|".join(re.escape(word) for word in words)
    translation_headers = re.compile(rf"\b(?:{alternatives})\b", re.I)
    for block in walk(blocks):
        if block.kind == "table":
            check_table(rep, block, ctype, translation_headers)


def check_prose(rep, blocks):
    """Sentence and paragraph limits."""
    limit = COMMON["sentence_max_words"]
    total_words = total_sentences = 0
    for line, text in prose(blocks):
        for sentence in sentences(plain(text)):
            words = word_count(sentence)
            total_words += words
            total_sentences += 1
            if words > limit:
                start = " ".join(sentence.split()[:6])
                rep.error(
                    f"line {line}: sentence of {words} words (maximum {limit}): "
                    f"'{start} ...'",
                    rule="OL-W24",
                )
    limit = COMMON["paragraph_max_sentences"]
    for block in walk(blocks):
        if block.kind == "paragraph":
            count = len(sentences(plain(block.text)))
            if count > limit:
                rep.warn(
                    f"line {block.line}: paragraph of {count} sentences (aim for "
                    f"{limit} or fewer)",
                    code="OL-S61",
                )
    average = total_words / total_sentences if total_sentences else 0
    if average > COMMON["sentence_average_words"]:
        rep.warn(
            f"prose averages {average:.1f} words a sentence (aim for "
            f"{COMMON['sentence_average_words']} or fewer)",
            rule="OL-W24",
        )


def _slot(title: str, parts: list[dict]) -> int | None:
    other = None
    for i, part in enumerate(parts):
        if part.get("other"):
            other = i
        elif title == part.get("heading") or (
            "match" in part and re.search(part["match"], title)
        ):
            return i
    return other


def _label(part: dict) -> str:
    return part.get("heading") or part.get("label") or "other sections"


def check_section_order(rep, found, ctype, parts):
    """The H2s are the category's sections, in its order and number.

    A ``## Culture note`` section is warned about by
    ``check_culture_note_headings`` and takes no place here.
    """
    slots = []
    for section in found:
        if section.title == CULTURE_NOTE_HEADING:
            continue
        slot = _slot(section.title, parts)
        if slot is None:
            rep.error(
                f"line {section.line}: '{section.title}' is not a section of a "
                f"{ctype} article: its sections are "
                f"{', '.join(_label(part) for part in parts)}",
                code="OL-S41",
            )
            continue
        slots.append((slot, section))
    for i, part in enumerate(parts):
        low, high = part.get("count", [1, 1])
        count = sum(1 for slot, _ in slots if slot == i)
        if count < low:
            what = (
                f"at least {low} sections of its own"
                if part.get("other")
                else f"the section '## {_label(part)}'"
            )
            rep.error(f"a {ctype} article needs {what}", code="OL-S42")
        elif count > high and part.get("other"):
            rep.warn(
                f"{count} '{_label(part)}' sections (aim for {high} or fewer)",
                code="OL-S43",
            )
        elif count > high:
            rep.error(
                f"{count} '{_label(part)}' sections (maximum {high})", code="OL-S44"
            )
    for (earlier, _), (later, section) in pairwise(slots):
        if later < earlier:
            rep.error(
                f"line {section.line}: '{section.title}' is out of order: a "
                f"{ctype} article runs {', '.join(_label(part) for part in parts)}",
                code="OL-S45",
            )
            break


RELATED = "related-articles"


def check_related(rep, blocks, found):
    """Related articles holds the directive that draws its list, and nothing else.

    The directive lists the pages by label, one on each line. It stands under
    ``## Related articles`` and nowhere else.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        found: The article's H2 sections.
    """
    section = _section(found, "Related articles")
    held = set()
    if section is not None:
        directives = [block for block in section.blocks if block.is_directive(RELATED)]
        held = {id(block) for block in directives}
        if not directives:
            rep.error(
                f"line {section.line}: 'Related articles' holds the pages by label "
                "in ':::{related-articles}', one label on each line",
                code="OL-L11",
            )
        elif len(directives) > 1:
            rep.error(
                f"line {directives[1].line}: 'Related articles' holds one "
                ":::{related-articles}",
                code="OL-L12",
            )
        for block in section.blocks:
            if not block.is_directive(RELATED):
                rep.error(
                    f"line {block.line}: 'Related articles' holds only "
                    ":::{related-articles}, which lists the pages by label",
                    code="OL-L13",
                )
    for block in walk(blocks):
        if block.is_directive(RELATED) and id(block) not in held:
            rep.error(
                f"line {block.line}: :::{{related-articles}} stands under "
                "'## Related articles', after the Summary",
                code="OL-L14",
            )


def _notice_kind(block: Block) -> str | None:
    """A notice's kind: its directive, or the title of a titled admonition."""
    if block.kind != "directive":
        return None
    if block.name == "admonition":
        return block.arg or "admonition"
    if block.name in (*FREE_NOTICES, CULTURE_NOTE):
        return block.name
    return None


def check_summary(rep, found):
    """The Summary holds Key points, and at most one notice of any other kind.

    Besides Key points it may hold Common mistakes, an important, a warning or
    any other notice, one of each.

    Args:
        rep: The page's report.
        found: The article's H2 sections.
    """
    summary = _section(found, "Summary")
    if summary is None:
        return
    kinds: dict[str, int] = {}
    for block in summary.blocks:
        kind = _notice_kind(block)
        if kind is None:
            continue
        kinds[kind] = kinds.get(kind, 0) + 1
        if kinds[kind] == 2:
            rep.error(
                f"line {block.line}: a second '{kind}' in the Summary: it holds "
                "at most one notice of each kind",
                code="OL-S47",
            )
    if "Key points" not in kinds:
        rep.error(
            f"line {summary.line}: the Summary holds a ':::{{admonition}} Key "
            "points' notice",
            code="OL-S48",
        )


def examples_in_view(blocks) -> int:
    """The example pairs a reader sees at once among ``blocks``.

    A tab set shows one tab at a time, so it counts as its largest tab.
    """
    total = 0
    for block in blocks:
        if block.examples:
            total += sum(1 for line in block.text.splitlines() if line.startswith(": "))
        elif block.is_directive("tab-set"):
            total += max(
                (examples_in_view(tab.children) for tab in block.children), default=0
            )
        else:
            total += examples_in_view(block.children)
    return total


def check_grammar(rep, found):
    """Common mistakes stand where they may, and each section keeps few examples.

    Common mistakes are optional. When a page has them, they stand in the last
    body section or in the Summary. A section's examples are the ones a reader
    sees at once, so each tab of a tab set counts on its own.
    """
    body = [section for section in found if section.title not in CLOSING]
    for section in body[:-1]:
        for block in section.walk():
            if block.is_directive("admonition", "Common mistakes"):
                rep.error(
                    f"line {block.line}: Common mistakes stand in the last body "
                    "section or in the Summary",
                    code="OL-S50",
                )
    limit = SPECS["types"]["grammar"]["max_examples_per_section"]
    for section in body:
        pairs = examples_in_view(section.blocks)
        if pairs > limit:
            rep.error(
                f"line {section.line}: '{section.title}' has {pairs} inline "
                f"examples (maximum {limit})",
                code="OL-S51",
            )


def check_how_to(rep, found):
    """Phrase tables have two columns, and the old sections are on their way out.

    Each body section is one function of the goal, opened by its phrase table
    and closed by its track. A page that still has ``## Key phrases`` groups
    its phrases there under H3s. ``## When to use it`` is now the notice of
    that title in the opening, and the section is warned about.
    """
    when = _section(found, WHEN_TO_USE)
    if when:
        rep.warn(
            f"line {when.line}: '## {WHEN_TO_USE}' is a section: write it as the "
            f"':::{{admonition}} {WHEN_TO_USE}' notice, with ':class: note', after "
            "the opening paragraph and before the first H2",
            code="OL-S52",
        )
    phrases = _section(found, "Key phrases")
    if phrases and not any(
        block.kind == "heading" and block.level == 3 for block in phrases.blocks
    ):
        rep.error(
            f"line {phrases.line}: 'Key phrases' groups its phrases by "
            "situation, under H3 group names",
            code="OL-S53",
        )
    for section in found:
        if section.title in CLOSING:
            continue
        for block in section.walk():
            if block.kind == "table" and len(block.header) > 2:
                rep.error(
                    f"table (line {block.line}): {len(block.header)} columns "
                    f"under '{section.title}': a phrase table has two, Phrase "
                    "and Notes",
                    code="OL-S54",
                )


def check_culture_note_headings(rep, found):
    """A culture note is the culture-note directive, never a section of its own."""
    for section in found:
        if section.title == CULTURE_NOTE_HEADING:
            rep.warn(
                f"line {section.line}: '## {CULTURE_NOTE_HEADING}' is a section: "
                "write the note as ':::{culture-note}' in the section it belongs "
                "to, and remove the heading",
                rule="OL-W13",
            )


def _is_track(block: Block) -> bool:
    return block.is_directive("audio-examples")


def _parts(section: Section) -> list[list[Block]]:
    """A section's blocks, split at each H3: the H2's own, then each H3's."""
    parts: list[list[Block]] = [[]]
    for block in section.blocks:
        if block.kind == "heading" and block.level == 3:
            parts.append([])
        else:
            parts[-1].append(block)
    return parts


def check_section_tracks(rep, found):
    """A track closes the H2 or H3 section it practises (OL-W9).

    Any body section, H2 or H3, may end in one or more audio blocks, and
    nowhere else does a body section hold one. An H2 whose H3s close their
    own tracks is closed by its last H3's. A track that practises the whole
    page closes the last body section, just before the Summary. The top of
    the page, the Summary and Related articles are never closed by a track,
    and the page has at least one track in its body.

    Args:
        rep: The page's report.
        found: The article's H2 sections.
    """
    ends_in_track = False
    for section in found:
        if section.title in CLOSING:
            for block in section.walk():
                if _is_track(block):
                    rep.error(
                        f"audio block (line {block.line}) in '{section.title}': "
                        "no track closes the Summary or Related articles",
                        rule="OL-W9",
                    )
            continue
        for part in _parts(section):
            trailing = _trailing_tracks(part)
            ends_in_track |= trailing < len(part)
            held = [
                block
                for top in part[:trailing]
                for block in walk([top])
                if _is_track(block)
            ]
            for block in held:
                rep.error(
                    f"audio block (line {block.line}) inside '{section.title}': a "
                    "track closes the section it practises, so move it to the end "
                    "of its H2 or H3 section",
                    rule="OL-W9",
                )
    if not ends_in_track:
        rep.error(
            "no track: end the body section each track practises with its audio "
            "block, and a track for the whole page the last body section, before "
            "the Summary",
            code="OL-A16",
        )


def _trailing_tracks(blocks: list[Block]) -> int:
    """Where the audio blocks that close ``blocks`` start."""
    end = len(blocks)
    while end and _is_track(blocks[end - 1]):
        end -= 1
    return end


def check_writing(rep, found, opening):
    """Building blocks first, then each example: its scene, a short note, its track.

    The app draws the model text from the track, so an example opens on a
    ``:::{scene}`` and shows no copy of the text. A scene stands nowhere else.

    Args:
        rep: The page's report.
        found: The article's H2 sections.
        opening: The blocks before the first H2.
    """
    spec = SPECS["types"]["writing"]
    limit = spec["example_note_max_words"]
    for block in walk(opening):
        if block.is_directive(SCENE):
            _misplaced_scene(rep, block)
    for section in found:
        if section.title == "Building blocks":
            check_building_blocks(rep, section, spec["building_blocks_max_rows"])
        if not section.title.startswith("Example: "):
            for block in section.walk():
                if block.is_directive(SCENE):
                    _misplaced_scene(rep, block)
            continue
        first = section.blocks[0] if section.blocks else None
        opens = first is not None and first.is_directive(SCENE)
        if not opens:
            rep.error(
                f"line {section.line}: '{section.title}' opens on ':::{{scene}}': "
                "one or two sentences on who writes to whom and why",
                code="OL-S105",
            )
        for block in walk(section.blocks[1:] if opens else section.blocks):
            if block.is_directive(SCENE):
                _misplaced_scene(rep, block)
        end = _trailing_tracks(section.blocks)
        if end == len(section.blocks):
            rep.error(
                f"line {section.line}: '{section.title}' ends in its track: put the "
                "audio block after the scene and its note",
                code="OL-A17",
            )
        before = section.blocks[:end]
        for block in walk(before):
            if _is_track(block):
                rep.error(
                    f"audio block (line {block.line}) inside '{section.title}': "
                    "the track closes the example, after the scene and its note",
                    code="OL-A18",
                )
        note = before[1:] if opens else before
        words = sum(
            word_count(plain(block.text)) for block in note if block.kind == "paragraph"
        )
        if words > limit:
            rep.error(
                f"line {section.line}: the note in '{section.title}' is {words} "
                f"words (maximum {limit})",
                code="OL-S55",
            )


def _misplaced_scene(rep, block):
    rep.error(
        f"line {block.line}: a scene opens an '## Example: ...' section and "
        "stands nowhere else in a writing article",
        code="OL-S106",
    )


def check_building_blocks(rep, section, most):
    """Building blocks holds the reusable frames, not the model text cut into rows."""
    rows = sum(len(block.rows) for block in section.walk() if block.kind == "table")
    if rows > most:
        rep.warn(
            f"line {section.line}: 'Building blocks' holds {rows} phrases (aim for "
            f"4 to {most}): give the frames the learner reuses, with ... for their "
            "own content, not the model text line by line",
            code="OL-S107",
        )


def _check_word_table(rep, table, ctype):
    """One word table: its columns, and which of them carry a translation.

    The first column holds the word with its translation stacked under it.
    Every other column either stacks a translation in each of its filled
    cells, as a noun's plural or an adjective's opposite does, or in none, as
    a verb's forms or an example sentence do. A cell is left empty where its
    form does not exist, and a row with no word in its first column has one
    in another.
    """
    where = f"table (line {table.line})"
    low, high = SPECS["types"][ctype]["word_table_columns"]
    if not low <= len(table.header) <= high:
        rep.error(
            f"{where}: the word table has {low} to {high} columns, found "
            f"{len(table.header)}",
            code="OL-S62",
        )
    for row in table.rows:
        first = row[0] if row else ""
        if not first.strip():
            if not any("{stack}`" in cell for cell in row[1:]):
                rep.error(
                    f"{where}: a row has no word: leave the first cell empty "
                    "only where the word has no such form, with the word and "
                    "its translation in another cell",
                    code="OL-S63",
                )
                break
            continue
        if "{stack}`" not in first:
            rep.error(
                f"{where}: '{plain(first)[:30]}' is not written with the stack role",
                code="OL-S64",
            )
            break
    for i, name in enumerate(table.header[1:], start=1):
        filled = [row[i] for row in table.rows if i < len(row) and row[i].strip()]
        stacked = sum("{stack}`" in cell for cell in filled)
        if 0 < stacked < len(filled):
            rep.error(
                f"{where}: column '{plain(name)}' stacks a translation in some "
                "cells and not in others: a column of words carries one in every "
                "cell, a column of forms or examples in none",
                code="OL-S65",
            )


def check_word_pack(rep, found, ctype):
    """The words holds the word tables, and then the pack's track.

    The words holds one table and then the track, and nothing else. A
    category with ``word_table_headings`` may split it into those H3s
    instead, each holding one table, as a topics pack does with Nouns, Verbs
    and Adjectives, with the track after the last table. The H3s keep the
    order the spec lists them in, and the first is required.
    """
    section = _section(found, "The words")
    if section is not None:
        headings = SPECS["types"][ctype].get("word_table_headings", [])
        h3s = [
            plain(block.text)
            for block in section.blocks
            if block.kind == "heading" and block.level == 3
        ]
        parts = _parts(section)
        if h3s:
            if parts[0]:
                rep.error(
                    f"line {section.line}: 'The words' holds its H3s and nothing "
                    "above them",
                    code="OL-S66",
                )
            for name in h3s:
                if name not in headings:
                    allowed = ", ".join(headings)
                    rep.error(
                        f"line {section.line}: H3 '{name}' under 'The words': "
                        f"its H3s are {allowed}",
                        code="OL-S67",
                    )
            if len(set(h3s)) != len(h3s):
                rep.error(
                    f"line {section.line}: 'The words' repeats an H3", code="OL-S68"
                )
            known = [name for name in h3s if name in headings]
            if known != sorted(known, key=headings.index):
                rep.error(
                    f"line {section.line}: the H3s under 'The words' run in the "
                    f"order {', '.join(headings)}",
                    code="OL-S69",
                )
            if headings and headings[0] not in h3s:
                rep.error(
                    f"line {section.line}: 'The words' splits into H3s, so it "
                    f"starts with '{headings[0]}'",
                    code="OL-S70",
                )
            parts = parts[1:]
        end = _trailing_tracks(parts[-1]) if parts else 0
        if not parts or end == len(parts[-1]):
            rep.error(
                f"line {section.line}: 'The words' ends in the pack's track, after "
                "its last table",
                code="OL-A19",
            )
        else:
            parts[-1] = parts[-1][:end]
        for i, part in enumerate(parts):
            where = f"'{h3s[i]}'" if h3s else "'The words'"
            kinds = [
                "table" if block.kind == "table" else "other"
                for block in without_table_notes(part)
            ]
            if kinds != ["table"]:
                rep.error(
                    f"line {section.line}: {where} holds one word table, its "
                    f"notes and the track after the last table, found "
                    f"{kinds.count('table')} table(s)"
                    + (" and other blocks" if "other" in kinds else ""),
                    code="OL-S71",
                )
        for block in section.walk():
            if block.kind == "table":
                _check_word_table(rep, block, ctype)


def word_table_words(found, spec) -> int | None:
    """The words of a pack's word tables, or None when the page has none.

    Each row is one word, and two when the table has a column named under
    ``pair_columns``, as an older adjective table with an Opposite column has.
    """
    section = _section(found, "The words")
    tables = [b for b in section.walk() if b.kind == "table"] if section else []
    if not tables:
        return None
    pairs = set(spec.get("pair_columns", ()))
    return sum(
        len(table.rows)
        * (2 if any(plain(cell) in pairs for cell in table.header) else 1)
        for table in tables
    )


def check_track_display(rep, found, ctype):
    """A pack whose spec sets ``track_display`` draws its track that way.

    A vocabulary pack's track sets ``:display: inline``, so its lines stand
    on the page under the table, read while they are heard.
    """
    wanted = SPECS["types"][ctype].get("track_display")
    if not wanted:
        return
    for section in found:
        for block in section.walk():
            if not block.is_directive("audio-examples"):
                continue
            display = options(block).get("display", "")
            if display != wanted:
                rep.error(
                    f"line {block.line}: the track of a {ctype} pack sets "
                    f"':display: {wanted}', found "
                    + (f"':display: {display}'" if display else "none"),
                    code="OL-A20",
                )


def check_pack(rep, found, ctype):
    check_word_pack(rep, found, ctype)
    check_track_display(rep, found, ctype)


CATEGORY_CHECKS = {
    "grammar": check_grammar,
    "how-to": check_how_to,
    "situations": check_situation,
    "vocabulary": lambda rep, found: check_pack(rep, found, "vocabulary"),
    "topics": lambda rep, found: check_pack(rep, found, "topics"),
}


def check_article(rep, body, fm, ctype, spec, context):
    """Hold an article to the frame and to its category.

    Args:
        rep: The page's report.
        body: The article's Markdown.
        fm: The front matter.
        ctype: The article's category.
        spec: The category's entry in ``specs.yml``.
        context: The article's ``language``, ``level``, ``workspace``,
            ``translation_headers`` and ``offset``, the lines above ``body``.

    Returns:
        The article's H2 sections.
    """
    blocks = parse(body, context["offset"])
    titles = [b for b in heading_blocks(blocks) if b.level == 1]
    title = plain(titles[0].text) if titles else ""
    opening, found = sections(blocks)
    if title:
        check_title(rep, title, ctype, spec, context.get("path"))
    if title and ctype == "how-to":
        check_how_to_title(rep, title)
    check_opening(rep, opening, fm, context["language"], context["level"], ctype)
    check_prerequisites_place(rep, opening, found, ctype)
    check_headings(rep, blocks, title)
    check_subtitles(rep, body, blocks, context["offset"])
    check_taught_in_prose(rep, blocks, taught_role(context["workspace"]))
    check_h3_places(rep, found, ctype)
    check_tables(rep, blocks, ctype, context["translation_headers"])
    check_prose(rep, blocks)
    check_section_order(rep, found, ctype, spec["sections"])
    check_culture_note_headings(rep, found)
    if spec.get("tracks_in_sections"):
        check_section_tracks(rep, found)
    check_related(rep, blocks, found)
    check_retired_boxes(rep, blocks, fm)
    if ctype == "writing":
        check_writing(rep, found, opening)
    else:
        CATEGORY_CHECKS[ctype](rep, found)
    if ctype == "situations":
        check_situation_opening(rep, opening, blocks)
    if ctype == "how-to" and context.get("path") is not None:
        check_situations_box(
            rep, opening, blocks, found, context["path"], context["workspace"]
        )
    lead = (
        opening[0]
        if opening and opening[0].kind == "paragraph" and not _no_lead(ctype)
        else None
    )
    check_terms(
        rep,
        blocks,
        title,
        load_terms(context["workspace"]),
        lead,
        context["workspace"],
    )
    if fm is not None and SIDEBAR_KEY in fm:
        rep.error(
            f"front matter has {SIDEBAR_KEY}: on-this-page navigation shows on "
            "every article",
            code="OL-F8",
        )
    return found


def check_index_sidebar(rep, fm):
    """On-this-page navigation is removed from every index page."""
    if fm is None or SIDEBAR_KEY not in fm:
        rep.error(
            f"front matter needs {SIDEBAR_KEY}: an index page has no on-this-page "
            "navigation",
            code="OL-F9",
        )


def toctree(blocks: list[Block]) -> tuple[list[str], bool] | None:
    """The entries of a page's first toctree and whether it is hidden.

    Args:
        blocks: The page's blocks.

    Returns:
        The entries as page names, and ``True`` when it is hidden, or None when
        the page has no toctree.
    """
    tree = next((b for b in blocks if b.is_directive("toctree")), None)
    if tree is None:
        return None
    entries = [
        _page(line.strip())
        for line in tree.text.splitlines()
        if line.strip() and not line.strip().startswith(":")
    ]
    return entries, "hidden" in options(tree)


def _check_cards_follow(rep, held, entries, where):
    """The cards link the toctree's entries, in its order."""
    linked = [_page(card.link) for card in cards(held)]
    if linked != entries:
        rep.error(
            f"{where}: the cards link the pages of the toctree, in its order: "
            f"{', '.join(entries)}",
            code="OL-I8",
        )


def _check_overview_toctree(rep, blocks):
    """An index with overview sections ends with its toctree, under a caption.

    A shown toctree after H2 sections would read as part of the last one, so
    its caption names the list. A hidden toctree draws nothing, so it may
    stand anywhere. Related articles is no overview: it closes the page after
    the toctree.
    """
    tree = next((b for b in blocks if b.is_directive("toctree")), None)
    h2s = [
        b
        for b in blocks
        if b.kind == "heading" and b.level == 2 and plain(b.text) != "Related articles"
    ]
    if tree is None or not h2s or "hidden" in options(tree):
        return
    if any(h2.line > tree.line for h2 in h2s):
        rep.error(
            f"line {tree.line}: the toctree goes at the end of the page, after "
            "the overview sections",
            code="OL-I9",
        )
    elif "caption" not in options(tree):
        rep.error(
            f"line {tree.line}: a toctree after overview sections has a "
            ":caption: that names the list of articles",
            code="OL-I10",
        )


def check_category_index(rep, body, offset=0, section=False):
    """A category index opens with one to three plain sentences.

    A section index (``ol.sections``) introduces a part of the Coursebook
    beside the levels, so its opening has no upper limit. It still opens with
    at least one sentence.

    The opening is the paragraphs before the first H2, or before the toctree
    when that comes first. After it the index may give an overview in H2
    sections, of prose, examples, tables and admonitions, and then its toctree,
    at the end of the page, with a ``:caption:``.

    A category index whose toctree lists subcategories hides it and shows a card
    for each. A flat category index, and a subcategory index, shows its toctree.
    """
    blocks = parse(body, offset)
    count = 0
    for block in blocks:
        if block.is_directive("toctree"):
            break
        if block.kind == "heading" and block.level == 2:
            break
        if block.kind == "paragraph":
            count += len(sentences(plain(block.text)))
    limit = COMMON["index_max_sentences"]
    if count < 1 or (count > limit and not section):
        rep.error(
            f"the page opens with {count} sentences before its first section or "
            f"toctree (it has 1 to {limit}): say what its articles have in common",
            code="OL-I11",
        )
    _check_overview_toctree(rep, blocks)
    found = toctree(blocks)
    if found is None:
        return
    entries, hidden = found
    if any(entry.endswith("/index") for entry in entries):
        if not hidden:
            rep.error(
                "the toctree lists subcategories: hide it with :hidden: and show a "
                "card for each subcategory",
                code="OL-I12",
            )
        _check_cards_follow(rep, blocks, entries, "the subcategories")
    else:
        if hidden:
            rep.error(
                "the toctree lists the articles: show it, without :hidden:, as the "
                "page's list of articles",
                code="OL-I13",
            )
        if cards(blocks):
            rep.error(
                "cards on an index of articles: its toctree is the list, which is "
                "shorter on a phone than a card for each article",
                code="OL-I14",
            )


def _bullets(rep, section, low, high, max_words, items=None):
    """The items of a section's list, checked for number and length.

    ``items`` stands in for the section's own list when the build draws it from
    the front matter.
    """
    if items is None:
        items = [
            item
            for block in section.blocks
            if block.kind == "list"
            for item in block.items
        ]
    if not low <= len(items) <= high:
        expected = f"{low}" if low == high else f"{low} to {high}"
        rep.error(
            f"line {section.line}: '{section.title}' has {len(items)} bullets "
            f"(it has {expected})",
            code="OL-I15",
        )
    for item in items:
        if word_count(plain(item)) > max_words:
            rep.error(
                f"line {section.line}: a bullet of '{section.title}' is "
                f"{word_count(plain(item))} words (maximum {max_words}): "
                f"'{plain(item)[:40]}'",
                code="OL-I16",
            )
    return items


def _section_words(section: Section) -> int:
    return sum(word_count(plain(text)) for _, text in prose(section.blocks))


def _expect_titles(rep, found, expected):
    titles = [section.title for section in found]
    if titles != expected:
        rep.error(
            "the sections are "
            f"{', '.join(repr(t) for t in expected)}, in that order, and no "
            f"others (found {', '.join(repr(t) for t in titles) or 'none'})",
            code="OL-I17",
        )


def _check_toctree_place(rep, blocks, h2s_before):
    """The toctree comes after the first ``h2s_before`` H2s of the page."""
    seen = 0
    for block in blocks:
        if block.is_directive("toctree"):
            if seen != h2s_before:
                rep.error(
                    f"the toctree comes after {h2s_before} H2 sections, found "
                    f"{seen} before it",
                    code="OL-I18",
                )
            return
        if block.kind == "heading" and block.level == 2:
            seen += 1


def _check_skills_front_matter(rep, fm, sections):
    """The level page's ``skills:`` list, and where the directive stands.

    Args:
        rep: The page's report.
        fm: The page's front matter.
        sections: The two sections that may draw skills.

    Returns:
        The skills when the page lists them soundly, else None.
    """
    if not fm or "skills" not in fm:
        for section in sections:
            if section and any(b.is_directive(SKILLS) for b in section.blocks):
                rep.error(
                    f"line {section.line}: the {SKILLS} directive draws the "
                    "front matter's 'skills:', and this page has none",
                    code="OL-I19",
                )
        if any(
            b.kind == "list" for section in sections if section for b in section.blocks
        ):
            rep.warn(
                "the level page lists its skills as bullets: move them into "
                "'skills:' in the front matter and draw them with the "
                f"{SKILLS} directive",
                code="OL-I20",
            )
        return None
    if problem := skills_list_problem(fm["skills"]):
        rep.error(f"front matter: {problem}", code="OL-I21")
        return None
    return fm["skills"]


def _drawn_texts(rep, section, kind, skills):
    """The texts the ``skills`` directive draws in a section, or None without it.

    Args:
        rep: The page's report.
        section: The section.
        kind: The kind of skill the section draws.
        skills: The page's skills, or None.

    Returns:
        The texts of ``kind``, in front-matter order. None means the section
        holds hand-written bullets, which are checked as they stand.
    """
    boxes = [b for b in section.blocks if b.is_directive(SKILLS)]
    if skills is not None and not boxes:
        rep.error(
            f"line {section.line}: '{section.title}' needs ':::{{{SKILLS}}} "
            f"{kind}': the page's skills are drawn from its front matter",
            code="OL-I22",
        )
        return None
    if not boxes:
        return None
    for box in boxes:
        if box.arg != kind:
            rep.error(
                f"line {box.line}: ':::{{{SKILLS}}} {box.arg}' under "
                f"'{section.title}': this section draws '{kind}'",
                code="OL-I23",
            )
    if any(b.kind == "list" for b in section.blocks):
        rep.error(
            f"line {section.line}: '{section.title}' has a hand-written list "
            "beside the skills directive: the text is written once, in the "
            "front matter",
            code="OL-I24",
        )
    return [s["text"] for s in skills or [] if s["kind"] == kind]


def check_level_index(rep, body, level, offset=0, fm=None):
    """The level overview page, part by part."""
    limits = SPECS["level_page"]
    blocks = parse(body, offset)
    titles = [b for b in heading_blocks(blocks) if b.level == 1]
    if titles and plain(titles[0].text) != level.upper():
        rep.error(
            f"the title of a level page is the bare level name, {level.upper()}",
            code="OL-I38",
        )
    opening, found = sections(blocks)
    lead = opening[0] if opening and opening[0].kind == "paragraph" else None
    words = word_count(plain(lead.text)) if lead else 0
    if not lead:
        rep.error(
            "the first thing under the title is the lead paragraph", code="OL-S29"
        )
    elif words > limits["lead_max_words"]:
        rep.error(
            f"line {lead.line}: lead paragraph is {words} words (maximum "
            f"{limits['lead_max_words']})",
            code="OL-I25",
        )
    _expect_titles(
        rep,
        found,
        [
            "What learners know",
            "What learners can do",
            "Categories",
            "Additional reading",
        ],
    )
    know = _section(found, "What learners know")
    can_do = _section(found, "What learners can do")
    skills = _check_skills_front_matter(rep, fm, [know, can_do])
    total = words
    for section, kind, bullets in (
        (know, "know", "know_bullets"),
        (can_do, "can", "can_do_bullets"),
    ):
        if not section:
            continue
        low, high = limits[bullets]
        drawn = _drawn_texts(rep, section, kind, skills)
        items = _bullets(rep, section, low, high, limits["bullet_max_words"], drawn)
        if kind == "can":
            for item in items:
                first = plain(item).split()[0] if plain(item) else ""
                if _NOT_BASE_FORM.search(first):
                    rep.error(
                        f"line {section.line}: the bullet '{plain(item)[:40]}' does "
                        "not start with a verb in its base form",
                        code="OL-I26",
                    )
        if drawn is None:
            total += _section_words(section)
        else:
            total += sum(word_count(plain(text)) for text in drawn)
    if total > limits["overview_max_words"]:
        rep.error(
            f"the lead and the two lists are {total} words together (maximum "
            f"{limits['overview_max_words']})",
            code="OL-I27",
        )
    _check_toctree_place(rep, blocks, 2)
    tree = toctree(blocks)
    if (categories := _section(found, "Categories")) and tree:
        _check_cards_follow(rep, categories.blocks, tree[0], f"line {categories.line}")
    reading = _section(found, "Additional reading")
    if reading:
        links = [
            target
            for block in reading.blocks
            if block.kind == "list"
            for item in block.items
            for target in link_targets(item)
        ]
        if not links:
            rep.error(
                f"line {reading.line}: 'Additional reading' has no links", code="OL-I28"
            )
        for target in links:
            if not target.startswith(("http://", "https://")):
                rep.error(
                    f"line {reading.line}: 'Additional reading' holds external "
                    f"links only, found {target}",
                    code="OL-I29",
                )


def _page(target: str) -> str:
    return target.lstrip("./").removesuffix(".md")


def _glossary_label(workspace: Path) -> str:
    """The glossary page's label, or the one it will have."""
    from ol.authoring.labels import label_index, label_of

    for label, names in label_index(workspace).items():
        if "glossary" in names:
            return label
    return label_of("glossary")


def check_introduction(rep, body, workspace: Path, offset=0):
    """The Introduction page, part by part."""
    limits = SPECS["introduction_page"]
    blocks = parse(body, offset)
    opening, found = sections(blocks)
    lead = opening[0] if opening and opening[0].kind == "paragraph" else None
    if not lead:
        rep.error(
            "the first thing under the title is the lead paragraph", code="OL-S29"
        )
    elif word_count(plain(lead.text)) > limits["lead_max_words"]:
        rep.error(
            f"line {lead.line}: lead is {word_count(plain(lead.text))} words "
            f"(maximum {limits['lead_max_words']})",
            code="OL-I30",
        )
    _expect_titles(
        rep, found, ["How the course works", "Levels", "Categories", "Where to start"]
    )
    _check_toctree_place(rep, blocks, 4)

    how = _section(found, "How the course works")
    if how and _section_words(how) > limits["how_max_words"]:
        rep.error(
            f"line {how.line}: 'How the course works' is {_section_words(how)} "
            f"words (maximum {limits['how_max_words']})",
            code="OL-I31",
        )

    levels = [lvl for lvl in LEVELS if (workspace / lvl / "index.md").is_file()]
    if section := _section(found, "Levels"):
        linked = [_page(card.link) for card in cards(section.blocks)]
        if linked != [f"{level}/index" for level in levels]:
            rep.error(
                f"line {section.line}: 'Levels' has a card for each level that "
                "exists, in order, each linking to its level page",
                code="OL-I32",
            )
    if section := _section(found, "Categories"):
        expected = [
            f"{level}/{category}/index"
            for category in MENU_CATEGORIES
            for level in levels[:1]
            if (workspace / level / category / "index.md").is_file()
        ]
        linked = [_page(card.link) for card in cards(section.blocks)]
        if linked != expected:
            rep.error(
                f"line {section.line}: 'Categories' has a card for each category "
                f"the first level has, linking in order to {', '.join(expected)}",
                code="OL-I33",
            )
    if section := _section(found, "Where to start"):
        low, high = limits["start_bullets"]
        items = _bullets(rep, section, low, high, limits["page_max_words"])
        if any(not link_targets(item) for item in items):
            rep.error(
                f"line {section.line}: every 'Where to start' bullet has a link",
                code="OL-I34",
            )
        glossary = _glossary_label(workspace)
        last = link_targets(items[-1]) if items else []
        if items and not any(
            _page(t) == "glossary" or t == f"#{glossary}" for t in last
        ):
            rep.error(
                f"line {section.line}: the last 'Where to start' bullet links to "
                f"the glossary, [...](#{glossary})",
                code="OL-I35",
            )
    total = sum(word_count(plain(text)) for _, text in prose(blocks))
    if total > limits["page_max_words"]:
        rep.error(
            f"the page is {total} words (maximum {limits['page_max_words']})",
            code="OL-I36",
        )
