"""Sentences a learner hears are held to a length and counted against word lists."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from test_validate import ARTICLE, FIXTURE, errors

from ol.authoring.learner_text import LearnerText, WordList
from ol.authoring.specs_data import SPECS
from ol.authoring.validate import validate_file
from ol.blocks import BlockReader

SOURCE = FIXTURE.read_text(encoding="utf-8")
CEILING = SPECS["common"]["track_sentence_max_words"]
# A sentence at the A1 ceiling, and one a word over it.
AT_CEILING = " ".join(["Der Hafen ist alt"] * 10).split()[: CEILING["a1"] - 1]
AT_CEILING = " ".join(AT_CEILING) + " Hafen."
LONG = "Ja, " + AT_CEILING
TRACK_LINE = "Der Hafen ist groß.\n: The harbour is big.\n"
BOX_LINE = "{article}`Der` Hafen ist groß.\n: The harbour is big.\n"
EVERY_WORD = "\n".join(sorted(set(re.findall(r"[^\W\d_]+", SOURCE))))


def codes(tmp_path: Path, text: str, name: str = ARTICLE) -> list[str]:
    """The codes of every finding on the page, written into a repository."""
    (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    errors(tmp_path, text, name)
    return [
        finding.code for finding in validate_file(tmp_path / name, tmp_path).findings
    ]


def wordlist(tmp_path: Path, level: str, text: str):
    path = tmp_path / "wordlists" / f"{level}.txt"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TestLearnerText:
    def test_a_sentence_ends_before_an_opening_question_mark(self):
        assert LearnerText.sentences("¿Cómo estás? ¡Muy bien!") == [
            "¿Cómo estás?",
            "¡Muy bien!",
        ]

    def test_a_german_closing_quote_ends_a_sentence(self):
        assert LearnerText.sentences("Sie sagt: „Ja.“ Er sagt: „Nein.“") == [
            "Sie sagt: „Ja.“",
            "Er sagt: „Nein.“",
        ]

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Vraiment\u00a0? Oui.", ["Vraiment\u00a0?", "Oui."]),
            ("Bonjour\u00a0! Ça va\u00a0?", ["Bonjour\u00a0!", "Ça va\u00a0?"]),
            (
                "Il dit\u00a0: «\u00a0Oui.\u00a0» Puis il part.",
                ["Il dit\u00a0: «\u00a0Oui.\u00a0»", "Puis il part."],
            ),
            (
                "Il dit\u00a0: «\u202fOui.\u202f» Puis il part.",
                ["Il dit\u00a0: «\u202fOui.\u202f»", "Puis il part."],
            ),
            (
                "Elle part. «\u00a0Au revoir\u00a0!\u00a0» dit-elle.",
                ["Elle part.", "«\u00a0Au revoir\u00a0!\u00a0» dit-elle."],
            ),
        ],
    )
    def test_french_typography_splits_where_a_sentence_ends(self, text, expected):
        assert LearnerText.sentences(text) == expected

    def test_a_french_abbreviation_does_not_end_a_sentence(self):
        assert len(LearnerText.sentences("Voici M. Dupont et MM. Martin.")) == 1

    def test_an_abbreviation_does_not_end_a_sentence(self):
        assert len(LearnerText.sentences("Ich mag Obst, z. B. Äpfel.")) == 1

    def test_a_full_stop_before_a_small_letter_does_not_end_a_sentence(self):
        assert len(LearnerText.sentences("Brot, Käse usw. und Wein.")) == 1

    def test_words_are_lower_case_letters_and_keep_apostrophes_and_hyphens(self):
        assert LearnerText.words("Wie geht’s? Schreib eine E-Mail um 8 Uhr.") == [
            "wie",
            "geht's",
            "schreib",
            "eine",
            "e-mail",
            "um",
            "uhr",
        ]

    def test_a_dialogue_box_leaves_out_its_slugs_and_translations(self):
        lines = [
            ":mode: dialogue",
            ":presenters: emilia, deniz",
            "emilia: Welchen {akk}`Käse` möchten Sie?",
            ": Which cheese would you like?",
            "deniz: Diesen Käse, bitte.",
            ": This cheese, please.",
        ]
        assert LearnerText.box_sentences(lines) == [
            "Welchen Käse möchten Sie?",
            "Diesen Käse, bitte.",
        ]

    def test_a_line_break_in_a_passage_ends_a_sentence(self):
        body = [
            "Betreff: Urlaub",
            "Sehr geehrter Herr Mehta,",
            "ich bin krank.",
            ": Re",
        ]
        options = {"track": "a1/writing/x", "mode": "passage", "presenters": "ana"}
        block = BlockReader().read("a1/writing/x", options, body)
        assert LearnerText.track_sentences(block) == [
            "Betreff: Urlaub",
            "Sehr geehrter Herr Mehta,",
            "ich bin krank.",
        ]

    def test_taught_words_are_the_phrase_side_of_each_stacked_pair(self):
        body = "| {stack}`Guten Morgen \\| Good morning` | Until noon. |\n"
        assert LearnerText.taught_words(body) == {"guten", "morgen"}


class TestLineLength:
    def test_the_fixture_has_no_long_line(self, tmp_path):
        assert "OL-A25" not in codes(tmp_path, SOURCE)

    def test_a_track_sentence_over_the_level_ceiling_warns(self, tmp_path):
        text = SOURCE.replace(TRACK_LINE, f"{LONG}\n: The harbour is big.\n", 1)
        assert "OL-A25" in codes(tmp_path, text)

    def test_a_box_sentence_over_the_level_ceiling_warns(self, tmp_path):
        text = SOURCE.replace(BOX_LINE, f"{LONG}\n: The harbour is big.\n", 1)
        assert "OL-A25" in codes(tmp_path, text)

    def test_a_long_translation_does_not_count(self, tmp_path):
        text = SOURCE.replace(TRACK_LINE, f"Der Hafen ist groß.\n: {LONG}\n", 1)
        assert "OL-A25" not in codes(tmp_path, text)

    def test_a_dialogue_line_does_not_count_its_presenter(self, tmp_path):
        box = (
            ":::{ol-examples}\n:mode: dialogue\n:presenters: emilia, deniz\n"
            f"emilia: {AT_CEILING}\n: The harbour is big.\n"
            "deniz: Ja.\n: Yes.\n:::\n\n## Summary"
        )
        text = SOURCE.replace("## Summary", box, 1)
        assert "OL-A25" not in codes(tmp_path, text)

    def test_a_higher_level_takes_a_longer_line(self, tmp_path):
        assert CEILING["a2"] > CEILING["a1"]
        text = SOURCE.replace(TRACK_LINE, f"{LONG}\n: The harbour is big.\n", 1)
        name = ARTICLE.replace("a1/", "a2/", 1)
        assert "OL-A25" not in codes(tmp_path, text, name)

    def test_a_level_without_a_ceiling_is_not_checked(self, tmp_path):
        endless = " ".join(["Der Hafen ist groß und"] * 10) + " alt."
        text = SOURCE.replace(TRACK_LINE, f"{endless}\n: The harbour is big.\n", 1)
        name = ARTICLE.replace("a1/", "b2/", 1)
        assert "b2" not in CEILING
        assert "OL-A25" not in codes(tmp_path, text, name)


class TestCoverage:
    def test_a_repository_without_a_list_gets_no_finding(self, tmp_path):
        assert "OL-A26" not in codes(tmp_path, SOURCE)

    def test_a_list_that_holds_every_track_word_gets_no_finding(self, tmp_path):
        wordlist(tmp_path, "a1", EVERY_WORD)
        assert "OL-A26" not in codes(tmp_path, SOURCE)

    def test_track_words_off_the_list_are_reported(self, tmp_path):
        wordlist(tmp_path, "a1", "# nothing listed yet\n")
        assert "OL-A26" in codes(tmp_path, SOURCE)

    def test_words_on_a_lower_levels_list_count(self, tmp_path):
        wordlist(tmp_path, "a1", EVERY_WORD)
        wordlist(tmp_path, "a2", "# nothing listed yet\n")
        assert "OL-A26" not in codes(tmp_path, SOURCE, ARTICLE.replace("a1/", "a2/"))

    def test_no_list_for_the_pages_level_gets_no_finding(self, tmp_path):
        wordlist(tmp_path, "a1", "# nothing listed yet\n")
        assert "OL-A26" not in codes(tmp_path, SOURCE, ARTICLE.replace("a1/", "a2/"))

    def test_words_the_page_stacks_count_as_known(self, tmp_path):
        wordlist(tmp_path, "a1", "# nothing listed yet\n")
        stacked = "".join(
            f"- {{stack}}`{word} | {word}`\n" for word in EVERY_WORD.split()
        )
        text = SOURCE.replace("## Summary", stacked + "\n## Summary", 1)
        assert "OL-A26" not in codes(tmp_path, text)

    @pytest.mark.parametrize(
        "line, covered",
        [("gehen, geht, ging, gegangen", "ging"), ("der Tisch", "tisch")],
    )
    def test_every_word_on_a_line_of_the_list_is_listed(self, tmp_path, line, covered):
        wordlist(tmp_path, "a1", f"# comment\n\n{line}\n")
        assert covered in WordList.load(tmp_path, "a1").words
