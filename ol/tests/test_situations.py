"""Situation pages and the how-to articles they name (ADR 2, ADR 6).

A situation page sits in a topics group, and its ``how-to:`` front matter
marks it. Each case breaks one rule of a finished situation, or of a how-to
article a situation names, and asserts the error it should raise.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_standard import FIXTURES, PATHS, errors, fixture, report, repository

from ol.authoring.situations import dialogue_lines
from ol.authoring.validate import infer_context, validate_file

SITUATION = "a1/topics/people-and-relationships/at-a-party.md"
HOW_TO = "a1/how-to/introduce-yourself.md"
WHEN = "## When to use it\n\n- Walking into a shop or an office.\n- Meeting a friend on the street.\n- Leaving a party.\n\n"
BOX = ":::{situations}\n:::\n\n"


BROKEN = {
    "no how-to list": (
        lambda s: s.replace("how-to:\n  - /a1/how-to/introduce-yourself.md\n", ""),
        "front matter has no 'how-to:' list",
    ),
    "four how-to links": (
        lambda s: s.replace(
            "  - /a1/how-to/introduce-yourself.md\n",
            "  - /a1/how-to/introduce-yourself.md\n" * 4,
        ),
        "names 4 articles (a situation names 1 to 3)",
    ),
    "a grammar page as a how-to link": (
        lambda s: s.replace(
            "/a1/how-to/introduce-yourself.md", "/a1/grammar/cases/nominativ.md", 1
        ),
        "is not a how-to article",
    ),
    "a how-to link that does not exist": (
        lambda s: s.replace(
            "/a1/how-to/introduce-yourself.md", "/a1/how-to/missing.md", 1
        ),
        "'a1/how-to/missing' does not exist",
    ),
    "a how-to link above the level": (
        lambda s: s.replace(
            "/a1/how-to/introduce-yourself.md", "/b1/how-to/introduce-yourself.md", 1
        ),
        "is above the situation's level",
    ),
    "an opening paragraph": (
        lambda s: s.replace(
            ":::{audio-examples}",
            "Roman says hello first.\n\n:::{audio-examples}",
            1,
        ),
        "a situation sets its scene in the lead and plays it in its track",
    ),
    "a how-to box with a body": (
        lambda s: s.replace(
            ":::{audio-examples}",
            ":::{how-to-links}\n- [](#a1-how-to-introduce-yourself)\n:::\n\n"
            ":::{audio-examples}",
            1,
        ),
        "the how-to-links box takes no options and no body",
    ),
    "a phrase table": (
        lambda s: s.replace(
            "## What to listen for\n\n",
            "## What to listen for\n\n"
            "| Phrase | Notes |\n|---|---|\n| {stack}`Hallo \\| Hi` | Casual. |\n\n",
        ),
        "a situation teaches nothing itself",
    ),
    "an examples box": (
        lambda s: s.replace(
            "## What to listen for\n\n",
            "## What to listen for\n\n"
            ":::{ol-examples}\n:presenters: lina\nHallo!\n: Hi!\n:::\n\n",
        ),
        "an examples box on a situation",
    ),
    "key points": (
        lambda s: s.replace(
            "## Related articles",
            ":::{admonition} Key points\n:class: note\n\n- Names.\n:::\n\n"
            "## Related articles",
        ),
        "a situation has no summary",
    ),
    "no listening points": (
        lambda s: s.replace(
            "## What to listen for\n\n- *Und du?* turns the question back, so the "
            "conversation keeps going.\n",
            "",
        ),
        "a situations article needs the section '## What to listen for'",
    ),
    "one listening point": (
        lambda s: s.replace(
            "- *Und du?* turns the question back, so the conversation keeps going.\n",
            "",
        ),
        "'What to listen for' has 1 bullets (it has 2 to 4)",
    ),
    "a listening point that teaches": (
        lambda s: s.replace(
            "- *Und du?* turns the question back",
            "- *Und du?* turns the question back " + "and " * 30,
        ),
        "words (maximum 30)",
    ),
    "a summary section": (
        lambda s: s.replace(
            "## Related articles", "## Summary\n\nNames.\n\n## Related articles"
        ),
        "'Summary' is not a section of a situations article",
    ),
    "an examples track": (
        lambda s: s.replace(
            ":mode: dialogue\n:presenters: lina, roman", ":presenters: lina"
        ),
        "a situation's track is a dialogue, correspondence, passage block, not examples",
    ),
    "a dialogue too short": (
        lambda s: s.replace(
            "roman: Ich komme aus Kiew. Ich wohne jetzt hier in Freiburg.\n"
            ": I'm from Kyiv. I live here in Freiburg now.\n"
            "lina: Ich auch, seit einer Woche.\n: Me too, for a week.\n",
            "",
        ),
        "the dialogue has 4 lines (a scene at A1 has 6 to 20)",
    ),
}


def situation_at_level(level: str, lines: int) -> str:
    """The situation fixture moved to ``level``, with a dialogue of ``lines`` lines."""
    text = fixture("situations")
    start = text.index("roman: Hallo! Ich bin Roman.")
    end = text.index(":::\n\n## What to listen for")
    speakers = ("roman", "lina")
    dialogue = "".join(
        f"{speakers[i % 2]}: Satz {i + 1}.\n: Sentence {i + 1}.\n" for i in range(lines)
    )
    text = text[:start] + dialogue + text[end:]
    return (
        text.replace("a1/topics/", f"{level}/topics/")
        .replace("(a1-topics-", f"({level}-topics-")
        .replace("german, a1,", f"german, {level},")
    )


def level_errors(root: Path, level: str, lines: int) -> list[str]:
    root.mkdir()
    repository(root)
    page = root / SITUATION.replace("a1/", f"{level}/", 1)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(situation_at_level(level, lines), encoding="utf-8")
    report = validate_file(page, root)
    return [m for lvl, m in report.items if lvl == "ERROR"]


DIALOGUE_LINES = {
    "a1": (6, 20),
    "a2": (6, 20),
    "b1": (6, 24),
    "b2": (6, 32),
}
"""The dialogue range at each level the course has."""


@pytest.mark.parametrize("level", DIALOGUE_LINES)
def test_a_dialogue_at_its_level_bounds_is_green(tmp_path, level):
    low, high = DIALOGUE_LINES[level]
    for lines in (low, high):
        found = level_errors(tmp_path / str(lines), level, lines)
        assert not [m for m in found if "the dialogue has" in m], found


@pytest.mark.parametrize("level", DIALOGUE_LINES)
def test_a_dialogue_outside_its_level_bounds_is_red(tmp_path, level):
    low, high = DIALOGUE_LINES[level]
    for lines in (low - 1, high + 1):
        found = level_errors(tmp_path / str(lines), level, lines)
        expected = (
            f"the dialogue has {lines} lines "
            f"(a scene at {level.upper()} has {low} to {high})"
        )
        assert any(expected in m for m in found), found


@pytest.mark.parametrize(
    ("page", "expected"),
    [
        ("a1/topics/people-and-relationships/at-a-party", (6, 20)),
        ("a2/topics/people-and-relationships/at-a-party", (6, 20)),
        ("b1/topics/work/a-job-interview", (6, 24)),
        ("b2/topics/work/asking-for-a-pay-rise", (6, 32)),
        ("c1/topics/society/a-radio-debate", (6, 40)),
        ("c2/topics/society/a-radio-debate", (6, 40)),
        ("topics/at-a-party", (6, 20)),
    ],
)
def test_the_dialogue_range_follows_the_level_in_the_path(page, expected):
    assert dialogue_lines(page) == expected


@pytest.mark.parametrize("case", BROKEN)
def test_a_broken_situation_is_red(tmp_path, case):
    breaker, expected = BROKEN[case]
    found = errors(tmp_path, "situations", breaker(fixture("situations")))
    assert any(expected in message for message in found), found


def _scene(text: str) -> str:
    """The situation fixture's track, from its opening to its closing fence."""
    start = text.index(":::{audio-examples}")
    end = text.index(":::\n\n## What to listen for") + 4
    return text[start:end]


def test_a_situation_may_have_two_versions_after_the_lead(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    formal = block.replace("at-a-party", "at-a-party-formal").replace(
        ":title: Auf einer Party", ":title: Auf einer Party (Sie)"
    )
    two = text.replace(block, f"{block}\n{formal}")
    assert errors(tmp_path, "situations", two) == []


def test_a_situation_may_set_its_scene_before_each_track(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    scene = ":::{scene}\nLina meets Tom at a friend's party.\n:::\n\n"
    assert errors(tmp_path, "situations", text.replace(block, scene + block)) == []


def test_the_how_to_links_box_stands_before_a_scene(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    scene = ":::{scene}\nLina meets Tom at a friend's party.\n:::\n\n"
    late = text.replace(block, scene + ":::{how-to-links}\n:::\n\n" + block)
    found = errors(tmp_path, "situations", late)
    assert any(
        "the how-to-links box stands straight after the lead" in m for m in found
    ), found


def test_the_scene_follows_the_lead_with_no_heading(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    found = errors(
        tmp_path, "situations", text.replace(block, f"### With *du*\n\n{block}")
    )
    assert any(
        "only the how-to-links box, a :::{scene} and the scene's audio blocks" in m
        for m in found
    ), found


def test_the_how_to_links_box_stands_before_the_scene(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    late = text.replace(block, f"{block}\n:::{{how-to-links}}\n:::\n")
    found = errors(tmp_path, "situations", late)
    assert any(
        "the how-to-links box stands straight after the lead" in m for m in found
    ), found


def test_a_scene_under_what_to_listen_for_is_red(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    moved = text.replace(block + "\n\n", "", 1).replace(
        "## What to listen for\n\n", f"## What to listen for\n\n{block}\n\n", 1
    )
    assert moved != text
    found = errors(tmp_path, "situations", moved)
    assert any("'What to listen for' is one list of bullets" in m for m in found), found


def test_a_situation_has_two_tracks_at_most(tmp_path):
    text = fixture("situations")
    block = _scene(text)
    heads = "\n".join(
        block.replace("at-a-party", f"at-a-party-{name}")
        for name in ("one", "two", "three")
    )
    found = errors(tmp_path, "situations", text.replace(block, heads))
    assert any("3 audio blocks (maximum 2)" in message for message in found), found


# The how-to side.


def how_to_repository(root: Path, *, named: bool, how_to: str) -> Path:
    repository(root)
    if named:
        page = root / SITUATION
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(fixture("situations"), encoding="utf-8")
    page = root / HOW_TO
    page.write_text(how_to, encoding="utf-8")
    return page


def how_to_errors(root: Path, *, named: bool, how_to: str) -> list[str]:
    page = how_to_repository(root, named=named, how_to=how_to)
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def with_box() -> str:
    return (
        fixture("how-to")
        .replace(WHEN, "")
        .replace("## Key phrases", BOX + "## Key phrases", 1)
    )


def test_a_how_to_article_no_situation_names_keeps_when_to_use_it(tmp_path):
    assert how_to_errors(tmp_path, named=False, how_to=fixture("how-to")) == []


def test_a_named_how_to_article_with_the_box_passes(tmp_path):
    assert how_to_errors(tmp_path, named=True, how_to=with_box()) == []


def test_a_named_how_to_article_keeping_when_to_use_it_is_red(tmp_path):
    found = how_to_errors(tmp_path, named=True, how_to=fixture("how-to"))
    assert any(
        "a1/topics/people-and-relationships/at-a-party names this article" in message
        for message in found
    ), found


def test_a_named_how_to_article_keeping_the_when_to_use_it_notice_is_red(tmp_path):
    notice = (
        ":::{admonition} When to use it\n:class: note\n"
        "- [Introduce yourself](#a1-how-to-introduce-yourself)\n:::\n\n"
    )
    found = how_to_errors(
        tmp_path, named=True, how_to=fixture("how-to").replace(WHEN, notice, 1)
    )
    assert any(
        "a1/topics/people-and-relationships/at-a-party names this article" in message
        for message in found
    ), found


def test_a_named_how_to_article_without_the_box_or_the_section_passes(tmp_path):
    bare = fixture("how-to").replace(WHEN, "")
    assert how_to_errors(tmp_path, named=True, how_to=bare) == []


def test_a_situation_without_the_box_passes(tmp_path):
    bare = fixture("situations").replace(":::{how-to-links}\n:::\n\n", "")
    assert errors(tmp_path, "situations", bare) == []


RELATED_SECTION = "\n## Related articles\n\n:::{related-articles}\n:::\n"


def retired(tmp_path, text: str, category: str = "how-to") -> list[tuple[str, str]]:
    return report(tmp_path, category, text).items


def test_a_box_on_a_page_without_related_warns(tmp_path):
    items = retired(tmp_path, with_box())
    assert any(lvl == "WARN" and "situations box is retired" in m for lvl, m in items)


@pytest.mark.parametrize(
    ("category", "text"),
    [
        ("how-to", lambda: with_box() + RELATED_SECTION),
        (
            "situations",
            lambda: fixture("situations").replace(
                ":::{audio-examples}",
                ":::{how-to-links}\n:::\n\n:::{audio-examples}",
                1,
            ),
        ),
    ],
)
def test_a_box_on_a_page_with_related_is_red(tmp_path, category, text):
    page = text()
    items = retired(tmp_path, page, category)
    assert any(lvl == "ERROR" and "box is retired" in m for lvl, m in items), items


def test_the_box_on_an_article_no_situation_names_is_red(tmp_path):
    found = how_to_errors(tmp_path, named=False, how_to=with_box())
    assert any("on an article no situation names" in m for m in found), found


def test_the_box_and_when_to_use_it_together_are_red(tmp_path):
    both = fixture("how-to").replace("## When to use it", BOX + "## When to use it", 1)
    found = how_to_errors(tmp_path, named=True, how_to=both)
    assert any("the box takes its place" in m for m in found), found


def test_a_how_to_article_with_neither_passes(tmp_path):
    neither = fixture("how-to").replace(WHEN, "")
    assert how_to_errors(tmp_path, named=False, how_to=neither) == []


def test_the_box_out_of_the_opening_is_red(tmp_path):
    late = (
        fixture("how-to").replace(WHEN, "").replace("## Summary", BOX + "## Summary", 1)
    )
    found = how_to_errors(tmp_path, named=True, how_to=late)
    assert any("the situations box stands in the opening" in m for m in found), found


@pytest.mark.parametrize(
    ("category", "box"), [("grammar", "situations"), ("how-to", "how-to-links")]
)
def test_each_box_belongs_to_its_category(tmp_path, category, box):
    text = fixture(category).replace(
        "## Summary", f":::{{{box}}}\n:::\n\n## Summary", 1
    )
    found = errors(tmp_path, category, text)
    assert any(f"{box} on this page" in m for m in found), found


def test_the_fixture_is_where_the_tests_expect_it():
    assert PATHS["situations"] == SITUATION
    assert (FIXTURES / "situations-article.md").is_file()


# Where a situation page lives and what marks it.


def test_a_topics_page_with_a_how_to_list_is_a_situation(tmp_path):
    repository(tmp_path)
    page = tmp_path / SITUATION
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(fixture("situations"), encoding="utf-8")
    assert infer_context(page, tmp_path)[2] == "situations"


def test_a_topics_page_without_a_how_to_list_is_a_pack(tmp_path):
    repository(tmp_path)
    page = tmp_path / "a1/topics/people-and-relationships/family-1.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(fixture("topics"), encoding="utf-8")
    assert infer_context(page, tmp_path)[2] == "topics"


def test_a_situation_in_topics_needs_no_running_number(tmp_path):
    found = report(tmp_path, "situations", fixture("situations"))
    assert not any(f.code == "OL-S87" for f in found.findings)


def test_a_situation_without_its_how_to_list_is_told_what_marks_it(tmp_path):
    text = fixture("situations").replace(
        "how-to:\n  - /a1/how-to/introduce-yourself.md\n", ""
    )
    found = errors(tmp_path, "situations", text)
    assert any(m.startswith("OL-F11") and "is a situation page" in m for m in found), (
        found
    )


def test_a_situation_track_is_a_topics_track_of_its_level(tmp_path):
    text = fixture("situations").replace(
        ":track: a1/topics/at-a-party", ":track: a1/situations/at-a-party"
    )
    items = report(tmp_path, "situations", text).items
    assert any(
        lvl == "WARN" and m.startswith("OL-A21") and "a1/topics/at-a-party" in m
        for lvl, m in items
    ), items


def test_a_situation_track_of_the_topics_category_passes(tmp_path):
    found = report(tmp_path, "situations", fixture("situations"))
    assert not any(f.code == "OL-A21" for f in found.findings)


def test_type_situations_checks_any_page_as_one(tmp_path):
    repository(tmp_path)
    page = tmp_path / "a1/topics/people-and-relationships/at-a-party.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(
        fixture("situations").replace(
            "how-to:\n  - /a1/how-to/introduce-yourself.md\n", ""
        ),
        encoding="utf-8",
    )
    found = validate_file(page, tmp_path, "situations")
    assert [f.code for f in found.findings if f.code == "OL-F11"] == ["OL-F11"]
    assert any("front matter has no 'how-to:' list: name" in m for _, m in found.items)


def test_a_how_to_article_named_by_a_situation_in_another_group_drops_when_to_use_it(
    tmp_path,
):
    repository(tmp_path)
    other = tmp_path / "a1/topics/daily-life/at-the-bakery.md"
    other.parent.mkdir(parents=True, exist_ok=True)
    other.write_text(fixture("situations"), encoding="utf-8")
    page = tmp_path / HOW_TO
    page.write_text(fixture("how-to"), encoding="utf-8")
    found = [m for lvl, m in validate_file(page, tmp_path).items if lvl == "ERROR"]
    assert any(
        m.startswith("OL-S100")
        and "a1/topics/daily-life/at-the-bakery names this article" in m
        for m in found
    ), found
