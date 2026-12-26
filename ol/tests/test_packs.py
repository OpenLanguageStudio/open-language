"""Topics is a category, and word packs hold their words under titles that count (ADR 4).

The vocabulary fixture is a finished series pack of 10 verbs, and the topics
fixture a pack of 20 nouns and verbs under Nouns and Verbs, to which a case
may add an Adjectives table. Both pass cleanly.
Each case changes the file name, the title, the word tables or the track and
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

VOCABULARY_TITLE = "# Regular verbs: Top 10\n"
TOPICS_TITLE = "# Family 1\n"
VOCABULARY_ROW = "| {stack}`hören \\| to hear` | hat gehört | hörte |\n"
TOPICS_ROW = "| {stack}`helfen \\| to help` | hat geholfen | half |\n"
NAMES = {"vocabulary": "regular-verbs-1", "topics": "family-1"}
SIZES = {"vocabulary": 10, "topics": 20}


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
    """The fixture with its words cut from the end, or grown after its last row."""
    text = fixture(category)
    last = VOCABULARY_ROW if category == "vocabulary" else TOPICS_ROW
    size = SIZES[category]
    if words < size:
        lines = text.split("\n")
        word_rows = [i for i, line in enumerate(lines) if line.startswith("| {stack}")]
        for i in reversed(word_rows[words - size :]):
            del lines[i]
        return "\n".join(lines)
    extra = "".join(
        f"| {{stack}}`wort{n} \\| word {n}` | hat gewortet | wortete |\n"
        for n in range(words - size)
    )
    return text.replace(last, last + extra, 1)


def track(category: str, lines: int) -> str:
    """The fixture with its track cut or grown to ``lines`` examples."""
    text = fixture(category)
    start = text.index("\n\n", text.index(":title-en:")) + 2
    end = text.index(":::\n", start)
    examples = [e.strip("\n") for e in text[start:end].split("\n\n") if e.strip()]
    examples = [
        f"{e.split(chr(10))[0][:-1]} {n}.\n: {e.split(chr(10))[1][2:]}"
        for n, e in enumerate(examples * 4)
    ][:lines]
    return text[:start] + "\n\n".join(examples) + "\n" + text[end:]


class TestTheCategory:
    def test_topics_is_the_last_category_after_vocabulary(self):
        assert CATEGORIES == (
            "how-to",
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
        a1__extra=page("a1-topics-family-1", "a1-vocabulary-food-1", "a1-how-to-thank"),
    )
    assert kinds(done, "a1/extra") == ["How to", "Vocabulary", "Topics"]


class TestPackSize:
    """Counts are for the reviewer: they warn, never fail."""

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_the_fixture_raises_nothing(self, tmp_path, category):
        report = pack(tmp_path, category, NAMES[category], fixture(category))
        assert not any("word list" in msg for _lvl, msg in report.items)

    @pytest.mark.parametrize("words", [5, 9, 11, 25])
    def test_a_series_pack_of_other_than_ten_warns(self, tmp_path, words):
        report = pack(
            tmp_path, "vocabulary", "regular-verbs-1", rows("vocabulary", words)
        )
        assert any(
            f"word list has {words} words: a pack holds 10" in msg
            for msg in findings(report, "WARN")
        )
        assert not any("word list" in msg for msg in findings(report, "ERROR"))

    @pytest.mark.parametrize("words", [15, 25])
    def test_a_topics_pack_of_fifteen_to_twenty_five_raises_nothing(
        self, tmp_path, words
    ):
        report = pack(tmp_path, "topics", "family-1", rows("topics", words))
        assert not any("word list" in msg for _lvl, msg in report.items)

    @pytest.mark.parametrize("words", [14, 26])
    def test_a_topics_pack_outside_fifteen_to_twenty_five_warns(self, tmp_path, words):
        report = pack(tmp_path, "topics", "family-1", rows("topics", words))
        assert any(
            f"word list has {words} words: a pack holds about 20 (15 to 25)" in msg
            for msg in findings(report, "WARN")
        )
        assert not any("word list" in msg for msg in findings(report, "ERROR"))

    def test_topics_count_nouns_and_verbs_together(self, tmp_path):
        text = fixture("topics").replace(TOPICS_ROW, "", 1)
        report = pack(tmp_path, "topics", "family-1", text)
        assert not any("word list" in msg for _lvl, msg in report.items)
        assert "### Nouns" in text and "### Verbs" in text

    @pytest.mark.parametrize("words", [5, 7, 9, 12, 21])
    def test_a_closed_set_holds_the_whole_set(self, tmp_path, words):
        cut = rows("vocabulary", words).replace(
            VOCABULARY_TITLE, "# Dative prepositions\n"
        )
        report = pack(tmp_path, "vocabulary", "dative-prepositions-1", cut)
        assert not any("word list" in msg for _lvl, msg in report.items)

    def test_a_closed_set_is_named_in_specs_not_in_code(self):
        assert "dative-prepositions" in SPECS["types"]["vocabulary"]["closed_sets"]
        assert "closed_sets" not in SPECS["types"]["topics"]

    def test_a_topic_named_like_a_closed_set_is_held_to_its_count(self, tmp_path):
        text = rows("topics", 7).replace(TOPICS_TITLE, "# Dative prepositions\n")
        report = pack(tmp_path, "topics", "dative-prepositions-1", text)
        assert any("word list has 7 words" in msg for msg in findings(report, "WARN"))

    def test_an_adjective_with_its_opposite_counts_two_words(self, tmp_path):
        report = pack(tmp_path, "vocabulary", "adjectives-1", ADJECTIVES)
        assert not any("word list" in msg for _lvl, msg in report.items), report.items
        one_short = ADJECTIVES.replace(ADJECTIVE_ROW, "", 1)
        report = pack(tmp_path, "vocabulary", "adjectives-1", one_short)
        assert any(
            "word list has 8 words" in msg for msg in findings(report, "WARN")
        ), report.items


class TestPackTrack:
    """A pack's track runs long: no maximum, and a warning under 20 lines."""

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    @pytest.mark.parametrize("lines", [20, 31, 60])
    def test_a_long_track_raises_nothing(self, tmp_path, category, lines):
        report = pack(tmp_path, category, NAMES[category], track(category, lines))
        assert not any("examples" in msg for _lvl, msg in report.items), report.items

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_short_track_warns_and_does_not_fail(self, tmp_path, category):
        report = pack(tmp_path, category, NAMES[category], track(category, 12))
        assert any(
            "12 examples (a pack's track runs long, 20 or more" in msg
            for msg in findings(report, "WARN")
        ), report.items
        assert not any("examples" in msg for msg in findings(report, "ERROR"))

    def test_another_category_keeps_its_track_limits(self):
        assert SPECS["common"]["max_audio_examples"] == 30
        assert "min_track_examples" not in SPECS["types"]["grammar"]


TOPICS_ADJECTIVES = "### Adjectives\n\n| Adjective | Example |\n|---|---|\n" + "".join(
    f"| {{stack}}`kalt{n} \\| cold` | Der Wind ist {{adj}}`kalt{n}`. |\n"
    for n in range(6)
)


def topics_with_adjectives(root: Path, table: str = "", base: str = "", text: str = ""):
    """Validate a topics pack with an Adjectives table, after Verbs unless ``text``."""
    if not text:
        text = base or fixture("topics")
        end = text.index("\n:::{audio-examples}")
        text = text[:end] + "\n" + table + text[end:]
    repository(root)
    (root / "conf.py").write_text('custom_roles = ["adj"]\n', encoding="utf-8")
    path = root / "a1" / "topics" / "family-1.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return validate_file(path, root)


ADJECTIVE_ROW = "| {stack}`lang \\| long` | {stack}`kurz \\| short` |\n"
ADJECTIVES = (
    fixture("vocabulary")
    .replace(VOCABULARY_TITLE, "# Adjectives: Top 10\n", 1)
    .replace(
        fixture("vocabulary")[
            fixture("vocabulary").index("| Infinitiv") : fixture("vocabulary").index(
                "\n:::{audio-examples}"
            )
        ],
        "| Adjective | Opposite |\n|---|---|\n"
        "| {stack}`groß \\| big` | {stack}`klein \\| small` |\n"
        "| {stack}`neu \\| new` | {stack}`alt \\| old` |\n"
        "| {stack}`gut \\| good` | {stack}`schlecht \\| bad` |\n"
        "| {stack}`viel \\| much` | {stack}`wenig \\| little` |\n" + ADJECTIVE_ROW,
        1,
    )
)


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

    def test_a_rank_suffix_is_left_out_of_the_title_word_count(self, tmp_path):
        title = "Common verbs with sein: 11 to 20"
        report = pack(
            tmp_path, "vocabulary", "regular-verbs-2", titled("vocabulary", title)
        )
        assert not any("OL-S1:" in msg for msg in findings(report, "ERROR")), (
            report.items
        )

    def test_a_long_name_before_the_ranks_is_still_too_long(self, tmp_path):
        title = "Very common verbs used with sein: 11 to 20"
        report = pack(
            tmp_path, "vocabulary", "regular-verbs-2", titled("vocabulary", title)
        )
        assert any("OL-S1:" in msg for msg in findings(report, "ERROR")), report.items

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
        assert "OL-S3: title 'Articles 1' has a number: a title carries none" in errors


@pytest.mark.parametrize(
    ("number", "expected"), [(1, "Top 10"), (2, "11 to 20"), (5, "41 to 50")]
)
def test_ranks_count_from_the_pack_number(number, expected):
    assert ranks(number, 10) == expected


def test_the_series_is_the_file_name_without_its_number():
    assert series(Path("two-way-prepositions-1.md")) == ("two-way-prepositions", 1)
    assert series(Path("family.md")) == ("family", None)


VERB_TABLE = """| Infinitiv | Präsens | Perfekt | Präteritum |
|---|---|---|---|
""" + "".join(
    f"| {{stack}}`nehmen{n} \\| to take` | nimmt | hat genommen | nahm |\n"
    for n in range(10)
)


def verb_pack() -> str:
    """The vocabulary fixture with a Präsens column, as an irregular series has."""
    text = fixture("vocabulary")
    start = text.index("| Infinitiv | Perfekt")
    end = text.index("\n\n:::{audio-examples}")
    return text[:start] + VERB_TABLE.rstrip("\n") + text[end:]


class TestPackPage:
    """A pack is its title, The words, its track and Related articles, with no lead."""

    def test_a_table_of_verb_forms_in_four_columns_passes(self, tmp_path):
        report = pack(tmp_path, "vocabulary", "irregular-verbs-1", verb_pack())
        assert findings(report, "ERROR") == []

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_the_sections_are_the_words_and_related_articles(self, category):
        headings = [
            part.get("heading") for part in SPECS["types"][category]["sections"]
        ]
        assert headings == ["The words", "Related articles"]

    def test_a_preposition_table_holds_an_example_sentence(self, tmp_path):
        text = fixture("vocabulary")
        start = text.index("| Infinitiv | Perfekt")
        end = text.index("\n\n:::{audio-examples}")
        table = (
            "| Preposition | Example |\n|---|---|\n"
            "| {stack}`durch \\| through` | Der Hund läuft {akk}`durch` den Garten. |\n"
            "| {stack}`für \\| for` | Die Blumen sind {akk}`für` dich. |"
        )
        text = (text[:start] + table + text[end:]).replace(
            VOCABULARY_TITLE, "# Accusative prepositions\n", 1
        )
        report = pack(tmp_path, "vocabulary", "accusative-prepositions-1", text)
        assert findings(report, "ERROR") == []

    def test_a_noun_with_no_singular_leaves_its_cell_empty(self, tmp_path):
        text = fixture("topics")
        assert "|  | {stack}`die Eltern" in text
        assert findings(pack(tmp_path, "topics", "family-1", text), "ERROR") == []

    def test_topics_may_hold_one_table_without_h3s(self, tmp_path):
        text = fixture("topics")
        start = text.index("\n### Verbs")
        end = text.index("\n:::{audio-examples}")
        text = (text[:start] + text[end:]).replace("### Nouns\n\n", "", 1)
        report = pack(tmp_path, "topics", "family-1", text)
        assert findings(report, "ERROR") == []

    def test_topics_may_add_an_adjectives_table_after_verbs(self, tmp_path):
        report = topics_with_adjectives(tmp_path, TOPICS_ADJECTIVES)
        assert findings(report, "ERROR") == [], report.items

    def test_adjectives_before_verbs_fails(self, tmp_path):
        text = fixture("topics")
        verbs = text.index("\n### Verbs")
        text = text[:verbs] + "\n" + TOPICS_ADJECTIVES.rstrip("\n") + text[verbs:]
        found = findings(topics_with_adjectives(tmp_path, text=text), "ERROR")
        assert any("run in the order Nouns, Verbs, Adjectives" in m for m in found)

    def test_adjective_rows_count_toward_the_topics_word_count(self, tmp_path):
        # 20 nouns and verbs and 6 adjectives make 26, above the band.
        report = topics_with_adjectives(tmp_path, TOPICS_ADJECTIVES)
        assert any(
            "word list has 26 words" in msg for msg in findings(report, "WARN")
        ), report.items
        trimmed = rows("topics", 14)
        report = topics_with_adjectives(tmp_path, TOPICS_ADJECTIVES, base=trimmed)
        assert not any("word list" in msg for _lvl, msg in report.items), report.items

    def test_hear_it_in_practice_in_a_heading_is_english(self, tmp_path):
        text = fixture("vocabulary").replace(
            "Sie hat ja gesagt.\n", "Wir sind in Berlin.\n", 1
        )
        found = findings(pack(tmp_path, "vocabulary", "regular-verbs-1", text), "ERROR")
        assert not any("in heading" in m for m in found), found

    def test_a_word_of_the_language_taught_in_any_other_heading_still_fails(
        self, tmp_path
    ):
        text = fixture("grammar")
        heading = next(line for line in text.splitlines() if line.startswith("## "))
        word = next(w for w in ("der", "den", "das", "die") if f"{w} " in text.lower())
        changed = text.replace(heading, f"{heading} {word}", 1)
        repository(tmp_path)
        path = tmp_path / "a1/grammar/articles/bestimmter-artikel.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(changed, encoding="utf-8")
        found = findings(validate_file(path, tmp_path), "ERROR")
        assert any(f"the word '{word}' in heading" in m for m in found), found

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_summary_fails(self, tmp_path, category):
        name = NAMES[category]
        text = fixture(category) + "\n## Summary\n\nThe words are nouns.\n"
        found = findings(pack(tmp_path, category, name, text), "ERROR")
        assert any(f"not a section of a {category} article" in m for m in found), found

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_pack_goes_straight_from_its_title_to_the_words(self, tmp_path, category):
        text = fixture(category)
        title = VOCABULARY_TITLE if category == "vocabulary" else TOPICS_TITLE
        assert f"{title}\n## The words" in text
        report = pack(tmp_path, category, NAMES[category], text)
        assert findings(report, "ERROR") == []
        assert not any("lead" in m for m in findings(report, "WARN"))

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    @pytest.mark.parametrize(
        "between",
        [
            "Ten of the most common regular verbs.",
            "The words.\n\nEach word is learned with its article.",
            ":::{admonition} Prerequisites\nThe present tense.\n:::",
        ],
        ids=["lead", "two paragraphs", "prerequisites"],
    )
    def test_anything_between_the_title_and_the_words_fails(
        self, tmp_path, category, between
    ):
        text = fixture(category).replace(
            "\n## The words", f"\n{between}\n\n## The words", 1
        )
        found = findings(pack(tmp_path, category, NAMES[category], text), "ERROR")
        assert any("nothing stands between them" in m for m in found), found
        assert not any("lead paragraph" in m for m in found), found

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_pack_title_need_not_use_a_keyword_in_prose(self, tmp_path, category):
        text = fixture(category)
        report = pack(tmp_path, category, NAMES[category], text)
        assert not any("html_meta.keywords" in m for m in findings(report, "ERROR"))

    def test_an_adjective_table_holds_an_example_sentence(self, tmp_path):
        text = fixture("vocabulary")
        start = text.index("| Infinitiv | Perfekt")
        end = text.index("\n\n:::{audio-examples}")
        table = "| Adjective | Example |\n|---|---|\n" + "".join(
            f"| {{stack}}`groß{n} \\| big` | Die Wohnung ist sehr {{adj}}`groß{n}`. |\n"
            for n in range(10)
        )
        text = (text[:start] + table.rstrip("\n") + text[end:]).replace(
            VOCABULARY_TITLE, "# Adjectives: Top 10\n", 1
        )
        repository(tmp_path)
        (tmp_path / "conf.py").write_text('custom_roles = ["adj"]\n', encoding="utf-8")
        path = tmp_path / "a1" / "vocabulary" / "adjectives-1.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        report = validate_file(path, tmp_path)
        assert findings(report, "ERROR") == []
        assert not any("words" in m and "10" in m for m in findings(report, "WARN"))

    def test_other_categories_keep_the_common_lead_and_opening_paragraph(self):
        assert SPECS["common"]["lead_min_words"] == 20
        for category in ("grammar", "how-to", "writing", "situations"):
            assert "no_lead" not in SPECS["types"][category]


HOEREN_NOTE = "¹ *Hören* is to hear, *zuhören* to listen to someone.\n"


class TestTableNotes:
    """A word table may mark a cell and explain it in a note under the table."""

    def test_a_vocabulary_pack_may_note_a_word_under_its_table(self, tmp_path):
        text = fixture("vocabulary").replace(
            VOCABULARY_ROW,
            VOCABULARY_ROW.replace("hörte |", "hörte¹ |") + "\n" + HOEREN_NOTE,
            1,
        )
        report = pack(tmp_path, "vocabulary", "regular-verbs-1", text)
        assert findings(report, "ERROR") == []

    def test_a_topics_pack_may_note_a_word_under_each_table(self, tmp_path):
        mark = "| {stack}`helfen \\| to help` | hat geholfen | half¹ |\n"
        text = (
            fixture("topics")
            .replace(TOPICS_ROW, mark + "\n¹ *Helfen* takes the dative.\n", 1)
            .replace(
                "the grandmothers` |\n",
                "the grandmothers`¹ |\n\n¹ The plural keeps the umlaut.\n",
                1,
            )
        )
        report = pack(tmp_path, "topics", "family-1", text)
        assert findings(report, "ERROR") == []

    def test_prose_under_the_table_is_still_refused(self, tmp_path):
        text = fixture("vocabulary").replace(
            VOCABULARY_ROW, VOCABULARY_ROW + "\nThese verbs are regular.\n", 1
        )
        report = pack(tmp_path, "vocabulary", "regular-verbs-1", text)
        assert any(m.startswith("OL-S71") for m in findings(report, "ERROR"))


class TestTrackDisplay:
    """A vocabulary or topics pack's track is always drawn inline on the page."""

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    @pytest.mark.parametrize(
        ("display", "found"),
        [("", "found none"), (":display: sheet\n", "found ':display: sheet'")],
    )
    def test_a_pack_track_not_drawn_inline_is_red(
        self, tmp_path, category, display, found
    ):
        text = fixture(category).replace(":display: inline\n", display, 1)
        errors = findings(pack(tmp_path, category, NAMES[category], text), "ERROR")
        assert any(
            m.startswith("OL-A20") and "sets ':display: inline'" in m and found in m
            for m in errors
        ), errors

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_a_pack_track_drawn_inline_passes(self, tmp_path, category):
        text = fixture(category)
        assert ":display: inline\n" in text
        errors = findings(pack(tmp_path, category, NAMES[category], text), "ERROR")
        assert errors == []

    def test_every_track_on_a_vocabulary_page_is_drawn_inline(self, tmp_path):
        text = fixture("vocabulary")
        start = text.index(":::{audio-examples}")
        end = text.index(":::\n", start + 4) + 4
        duplicate = (
            ":::{audio-examples}\n:track: a1/vocabulary/regular-verbs-1\n"
            ":duplicate:\n:::\n"
        )
        text = text[:end] + "\n" + duplicate + text[end:]
        errors = findings(
            pack(tmp_path, "vocabulary", "regular-verbs-1", text), "ERROR"
        )
        assert any(m.startswith("OL-A20") for m in errors), errors

    @pytest.mark.parametrize("category", ["vocabulary", "topics"])
    def test_the_pack_template_draws_its_track_inline(self, category):
        template = Path(f"ol/authoring/templates/{category}-article.md")
        text = (Path(__file__).parents[2] / template).read_text(encoding="utf-8")
        block = text[text.index(":::{audio-examples}") :]
        assert ":display: inline\n" in block[: block.index("\n\n") + 1]

    def test_a_situation_track_is_left_to_its_author(self):
        assert "track_display" not in SPECS["types"]["situations"]
