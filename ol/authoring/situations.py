"""The rules that tie situation pages to how-to articles (ADR 2, ADR 6).

A situation page is a page type inside the Topics category: it lives in a
topics group, ``<level>/topics/<group>/<name>.md``, next to the word packs of
its field. Its ``how-to:`` front matter marks it, and that list names the
how-to articles it puts to use. The list is the only place the link is
written: the build draws it under Related articles on the situation and on
each how-to article it names. These checks hold both sides to the list.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from ol.authoring.components import WHEN_TO_USE
from ol.authoring.page import Block, Section, plain, walk, word_count
from ol.authoring.specs_data import SPECS
from ol.levels import LEVELS
from ol.workspace import held, page_path

SPEC = SPECS["types"]["situations"]
PAGE_TYPE = "situations"
"""The page type a situation page is checked as, with its rules in ``specs.yml``."""
HOME = "topics"
"""The category a situation page lives in."""
FRONT_MATTER_KEY = "how-to"
SITUATIONS_BOX = "situations"
HOW_TO_BOX = "how-to-links"


def front_matter(text: str) -> dict:
    """A page's front matter, or nothing when it has none or it does not parse.

    Args:
        text: The page's Markdown.

    Returns:
        The front matter as a dict.
    """
    text = text.lstrip("\ufeff")
    if not text.startswith("---"):
        return {}
    head, sep, _ = text[3:].partition("\n---")
    if not sep:
        return {}
    try:
        found = yaml.safe_load(head)
    except yaml.YAMLError:
        return {}
    return found if isinstance(found, dict) else {}


def _front_matter(path: Path) -> dict:
    """The front matter of the page at ``path``."""
    return front_matter(path.read_text(encoding="utf-8"))


def _name(link: str) -> str:
    """A front-matter link as a page name, such as ``a1/how-to/introduce-yourself``."""
    return link.strip().lstrip("/").removesuffix(".md")


def how_to_names(fm: dict | None) -> list[str] | None:
    """The how-to articles a situation's front matter names, or None without the key."""
    if not fm or FRONT_MATTER_KEY not in fm:
        return None
    value = fm[FRONT_MATTER_KEY]
    if not isinstance(value, list):
        return []
    return [_name(item) for item in value if isinstance(item, str)]


def in_home(parts: tuple[str, ...] | list[str] | None) -> bool:
    """Whether a page's path below the workspace is a page a situation may be.

    That is any page under ``<level>/topics/`` but an index.

    Args:
        parts: The page's path below the workspace, without ``.md``.
    """
    return bool(
        parts
        and len(parts) >= 3
        and parts[0] in LEVELS
        and parts[1] == HOME
        and parts[-1] != "index"
    )


def is_situation(parts, fm: dict | None) -> bool:
    """Whether a page is a situation page: under topics, with ``how-to:``.

    Args:
        parts: The page's path below the workspace, without ``.md``.
        fm: The page's front matter.
    """
    return in_home(parts) and isinstance(fm, dict) and FRONT_MATTER_KEY in fm


def situation_pages(workspace: Path | None) -> list[tuple[str, dict]]:
    """Every situation page in the workspace, with its front matter.

    Args:
        workspace: The language repository's root.

    Returns:
        Each page's name, such as ``a1/topics/people-and-relationships/at-a-party``,
        and its front matter, in course order.
    """
    if workspace is None:
        return []
    from ol import sections

    def read() -> list[tuple[str, dict]]:
        homes = [workspace / level / HOME for level in LEVELS]
        homes += [workspace / section for section in sections.declared(workspace)]
        found = []
        for home in homes:
            for path in sorted(home.rglob("*.md")):
                parts = path.relative_to(workspace).with_suffix("").parts
                checked = sections.as_level_path(parts, workspace)
                if not in_home(checked):
                    continue
                fm = _front_matter(path)
                if is_situation(checked, fm):
                    found.append(("/".join(parts), fm))
        return found

    return held(("situations", workspace.resolve()), read)


def situations_naming(workspace: Path | None, name: str) -> list[str]:
    """Every situation page in the workspace whose front matter names ``name``.

    Args:
        workspace: The language repository's root.
        name: A how-to article's page name, such as ``a1/how-to/introduce-yourself``.

    Returns:
        The situations' page names, in course order.
    """
    return [
        page
        for page, fm in situation_pages(workspace)
        if name in (how_to_names(fm) or [])
    ]


def check_how_to_front_matter(rep, fm: dict | None, path: Path, workspace: Path | None):
    """A situation names one to three how-to articles, at its level or below."""
    names = how_to_names(fm)
    low, high = SPEC["how_to_links"]
    example = "/a1/how-to/introduce-yourself.md"
    if names is None:
        rep.error(
            f"front matter has no '{FRONT_MATTER_KEY}:' list: name the how-to "
            f"articles the scene puts to use, such as '- {example}'",
            code="OL-F11",
        )
        return
    if not low <= len(names) <= high:
        rep.error(
            f"front matter '{FRONT_MATTER_KEY}:' names {len(names)} articles (a "
            f"situation names {low} to {high})",
            code="OL-F12",
        )
    from ol import sections

    parts = page_path(path, workspace) if workspace else None
    level = sections.level_of(parts, workspace)
    own = LEVELS.index(level) if level else None
    for name in names:
        bits = name.split("/")
        if len(bits) < 3 or bits[1] != "how-to" or bits[0] not in LEVELS:
            rep.error(
                f"front matter '{FRONT_MATTER_KEY}:' entry '{name}' is not a how-to "
                f"article: write it as {example}",
                code="OL-F13",
            )
            continue
        if workspace and not (workspace / f"{name}.md").is_file():
            rep.error(
                f"front matter '{FRONT_MATTER_KEY}:' entry '{name}' does not exist",
                code="OL-F14",
            )
        if own is not None and LEVELS.index(bits[0]) > own:
            rep.error(
                f"front matter '{FRONT_MATTER_KEY}:' entry '{name}' is above the "
                "situation's level: a scene puts to use what its level has taught",
                code="OL-F15",
            )


LISTEN = "What to listen for"
"""The section only a situation page has."""


def check_unmarked_situation(rep, body: str, offset: int = 0):
    """A topics page with a situation's section and no ``how-to:`` list.

    Without the list the page is checked as a word pack, so the author is
    told what marks a situation rather than left with the pack's errors.

    Args:
        rep: The page's report.
        body: The page's Markdown, without its front matter.
        offset: Lines above ``body`` in the file.
    """
    for number, line in enumerate(body.splitlines(), start=1 + offset):
        if line.strip() == f"## {LISTEN}":
            rep.error(
                f"line {number}: front matter has no '{FRONT_MATTER_KEY}:' list: a "
                f"page in topics with '{LISTEN}' is a situation page, and its "
                f"'{FRONT_MATTER_KEY}:' list marks it and names the how-to "
                "articles the scene puts to use, such as "
                "'- /a1/how-to/introduce-yourself.md'",
                code="OL-F11",
            )
            return


def _boxes(blocks: list[Block], name: str) -> list[Block]:
    return [block for block in walk(blocks) if block.is_directive(name)]


def _check_empty_box(rep, block: Block):
    if block.arg or block.children or block.text.strip():
        rep.error(
            f"line {block.line}: the {block.name} box takes no options and no "
            "body: the build writes its links from the situations' front matter",
            code="OL-S99",
        )


def check_situation_opening(rep, opening: list[Block], blocks: list[Block]):
    """After the lead come the how-to-links box, if there is one, and the scene.

    The scene is the page's audio blocks, which stand before the first H2, each
    of them after a ``:::{scene}`` where the page sets one. The lead itself is
    checked with every article's lead.
    """
    boxes = _boxes(blocks, HOW_TO_BOX)
    heard = False
    for block in opening[1:]:
        if block.is_directive("audio-examples") or block.is_directive("scene"):
            heard = True
        elif block.is_directive(HOW_TO_BOX) and heard:
            rep.error(
                f"line {block.line}: the {HOW_TO_BOX} box stands straight after "
                "the lead, before the scene",
                code="OL-S88",
            )
        elif not block.is_directive(HOW_TO_BOX):
            rep.error(
                f"line {block.line}: a situation sets its scene in the lead and "
                f"plays it in its track: only the {HOW_TO_BOX} box, a "
                ":::{scene} and the scene's audio blocks stand between the lead "
                "and the first H2",
                code="OL-S89",
            )
    if len(boxes) > 1:
        rep.error(
            f"line {boxes[1].line}: {len(boxes)} {HOW_TO_BOX} boxes (one only)",
            code="OL-S90",
        )
    for block in boxes:
        _check_empty_box(rep, block)


def check_retired_boxes(rep, blocks: list[Block], fm: dict | None):
    """The two boxes are retired: their links are drawn under Related articles.

    Args:
        rep: The page's report.
        blocks: The page's blocks.
        fm: The page's front matter.
    """
    has_related = (bool(fm) and "related" in fm) or any(
        block.is_directive("related-articles") for block in walk(blocks)
    )
    for name in (SITUATIONS_BOX, HOW_TO_BOX):
        for block in _boxes(blocks, name):
            message = (
                f"line {block.line}: the {name} box is retired: its links are "
                "drawn under Related articles, so remove the box"
            )
            if has_related:
                rep.error(message, code="OL-S91")
            else:
                rep.warn(message, code="OL-S92")


def check_situation(rep, found: list[Section]):
    """A situation shows a scene and teaches nothing itself."""
    for section in found:
        for block in section.walk():
            if block.kind == "table":
                rep.error(
                    f"table (line {block.line}): a situation teaches nothing "
                    "itself: phrases go in the how-to article it links",
                    code="OL-S93",
                )
            elif block.is_directive("ol-examples"):
                rep.error(
                    f"line {block.line}: an examples box on a situation: the "
                    "scene's lines are its examples, in its track after the lead",
                    code="OL-S94",
                )
            elif block.is_directive("admonition"):
                rep.error(
                    f"line {block.line}: the {block.arg} notice on a situation: a "
                    "situation has no summary and no list of mistakes",
                    code="OL-S95",
                )
    listen = next((s for s in found if s.title == LISTEN), None)
    if listen is None:
        return
    low, high = SPEC["listen_bullets"]
    lists = [block for block in listen.blocks if block.kind == "list"]
    items = [item for block in lists for item in block.items]
    if len(lists) != 1 or any(block.kind != "list" for block in listen.blocks):
        rep.error(
            f"line {listen.line}: 'What to listen for' is one list of bullets, "
            "and nothing else",
            code="OL-S96",
        )
    if not low <= len(items) <= high:
        rep.error(
            f"line {listen.line}: 'What to listen for' has {len(items)} bullets "
            f"(it has {low} to {high})",
            code="OL-S97",
        )
    limit = SPEC["listen_bullet_max_words"]
    for item in items:
        if word_count(plain(item)) > limit:
            rep.error(
                f"line {listen.line}: the bullet '{plain(item)[:40]}' is "
                f"{word_count(plain(item))} words (maximum {limit})",
                code="OL-S98",
            )


def track_address(page: str) -> str:
    """The address a situation page's track takes: ``<level>/topics/<file name>``.

    A situation's track is addressed like every topics track, by level,
    category and name, so the topics group the page sits in is not part of it.

    Args:
        page: The page's name, such as ``a1/topics/people-and-relationships/at-a-party``.
    """
    parts = page.split("/")
    return f"{parts[0]}/{HOME}/{parts[-1]}"


def dialogue_lines(page: str) -> tuple[int, int]:
    """The fewest and most lines a situation's dialogue has at the page's level.

    The level is the first part of the page's name, as in every address. A
    page with no level there takes the default range.

    Args:
        page: The page's name, such as ``b2/topics/work/asking-for-a-pay-rise``.
    """
    ranges = SPEC["dialogue_lines"]
    low, high = ranges.get(page.split("/")[0], ranges["default"])
    return low, high


def check_situation_track(rep, block, where: str):
    """A situation's track is a scene: a dialogue, correspondence or passage.

    It is addressed as a topics track of the page's level.
    """
    parts = block.page.split("/")
    if (
        len(parts) >= 3
        and parts[0] in LEVELS
        and (block.level != parts[0] or block.category != HOME)
    ):
        rep.warn(
            f"{where}: :track: {block.address} is not a {HOME} track of "
            f"{parts[0]}: a situation's track is {parts[0]}/{HOME}/<name>, "
            f"such as {track_address(block.page)}",
            code="OL-A21",
        )
    if block.mode not in SPEC["modes"]:
        rep.error(
            f"{where}: a situation's track is a {', '.join(SPEC['modes'])} block, "
            f"not {block.mode}",
            code="OL-A13",
        )
    if block.mode == "dialogue":
        low, high = dialogue_lines(block.page)
        if not low <= len(block.examples) <= high:
            at = f" at {parts[0].upper()}" if parts[0] in LEVELS else ""
            rep.error(
                f"{where}: the dialogue has {len(block.examples)} lines (a scene"
                f"{at} has {low} to {high})",
                code="OL-A14",
            )


def check_situation_tracks(rep, count: int):
    """A situation has one track, or two for two versions of one scene."""
    if count > SPEC["max_tracks"]:
        rep.error(
            f"{count} audio blocks (maximum {SPEC['max_tracks']}): a second block "
            "is a second version of the same scene, and a different scene is its "
            "own page",
            code="OL-A15",
        )


def check_situations_box(
    rep,
    opening: list[Block],
    blocks: list[Block],
    found: list[Section],
    path: Path,
    workspace: Path | None,
):
    """A how-to article's When to use it and the situations that name it.

    When to use it is the notice of that title, or on an older page the
    section. Once a situation names the article, the situations are drawn
    under Related articles and take its place. The retired box is allowed
    where it stood, in the opening, after the opening paragraph and any
    Prerequisites.
    """
    boxes = _boxes(blocks, SITUATIONS_BOX)
    parts = page_path(path, workspace) if workspace else None
    name = "/".join(parts) if parts else None
    naming = situations_naming(workspace, name) if name else []
    when = next((s for s in found if s.title == WHEN_TO_USE), None) or next(
        (b for b in walk(blocks) if b.is_directive("admonition", WHEN_TO_USE)), None
    )
    if naming and when and not boxes:
        rep.error(
            f"line {when.line}: {', '.join(naming)} names this article, so the "
            "situations are drawn under Related articles: remove 'When to use it'",
            code="OL-S100",
        )
    if boxes and workspace and not naming:
        rep.error(
            f"line {boxes[0].line}: the {SITUATIONS_BOX} box on an article no "
            f"situation names: keep '{WHEN_TO_USE}' until one does",
            code="OL-S101",
        )
    if boxes and when:
        rep.error(
            f"line {when.line}: 'When to use it' and the {SITUATIONS_BOX} box: the "
            "box takes its place, so remove When to use it",
            code="OL-S102",
        )
    if len(boxes) > 1:
        rep.error(
            f"line {boxes[1].line}: {len(boxes)} {SITUATIONS_BOX} boxes (one only)",
            code="OL-S103",
        )
    for block in boxes:
        _check_empty_box(rep, block)
        if not any(held is block for held in opening):
            rep.error(
                f"line {block.line}: the {SITUATIONS_BOX} box stands in the "
                "opening, after the opening paragraph and any Prerequisites",
                code="OL-S104",
            )
