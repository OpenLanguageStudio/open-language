"""French takes a no-break space at its punctuation, in the French a page teaches."""

from __future__ import annotations

from pathlib import Path

import pytest
from test_validate import ARTICLE, FIXTURE, errors

from ol.authoring.french import fault, learner_lines
from ol.authoring.validate import validate_file

SOURCE = FIXTURE.read_text(encoding="utf-8")
TRACK_LINE = "Der Hafen ist groß.\n: The harbour is big.\n"
NB = " "


def spacing(tmp_path: Path, text: str, code: str = "fr") -> list[str]:
    """The OL-S109 messages on the page, in a repository teaching ``code``."""
    errors(tmp_path, text)
    (tmp_path / "open-language.yml").write_text(
        f"language: French\nlanguage_code: {code}\n", encoding="utf-8"
    )
    report = validate_file(tmp_path / ARTICLE, tmp_path)
    return [f.message for f in report.findings if f.code == "OL-S109"]


def with_track_line(line: str, translation: str = "Really?") -> str:
    return SOURCE.replace(TRACK_LINE, f"{line}\n: {translation}\n", 1)


class TestFault:
    @pytest.mark.parametrize(
        "text",
        [
            f"Vraiment{NB}?",
            f"Bonjour{NB}!",
            f"Il dit{NB}: «{NB}Oui.{NB}» Puis il part.",
            "Il dit : « Oui. »",
            f"Tu viens{NB}; je reste.",
            f"Quoi{NB}?!",
            f"Attends…{NB}?",
            "Il est 10:30.",
            "Voir https://example.org.",
            "Une phrase sans ponctuation double.",
        ],
    )
    def test_spaced_french_passes(self, text):
        assert fault(text) is None

    @pytest.mark.parametrize(
        ("text", "found"),
        [
            ("Vraiment ?", "an ordinary space before '?'"),
            ("Vraiment?", "no space before '?'"),
            ("Bonjour !", "an ordinary space before '!'"),
            ("Il dit: oui.", "no space before ':'"),
            ("Tu viens ; je reste.", "an ordinary space before ';'"),
            (f"Il dit{NB}: « Oui.{NB}»", "an ordinary space after '«'"),
            (f"Il dit{NB}: «Oui.{NB}»", "no space after '«'"),
            (f"Il dit{NB}: «{NB}Oui. »", "an ordinary space before '»'"),
            (f"Il dit{NB}: «{NB}Oui.»", "no space before '»'"),
        ],
    )
    def test_a_missing_or_ordinary_space_is_found(self, text, found):
        assert fault(text).startswith(found)


class TestLearnerLines:
    def test_a_dialogue_line_leaves_out_its_slug_and_translation(self):
        body = (
            ":::{ol-examples}\n:mode: dialogue\n:presenters: lina, paul\n"
            "lina: Tu viens ?\n: Are you coming?\nlina:\n:::\n"
        )
        assert [text for _, text in learner_lines(body)] == ["Tu viens ?"]

    def test_a_box_role_keeps_its_text(self):
        body = ":::{ol-examples}\n{article}`Le` port est grand !\n: Big.\n:::\n"
        assert [text for _, text in learner_lines(body)] == ["Le port est grand !"]

    def test_taught_spans_are_read_and_prose_is_not(self):
        body = (
            "Note: say {fr}`Vraiment ?` to sound surprised.\n\n"
            "| {stack}`Ça va ? \\| How are you?` | Friends. |\n"
        )
        assert [text for _, text in learner_lines(body)] == ["Vraiment ?", "Ça va ?"]


class TestCheck:
    def test_a_track_line_with_an_ordinary_space_warns(self, tmp_path):
        before = spacing(tmp_path, SOURCE)
        after = spacing(tmp_path, with_track_line("Le port est grand ?"))
        found = [message for message in after if message not in before]
        assert len(found) == 1
        assert "an ordinary space before '?'" in found[0]
        assert "U+00A0" in found[0]
        assert found[0].startswith("line ")

    def test_a_track_line_with_a_no_break_space_passes(self, tmp_path):
        before = spacing(tmp_path, SOURCE)
        assert spacing(tmp_path, with_track_line(f"Le port est grand{NB}?")) == before

    def test_the_translation_is_not_read(self, tmp_path):
        before = spacing(tmp_path, SOURCE)
        text = with_track_line("Le port est grand.", "Is it big ? Yes !")
        assert spacing(tmp_path, text) == before

    def test_english_prose_is_not_read(self, tmp_path):
        before = spacing(tmp_path, SOURCE)
        text = SOURCE.replace("## Summary", "Note: this is English !\n\n## Summary", 1)
        assert spacing(tmp_path, text) == before

    def test_another_language_is_not_checked(self, tmp_path):
        text = with_track_line("Le port est grand ?")
        assert spacing(tmp_path, text, code="de") == []
