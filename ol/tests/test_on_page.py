"""What a page promises elsewhere is on the page: box lines, keywords, descriptions.

The failing lines are real ones: the grammar fixture's second box gives a
sentence its track does not have, and its keywords list two phrases its text
never uses.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ol.authoring.on_page import check_keywords
from ol.authoring.validate import Report, validate_file
from ol.tests.test_validate import ARTICLE, FIXTURE, errors

#: Box lines of the fixture: one its track has, one it does not.
PLAYS = "{article}`Der` Hafen ist groß."
SILENT = "Das ist {article}`der` Hafen von Hamburg."
#: The fixture's keywords, and a real list that has two its text never uses.
KEYWORDS = "german, a1, grammar, definite article, der die das, gender, den"
WITH_UNUSED = (
    "german, german learning, a1, grammar, definite article, der die das, "
    "bestimmter artikel, gender, den"
)
UNUSED = ("german learning", "bestimmter artikel")


@pytest.fixture
def source() -> str:
    return FIXTURE.read_text(encoding="utf-8")


def with_keywords(source: str, keywords: str) -> str:
    assert f'keywords: "{KEYWORDS}"' in source
    return source.replace(f'keywords: "{KEYWORDS}"', f'keywords: "{keywords}"', 1)


def findings(tmp_path: Path, text: str, code: str, name: str = ARTICLE) -> list[str]:
    """The level and message of each finding of ``code`` on the page."""
    errors(tmp_path, text, name)
    report = validate_file(tmp_path / name, tmp_path)
    return [f"{level} {msg}" for level, msg in report.items if msg.startswith(code)]


# OL-W21: an examples box line is a line of a track on the page.


def test_a_box_line_the_track_lacks_is_warned_about(tmp_path, source):
    found = findings(tmp_path, source, "OL-W21")

    assert all(msg.startswith("WARN") for msg in found), found
    assert any(repr(SILENT) in msg for msg in found), found


def test_a_box_line_the_track_has_passes_whatever_its_roles_and_punctuation(
    tmp_path, source
):
    found = findings(tmp_path, source, "OL-W21")

    assert not any(repr(PLAYS) in msg for msg in found), found


def test_a_dialogue_box_line_is_said_by_the_presenter_it_names(tmp_path, source):
    box = (
        ":::{ol-examples}\n:mode: dialogue\n:presenters: emilia, deniz\n"
        "emilia: Wo ist der Bahnhof?\n: Where is the train station?\n"
        "deniz: Der Hafen ist groß.\n: The harbour is big.\n:::\n"
    )
    first = source.index(":::{ol-examples}")
    end = source.index("\n:::\n", first) + len("\n:::\n")
    text = source[:first] + box + source[end:]

    found = findings(tmp_path, text, "OL-W21")

    assert any("'Der Hafen ist groß.' is not a line deniz says" in m for m in found)
    assert not any("Wo ist der Bahnhof" in msg for msg in found), found


# OL-W29: every keyword appears on the page.


def test_a_keyword_the_page_never_uses_fails(tmp_path, source):
    found = findings(tmp_path, with_keywords(source, WITH_UNUSED), "OL-W29")

    assert [m.split("'")[1] for m in found] == list(UNUSED), found
    assert all(msg.startswith("ERROR") for msg in found), found


def test_a_keyword_in_a_table_cell_passes(tmp_path, source):
    text = with_keywords(source, "definite article, masculine, plural")

    assert findings(tmp_path, text, "OL-W29") == []


def test_a_keyword_broken_over_two_lines_passes(tmp_path, source):
    text = with_keywords(source, "fixed gender").replace(
        "Every noun has a fixed gender", "Every noun has a fixed\ngender", 1
    )

    assert findings(tmp_path, text, "OL-W29") == []


def test_a_keyword_in_the_target_title_passes(tmp_path, source):
    text = with_keywords(source, "to be").replace(
        "---\n(a1-grammar", "target-title: to be & to have\n---\n(a1-grammar", 1
    )

    assert findings(tmp_path, text, "OL-W29") == []


def keyword_findings(tmp_path: Path, page: str, ctype: str) -> list[str]:
    report = Report(tmp_path / page)
    fm = {"myst": {"html_meta": {"keywords": "german reflexive verbs"}}}
    check_keywords(
        report, fm, "# Reflexive verbs\n\nSich waschen.\n", Path(page), ctype
    )
    return [item[1] for item in report.items]


@pytest.mark.parametrize(
    ("page", "ctype"),
    [
        ("a1/vocabulary/reflexive-verbs-1.md", "vocabulary"),
        ("a1/topics/daily-life/morning-routine-1.md", "topics"),
    ],
)
def test_a_word_pack_is_exempt(tmp_path, page, ctype):
    assert keyword_findings(tmp_path, page, ctype) == []


@pytest.mark.parametrize(
    ("page", "ctype"),
    [
        ("a1/topics/daily-life/at-the-doctor.md", "situations"),
        ("a1/topics/index.md", "topics"),
        ("citizenship/questions/law.md", "topics"),
    ],
)
def test_a_situation_an_index_and_a_section_page_keep_the_rule(tmp_path, page, ctype):
    assert len(keyword_findings(tmp_path, page, ctype)) == 1


# OL-F5 and OL-F23: the description fits, and og:description is the description.


def test_a_long_description_on_an_index_page_fails(tmp_path, source):
    index = tmp_path / "a1/grammar/articles/index.md"
    errors(tmp_path, source)
    description = "A1 German grammar: " + "articles and their endings, " * 7
    index.write_text(
        f'---\nmyst:\n  html_meta:\n    description: "{description}"\n---\n'
        "(a1-grammar-articles-index)=\n# Articles\n\n"
        + "The three articles and their forms in every case. " * 6
        + "\n\n```{toctree}\nbestimmter-artikel\n```\n",
        encoding="utf-8",
    )

    found = [m for _, m in validate_file(index, tmp_path).items if "OL-F5" in m]

    assert len(found) == 1, found


def test_an_og_description_unlike_the_description_fails(tmp_path, source):
    text = source.replace(
        '"property=og:description": "A1 grammar: der, die, das.',
        '"property=og:description": "Der, die, das.',
        1,
    )

    found = findings(tmp_path, text, "OL-F23")

    assert len(found) == 1 and found[0].startswith("ERROR"), found


def test_an_og_description_equal_to_the_description_passes(tmp_path, source):
    assert findings(tmp_path, source, "OL-F23") == []
