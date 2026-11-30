"""Topics is a category, and word packs hold 10 words under titles that count (ADR 4).

The vocabulary and topics fixtures are finished packs of 10 words that pass
cleanly. Each case changes the file name, the title or the word table and
asserts the finding it should raise, or that it raises none.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_menu import level_index, menu_errors, menu_repository, write
from test_related_section import course, kinds, page
from test_standard import fixture, repository
from typer.testing import CliRunner

from ol.authoring.menu import CATEGORY_NAMES, MENU_CATEGORIES
from ol.authoring.packs import ranks, series
from ol.authoring.specs_data import SPECS
from ol.authoring.validate import CATEGORIES, infer_context, validate_file
from ol.cli import app

VOCABULARY_TITLE = "# At the beach\n"
TOPICS_TITLE = "# Family 1\n"
VOCABULARY_ROW = "| {stack}`der Ball \\| ball` | die Bälle |\n"
TOPICS_ROW = "| {stack}`die Großmutter \\| grandmother` | die Großmütter |\n"


def pack(root: Path, category: str, name: str, text: str):
    """Validate ``text`` as the pack ``<category>/<name>.md`` of A1."""
    repository(root)
    path = root / "a1" / category / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return validate_file(path, root)


def findings(report, level: str) -> list[str]:
    return [msg for lvl, msg in report.items if lvl == level]


def titled(category: str, title: str) -> str:
    old = VOCABULARY_TITLE if category == "vocabulary" else TOPICS_TITLE
    return fixture(category).replace(old, f"# {title}\n", 1)


def rows(category: str, words: int) -> str:
    """The fixture with its word table cut or grown to ``words`` rows."""
    text = fixture(category)
    last = VOCABULARY_ROW if category == "vocabulary" else TOPICS_ROW
    if words < 10:
        lines = text.split("\n")
        start = lines.index("|---|---|") + 1
        del lines[start + words : start + 10]
        return "\n".join(lines)
    extra = "".join(
        f"| {{stack}}`das Wort{n} \\| word {n}` | Plural *die Wörter*. |\n"
        for n in range(words - 10)
    )
    return text.replace(last, last + extra, 1)


class TestTheCategory:
    def test_topics_is_the_sixth_category_after_vocabulary(self):
        assert CATEGORIES == (
            "how-to",
            "situations",
            "grammar",
            "writing",
            "vocabulary",
            "topics",
        )
        assert MENU_CATEGORIES == CATEGORIES

    def test_the_sidebar_names_it_topics(self):
        assert CATEGORY_NAMES["topics"] == "Topics"

    def test_a_page_under_topics_is_a_topics_article(self, tmp_path):
        repository(tmp_path)
        _ws, level, category = infer_context(
            tmp_path / "a1/topics/family-1.md", tmp_path
        )
        assert (level, category) == ("a1", "topics")

    def test_specs_give_topics_the_vocabulary_sections(self):
        types = SPECS["types"]
        assert types["topics"]["sections"] == types["vocabulary"]["sections"]

    def test_the_template_is_listed(self):
        result = CliRunner().invoke(app, ["templates"])
        assert "topics-article.md" in result.output


class TestTheMenu:
    def test_a_level_may_list_topics_after_vocabulary(self, tmp_path):
        repo = menu_repository(tmp_path)
        (repo / "a1/topics").mkdir()
        write(repo, "a1/topics/index.md", "# Topics\n")
        write(
            repo,
            "a1/index.md",
            level_index(
                "a1",
                "how-to/index",
                "grammar/index",
                "writing/index",
                "vocabulary/index",
                "topics/index",
            ),
        )
        assert menu_errors(repo) == {}

    def test_topics_before_vocabulary_is_red(self, tmp_path):
        repo = menu_repository(tmp_path)
        (repo / "a1/topics").mkdir()
        write(repo, "a1/topics/index.md", "# Topics\n")
        write(
            repo, "a1/index.md", level_index("a1", "topics/index", "vocabulary/index")
        )
        assert any(
            "'vocabulary/index' comes after 'topics/index'" in error
            for error in menu_errors(repo)["a1/index.md"]
        )

    def test_a_topics_index_is_titled_topics(self, tmp_path):
        repo = menu_repository(tmp_path)
        (repo / "a1/topics").mkdir()
        write(repo, "a1/topics/index.md", "# Word fields\n")
        assert any(
            "'Topics'" in error for error in menu_errors(repo)["a1/topics/index.md"]
        )


def test_related_articles_group_topics_after_vocabulary(tmp_path):
    done = course(
        tmp_path,
        a1__topics__family_1="# Family\n\nText.\n",
        a1__extra=page(
            "[/a1/topics/family-1, /a1/vocabulary/food-1, /a1/how-to/thank]"
        ),
    )
    assert kinds(done, "a1/extra") == ["How to", "Vocabulary", "Topics"]


class TestPackSize:
    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_ten_words_raise_nothing(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        report = pack(tmp_path, category, name, fixture(category))
        assert not any("word list" in msg for _lvl, msg in report.items)

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    @pytest.mark.parametrize("words", [11, 20])
    def test_more_than_ten_words_warn_and_do_not_fail(self, tmp_path, category, words):
        report = pack(tmp_path, category, "words-1", rows(category, words))
        assert any(
            f"word list has {words} words: a pack holds exactly 10" in msg
            for msg in findings(report, "WARN")
        )
        assert not any("word list" in msg for msg in findings(report, "ERROR"))

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    @pytest.mark.parametrize("words", [9, 21])
    def test_a_pack_outside_ten_to_twenty_still_fails(self, tmp_path, category, words):
        report = pack(tmp_path, category, "words-1", rows(category, words))
        assert any(
            f"word list has {words} words (a pack carries 10 to 20)" in msg
            for msg in findings(report, "ERROR")
        )

    @pytest.mark.parametrize("words", [5, 7, 9])
    def test_a_closed_set_holds_the_whole_set(self, tmp_path, words):
        text = titled("vocabulary", "Dative prepositions")
        report = pack(tmp_path, "vocabulary", "dative-prepositions-1", text)
        assert not any("word list" in msg for _lvl, msg in report.items)
        cut = rows("vocabulary", words).replace(
            VOCABULARY_TITLE, "# Dative prepositions\n"
        )
        report = pack(tmp_path, "vocabulary", "dative-prepositions-1", cut)
        assert not any("word list" in msg for _lvl, msg in report.items)

    def test_a_closed_set_over_twenty_words_fails(self, tmp_path):
        text = rows("vocabulary", 21).replace(
            VOCABULARY_TITLE, "# Dative prepositions\n"
        )
        report = pack(tmp_path, "vocabulary", "dative-prepositions-1", text)
        assert any(
            "word list has 21 words (a closed set carries at most 20)" in msg
            for msg in findings(report, "ERROR")
        )

    def test_a_closed_set_is_named_in_specs_not_in_code(self):
        assert "dative-prepositions" in SPECS["types"]["vocabulary"]["closed_sets"]
        assert "closed_sets" not in SPECS["types"]["topics"]

    def test_a_topic_named_like_a_closed_set_is_held_to_ten(self, tmp_path):
        text = rows("topics", 7).replace(TOPICS_TITLE, "# Dative prepositions\n")
        report = pack(tmp_path, "topics", "dative-prepositions-1", text)
        assert any("word list has 7 words" in msg for msg in findings(report, "ERROR"))


class TestPackTitle:
    @pytest.mark.parametrize(
        ("name", "title"),
        [
            ("regular-verbs-1", "Regular verbs: Top 10"),
            ("regular-verbs-2", "Regular verbs: 11 to 20"),
            ("regular-verbs-6", "Regular verbs: 51 to 60"),
            ("dative-prepositions-1", "Dative prepositions"),
            ("dative-prepositions-2", "Dative prepositions 2"),
            ("at-the-beach-1", "Beach words"),
        ],
    )
    def test_a_vocabulary_title_may_give_its_ranks(self, tmp_path, name, title):
        report = pack(tmp_path, "vocabulary", name, titled("vocabulary", title))
        assert not any("title" in msg for msg in findings(report, "ERROR"))

    @pytest.mark.parametrize(
        ("name", "title", "expected"),
        [
            ("regular-verbs-1", "Regular verbs: 11 to 20", "'Regular verbs: Top 10'"),
            ("regular-verbs-2", "Regular verbs: Top 10", "'Regular verbs: 11 to 20'"),
            ("regular-verbs-3", "Regular verbs: 20 to 30", "'Regular verbs: 21 to 30'"),
            ("dative-prepositions-1", "Dative prepositions: Top 10", "a closed set"),
            ("dative-prepositions-2", "Dative prepositions 3", "numbers this pack 2"),
            ("regular-verbs-2", "Regular verbs: 11-20", "carries only its ranks"),
            ("regular-verbs-2", "Regular verbs 2", "carries only its ranks"),
        ],
    )
    def test_a_vocabulary_title_that_miscounts_fails(
        self, tmp_path, name, title, expected
    ):
        report = pack(tmp_path, "vocabulary", name, titled("vocabulary", title))
        assert any(expected in msg for msg in findings(report, "ERROR")), report.items

    def test_a_topics_title_may_end_in_its_pack_number(self, tmp_path):
        report = pack(tmp_path, "topics", "family-2", titled("topics", "Family 2"))
        assert not any("title" in msg for msg in findings(report, "ERROR"))

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("Family 2", "numbers this pack 1"),
            ("Family: Top 10", "numbers this pack 1"),
            ("Family 1 and 2", "carries only its ranks"),
        ],
    )
    def test_a_topics_title_that_miscounts_fails(self, tmp_path, title, expected):
        report = pack(tmp_path, "topics", "family-1", titled("topics", title))
        assert any(expected in msg for msg in findings(report, "ERROR")), report.items

    def test_another_category_still_carries_no_number(self, tmp_path):
        text = fixture("grammar").replace("# Definite Articles", "# Articles 1", 1)
        repository(tmp_path)
        path = tmp_path / "a1/grammar/articles/artikel-1.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        errors = findings(validate_file(path, tmp_path), "ERROR")
        assert "title 'Articles 1' has a number: a title carries none" in errors


@pytest.mark.parametrize(
    ("number", "expected"), [(1, "Top 10"), (2, "11 to 20"), (5, "41 to 50")]
)
def test_ranks_count_from_the_pack_number(number, expected):
    assert ranks(number, 10) == expected


def test_the_series_is_the_file_name_without_its_number():
    assert series(Path("two-way-prepositions-1.md")) == ("two-way-prepositions", 1)
    assert series(Path("family.md")) == ("family", None)


VERB_TABLE = """| Infinitiv | Präsens | Präteritum | Perfekt |
|---|---|---|---|
""" + "".join(
    f"| {{stack}}`machen{n} \\| to do` | macht | machte | hat gemacht |\n"
    for n in range(10)
)


def verb_pack(category: str) -> str:
    """The fixture with its word table swapped for a four-column table of verb forms."""
    text = fixture(category)
    start = text.index("| Word | Plural |")
    end = text.index("\n\n:::{audio-examples}")
    return text[:start] + VERB_TABLE.rstrip("\n") + text[end:]


class TestPackPage:
    """A pack is its title, a one-sentence lead, The words and its track."""

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_table_of_verb_forms_in_four_columns_passes(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        report = pack(tmp_path, category, name, verb_pack(category))
        assert findings(report, "ERROR") == []

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_no_summary_is_needed(self, category):
        headings = [
            part.get("heading") for part in SPECS["types"][category]["sections"]
        ]
        assert headings == ["The words", "Related articles"]

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_summary_fails(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        text = fixture(category) + "\n## Summary\n\nThe words are nouns.\n"
        found = findings(pack(tmp_path, category, name, text), "ERROR")
        assert any(f"not a section of a {category} article" in m for m in found), found

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_an_opening_paragraph_after_the_lead_fails(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        text = fixture(category).replace(
            "\n## The words",
            "\nEach word is learned with its article.\n\n## The words",
            1,
        )
        found = findings(pack(tmp_path, category, name, text), "ERROR")
        assert any("no opening paragraph follows it" in m for m in found), found

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_short_lead_of_one_sentence_passes(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        lead = next(
            line for line in fixture(category).splitlines() if line.startswith("Ten ")
        )
        assert 8 <= len(lead.split()) < SPECS["common"]["lead_min_words"]
        assert (
            findings(pack(tmp_path, category, name, fixture(category)), "ERROR") == []
        )

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_lead_under_eight_words_warns(self, tmp_path, category):
        name = "at-the-beach-1" if category == "vocabulary" else "family-1"
        text = fixture(category)
        lead = next(line for line in text.splitlines() if line.startswith("Ten "))
        short = " ".join(lead.split()[:4]) + "."
        found = findings(
            pack(tmp_path, category, name, text.replace(lead, short)), "WARN"
        )
        assert any("(aim for 8 to 30)" in m for m in found), found

    def test_other_categories_keep_the_common_lead_and_opening_paragraph(self):
        assert SPECS["common"]["lead_min_words"] == 20
        for category in ("grammar", "how-to", "writing"):
            spec = SPECS["types"][category]
            assert "lead_words" not in spec and "no_opening_paragraph" not in spec
