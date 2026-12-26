"""Repeated phrasings in English prose: "matters" (OL-W42), a count announced
before the things it counts (OL-W43) and the stock page lead (OL-W44)."""

from __future__ import annotations

import pytest

from ol.tests.test_standard import fixture, report

PROSE_LINE = "Strangers and customers get the formal greeting."
LEAD_LINE = (
    "Saying hello in German depends on the time of day and on how well the two "
    "people know each other."
)


def found(tmp_path, text: str, rule: str, level: str = "ERROR") -> list[str]:
    """The findings of ``rule`` at ``level`` on the how-to fixture given as ``text``."""
    return [
        m
        for lvl, m in report(tmp_path, "how-to", text).items
        if lvl == level and m.startswith(rule + ":")
    ]


def in_prose(sentence: str) -> str:
    return fixture("how-to").replace(PROSE_LINE, sentence, 1)


def as_lead(sentence: str) -> str:
    return fixture("how-to").replace(LEAD_LINE, sentence, 1)


@pytest.mark.parametrize(
    "sentence",
    [
        "Three things matter: the time of day, the place and the person.",
        "The article matters most.",
        "A traveller catches what matters: the flight and the gate.",
        "The fixed phrases matter more than original words.",
        "Strangers get the formal greeting, where it\nmatters most.",
    ],
)
def test_matters_as_a_verb_fails(tmp_path, sentence):
    assert found(tmp_path, in_prose(sentence), "OL-W42")


@pytest.mark.parametrize(
    "sentence",
    [
        "It does not matter which greeting comes first.",
        "The order doesn't matter here.",
        "No matter which greeting, a smile helps.",
        "The place of the verb is a separate matter.",
        "It is a matter of habit.",
        "Strangers get *Es ist egal, das matters nicht*.",
    ],
)
def test_matter_as_a_noun_or_negated_passes(tmp_path, sentence):
    assert found(tmp_path, in_prose(sentence), "OL-W42") == []


def test_matters_names_its_line(tmp_path):
    hits = found(tmp_path, in_prose("The article matters most."), "OL-W42")
    assert hits and hits[0].startswith("OL-W42: line ")


def test_matters_in_a_translation_line_passes(tmp_path):
    text = fixture("how-to").replace(
        ": Good day, Ms Weber.", ": It matters to me, Ms Weber.", 1
    )
    assert found(tmp_path, text, "OL-W42") == []


def test_a_bent_matters_passes(tmp_path):
    text = in_prose(
        "<!-- OL-W42 bent: the quoted sign says it -->\nThe article matters most."
    )
    assert found(tmp_path, text, "OL-W42") == []


@pytest.mark.parametrize(
    "sentence",
    [
        "Paying the bill takes one polite request and a few short answers.",
        "A thank-you note needs three things: what the thanks are for and a detail.",
        "Asking a favour means one clear question, one short reason and a thank you.",
        "The doctor needs three things: the pain, the place and the time.",
        "Ordering food takes only a few polite phrases.",
        "Declining an invitation takes four steps: thanks, the reason and a plan.",
        "Asking for permission mostly takes one\nquestion.",
    ],
)
def test_announcing_a_count_fails(tmp_path, sentence):
    assert found(tmp_path, in_prose(sentence), "OL-W43")


@pytest.mark.parametrize(
    "sentence",
    [
        "The apology is one sentence.",
        "Every number is a single word.",
        "Emily uses one sentence for the place and one for the weather.",
        "A question takes two words, with an accent.",
        "A stranger needs only a few words and a pointing hand.",
        "Each step is one short sentence.",
        "His own news takes four sentences.",
        "The plan for the evening takes three short sentences.",
        "The situation then takes one sentence.",
    ],
)
def test_a_plain_count_passes(tmp_path, sentence):
    assert found(tmp_path, in_prose(sentence), "OL-W43") == []


@pytest.mark.parametrize(
    "lead",
    [
        "To say hello in German, one short word is enough.",
        "To move or cancel an appointment in German, people give a short reason.",
        "Saying hello in German takes one word and a nod.",
        "Asking for directions in German needs a question and a landmark.",
        "Comparing things in German is mostly one ending and two small words.",
        "Ordering food in German, in a café or a bar, takes a few polite phrases.",
    ],
)
def test_the_stock_lead_is_warned_about(tmp_path, lead):
    hits = found(tmp_path, as_lead(lead), "OL-W44", level="WARN")
    assert hits and hits[0].startswith("OL-W44: line ")


@pytest.mark.parametrize(
    "lead",
    [
        LEAD_LINE,
        "A German greeting depends on the clock. To say hello in German, nod.",
        "To say hello in Spanish, one short word is enough.",
        "Shops and offices take *Guten Tag*. Friends get *Hallo*.",
        "Asking for help in German keeps a talk going when a word is new.",
    ],
)
def test_another_lead_is_not_warned_about(tmp_path, lead):
    assert found(tmp_path, as_lead(lead), "OL-W44", level="WARN") == []


def test_the_stock_lead_never_fails_a_page(tmp_path):
    text = as_lead("To say hello in German, one short word is enough.")
    assert found(tmp_path, text, "OL-W44", level="ERROR") == []


def test_the_stock_template_below_the_lead_is_not_warned_about(tmp_path):
    text = in_prose("To say hello in German, one short word is enough.")
    assert found(tmp_path, text, "OL-W44", level="WARN") == []
