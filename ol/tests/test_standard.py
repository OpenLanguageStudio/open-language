"""Every page standard rule must go red on a deliberately broken page.

Each category has a finished fixture article that passes. Each case breaks one
thing and asserts the error it should raise, so a rule that stops firing fails
here rather than in a content review.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from ol.authoring.labels import label_of
from ol.authoring.page import (
    parse,
    plain,
    sections,
    sentences,
    walk,
    word_count,
    written_cells,
)
from ol.authoring.specs_data import SPECS
from ol.authoring.validate import TEMPLATES_DIR, validate_file

FIXTURES = Path(__file__).parent / "fixtures"
PATHS = {
    "grammar": "a1/grammar/articles/bestimmter-artikel.md",
    "how-to": "a1/how-to/greetings.md",
    "writing": "a1/writing/email-formal-1.md",
    "vocabulary": "a1/vocabulary/regular-verbs-1.md",
    "situations": "a1/topics/people-and-relationships/at-a-party.md",
    "topics": "a1/topics/family-1.md",
}
LINK_TARGETS = [
    "a1/grammar/articles/unbestimmter-artikel.md",
    "a1/grammar/cases/nominativ.md",
    "a1/grammar/cases/akkusativ.md",
    "a1/grammar/other/nomen-genus-plural.md",
    "a1/how-to/introduce-yourself.md",
]
CONF = 'custom_roles = ["akk", "article"]\n'
WORDS_30 = " ".join(["word"] * 30) + "."


def fixture(category: str) -> str:
    return (FIXTURES / f"{category}-article.md").read_text(encoding="utf-8")


def repository(root: Path) -> Path:
    (root / "open-language.yml").write_text(
        "language: German\nlanguage_code: de\n", encoding="utf-8"
    )
    (root / "conf.py").write_text(CONF, encoding="utf-8")
    for target in LINK_TARGETS:
        page = root / target
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f"({label_of(target[:-3])})=\n# Page\n", encoding="utf-8")
    return root


def report(root: Path, category: str, text: str):
    repository(root)
    page = root / PATHS[category]
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return validate_file(page, root)


def errors(root: Path, category: str, text: str) -> list[str]:
    return [m for lvl, m in report(root, category, text).items if lvl == "ERROR"]


@pytest.mark.parametrize("category", PATHS)
def test_fixture_passes(tmp_path, category):
    assert errors(tmp_path, category, fixture(category)) == []


LEAD = (
    "The definite article is the German word for *the* and it changes with the "
    "gender of the noun: **der**, **die** or **das**."
)
EXPLANATION = "Every German noun has one of three genders"
H1 = "# Definite Articles\n"
SECTION = "## When to use *der*, *die*, *das*"


COMMON_MISTAKES = (
    ":::{admonition} Common mistakes\n:class: caution\n\n"
    "- *\\*Ich sehe der Mann.* → Ich sehe **den** Mann.\n:::\n"
)
NOTICE_IMPORTANT = ":::{important}\nThe plural is always *die*.\n:::\n\n"


def add_h2s(text: str, count: int) -> str:
    extra = "".join(f"## Topic number{chr(97 + i)}\n\nText.\n\n" for i in range(count))
    return text.replace(SECTION, extra + SECTION, 1)


GRAMMAR = {
    "something else before the first H2": (
        lambda s: s.replace("## The forms", "A third paragraph.\n\n## The forms", 1),
        "only a Prerequisites admonition",
    ),
    "Prerequisites before the lead": (
        lambda s: s.replace(
            H1, H1 + "\n:::{admonition} Prerequisites\n- [A](/a.md)\n:::\n", 1
        ),
        "first thing under the title",
    ),
    "Prerequisites in a section": (
        lambda s: s.replace(
            "## Summary",
            ":::{admonition} Prerequisites\n- [A](/a.md)\n:::\n\n## Summary",
            1,
        ),
        "Prerequisites go after",
    ),
    "two titles": (lambda s: s + "\n# Another\n", "exactly one H1"),
    "long title": (
        lambda s: s.replace(H1, "# The Definite Articles Of German Nouns\n", 1),
        "is 6 words",
    ),
    "number in the title": (
        lambda s: s.replace(H1, "# Definite Articles 2\n", 1),
        "has a number",
    ),
    "an H4": (
        lambda s: s.replace("## Summary", "#### Deep\n\n## Summary", 1),
        "only H1, H2 and H3",
    ),
    "H3 in a closing section": (
        lambda s: s.replace("## Summary\n", "## Summary\n\n### Points\n", 1),
        "has no H3 there",
    ),
    "long heading": (
        lambda s: s.replace(
            SECTION, "## One two three four five six seven eight nine", 1
        ),
        "is 9 words",
    ),
    "number in a heading": (
        lambda s: s.replace(SECTION, "## The 3 articles", 1),
        "has a number",
    ),
    "closing punctuation": (
        lambda s: s.replace(SECTION, "## When to use them?", 1),
        "ends in punctuation",
    ),
    "heading addresses the reader": (
        lambda s: s.replace(SECTION, "## What your article does", 1),
        "addresses the reader",
    ),
    "heading repeats its parent": (
        lambda s: s.replace(SECTION, "## Definite articles", 1),
        "repeats the heading above it",
    ),
    "German word not in italics": (
        lambda s: s.replace(SECTION, "## When to use der", 1),
        "'der'",
    ),
    "six columns": (
        lambda s: s.replace(
            "## Summary", "| a | b | c | d | e | f |\n|-|-|-|-|-|-|\n\n## Summary", 1
        ),
        "6 columns",
    ),
    "German and English columns": (
        lambda s: s.replace(
            "## Summary", "| German | English |\n|-|-|\n| a | b |\n\n## Summary", 1
        ),
        "'English' is a column for the translation",
    ),
    "long sentence": (
        lambda s: s.replace(
            "## Summary", " ".join(["word"] * 26) + ".\n\n## Summary", 1
        ),
        "sentence of 26 words",
    ),
    "long description": (
        lambda s: s.replace(
            'description: "A1 grammar: der, die, das.',
            f'description: "{"word " * 40}',
            1,
        ),
        "html_meta.description is",
    ),
    "one body section": (
        lambda s: s[: s.index("## When to use")] + "\n" + s[s.index("## Summary") :],
        "at least 2 sections",
    ),
    "summary before a body section": (
        lambda s: (
            s.replace("## Summary", "## Temp", 1)
            .replace("## Accusative: *der* becomes *den*", "## Summary", 1)
            .replace("## Temp", "## Accusative: *der* becomes *den*", 1)
        ),
        "out of order",
    ),
    "section after related articles": (
        lambda s: s + "\n## More\n\nText.\n",
        "out of order",
    ),
    "audio section without a block": (
        lambda s: s.replace("## Summary", "## Temp", 1).replace(
            ":::{audio-examples}", ":::{note}", 1
        ),
        "needs >= 1 audio-examples",
    ),
    "empty related articles": (
        lambda s: s[: s.index("## Related articles")] + "## Related articles\n",
        "one label on each line",
    ),
    "prose in related articles": (
        lambda s: s.replace(
            "## Related articles\n\n", "## Related articles\n\nSome words.\n\n", 1
        ),
        "holds only :::{related-articles}",
    ),
    "common mistakes in an earlier section": (
        lambda s: s.replace(
            "## Accusative: *der* becomes *den*",
            COMMON_MISTAKES + "\n## Accusative: *der* becomes *den*",
            1,
        ),
        "Common mistakes stand in the last body section or in the Summary",
    ),
    "summary without key points": (
        lambda s: s.replace(":::{admonition} Key points", ":::{admonition} Notes", 1),
        "the Summary holds a ':::{admonition} Key points' notice",
    ),
    "two important notices in the summary": (
        lambda s: s.replace(
            "## Related articles", NOTICE_IMPORTANT * 2 + "## Related articles", 1
        ),
        "a second 'important' in the Summary",
    ),
    "a track in the summary": (
        lambda s: s.replace(
            "## Related articles",
            SECTION_TRACK.format(category="grammar", track="other")
            + "## Related articles",
            1,
        ),
        "no track closes the Summary or Related articles",
    ),
    "four examples in a section": (
        lambda s: s.replace(
            "Sie liest {akk}`das` Buch.",
            "Wir nehmen {akk}`die` Tram.\n: We take the tram.\n\n"
            "Sie liest {akk}`das` Buch.",
            1,
        ),
        "4 inline examples",
    ),
    "on-this-page navigation removed": (
        lambda s: s.replace("---\n", "---\nhtml_theme.sidebar_secondary.remove:\n", 1),
        "shows on every article",
    ),
}


GRAMMAR_WARNINGS = {
    "short lead": (lambda s: s.replace(LEAD, "Short lead.", 1), "lead paragraph is 2"),
    "long lead": (
        lambda s: s.replace(LEAD, "der " + "word " * 55, 1),
        "lead paragraph is 56",
    ),
    "lead of three sentences": (
        lambda s: s.replace(LEAD, f"{LEAD} A second one here. A third one here.", 1),
        "lead paragraph is 3 sentences",
    ),
    "long opening paragraph": (
        lambda s: s.replace(EXPLANATION, "word " * 125 + EXPLANATION, 1),
        "opening paragraph is",
    ),
    "long opening": (
        lambda s: s.replace(LEAD, "der " + "word " * 45 + ".", 1).replace(
            EXPLANATION, "word " * 90 + EXPLANATION, 1
        ),
        "words together",
    ),
    "eight H2": (lambda s: add_h2s(s, 3), "8 H2"),
    "seven H3": (
        lambda s: s.replace(
            SECTION,
            SECTION + "\n\n" + "".join("### Part\n\nText.\n\n" for _ in range(7)),
            1,
        ),
        "7 H3",
    ),
    "long paragraph": (
        lambda s: s.replace("## Summary", "One here. " * 6 + "\n\n## Summary", 1),
        "paragraph of 6 sentences",
    ),
    "sections past the limit": (lambda s: add_h2s(s, 3), "6 'other sections'"),
}
"""Counts are for the reviewer: past them a page warns and still passes."""


@pytest.mark.parametrize("case", GRAMMAR_WARNINGS, ids=list(GRAMMAR_WARNINGS))
def test_counts_past_their_limits_warn(tmp_path, case):
    breaker, expected = GRAMMAR_WARNINGS[case]
    source = fixture("grammar")
    broken = breaker(source)
    assert broken != source, "the mutation did not change the fixture"
    found = report(tmp_path, "grammar", broken).items
    assert any(lvl == "WARN" and expected in msg for lvl, msg in found), found
    assert not any(lvl == "ERROR" and expected in msg for lvl, msg in found)


def test_a_short_opening_paragraph_passes(tmp_path):
    source = fixture("grammar")
    para = next(p for p in source.split("\n\n") if p.startswith(EXPLANATION))
    short = source.replace(para, "Every German noun has a gender.", 1)
    assert short != source
    assert errors(tmp_path, "grammar", short) == []


@pytest.mark.parametrize("case", GRAMMAR, ids=list(GRAMMAR))
def test_broken_grammar_article_is_red(tmp_path, case):
    breaker, expected = GRAMMAR[case]
    source = fixture("grammar")
    broken = breaker(source)
    assert broken != source, "the mutation did not change the fixture"
    found = errors(tmp_path, "grammar", broken)
    assert any(expected in msg for msg in found), found


HOW_TO = {
    "title opens on an -ing word": (
        lambda s: s.replace("# Greet someone", "# Greeting someone", 1),
        "write the verb in its base form",
    ),
    "title opens on no verb": (
        lambda s: s.replace("# Greet someone", "# The greetings", 1),
        "so it opens on a verb",
    ),
    "phrases not grouped": (
        lambda s: s.replace("### Saying hello\n", "", 1).replace(
            "### Saying goodbye\n", "", 1
        ),
        "under H3 group names",
    ),
    "H3 outside Key phrases": (
        lambda s: s.replace("## Formal or casual\n", "## Formal or casual\n\n### A\n"),
        "has no H3 there",
    ),
    "three columns under Key phrases": (
        lambda s: s.replace(
            "| Phrase | Notes |\n|---|---|\n",
            "| Phrase | Notes | Use |\n|---|---|---|\n",
            1,
        ),
        "3 columns under 'Key phrases'",
    ),
    "long culture note": (
        lambda s: s.replace(
            "Regional greetings such", f"{WORDS_30} {WORDS_30} {WORDS_30} Regional", 1
        ),
        "the culture note is 107 words (maximum 80)",
    ),
    "four culture notes": (
        lambda s: s.replace(
            "## Formal or casual\n",
            "## Formal or casual\n\n" + ":::{culture-note}\nA note.\n:::\n\n" * 3,
            1,
        ),
        "4 culture notes (maximum 3)",
    ),
    "culture note with a title": (
        lambda s: s.replace(":::{culture-note}", ":::{culture-note} Greetings", 1),
        "a culture note takes no title and no options",
    ),
    "notice inside a culture note": (
        lambda s: (
            s.replace(
                "Regional greetings such",
                ":::{tip}\nA tip.\n:::\n\nRegional greetings such",
                1,
            )
            .replace(":::{culture-note}", "::::{culture-note}", 1)
            .replace(
                "the time of day.\n:::\n\n:::{audio-examples}",
                "the time of day.\n::::\n\n:::{audio-examples}",
                1,
            )
        ),
        "a notice holds another notice",
    ),
    "a Hear it in practice section": (
        lambda s: s.replace(
            ":::{audio-examples}", "## Hear it in practice\n\n:::{audio-examples}", 1
        ),
        "'Hear it in practice' is no longer a heading: the app labels every track. "
        "Put the track at the end of the section it practises.",
    ),
    "a Hear it in practice H3": (
        lambda s: s.replace(
            ":::{audio-examples}", "### Hear it in practice\n\n:::{audio-examples}", 1
        ),
        "'Hear it in practice' is no longer a heading",
    ),
    "a track inside a section": (
        lambda s: s.replace(
            ":::\n\n## Summary",
            ":::\n\nTalk continues after the track.\n\n## Summary",
            1,
        ),
        "a track closes the section it practises",
    ),
    "no track at all": (
        lambda s: re.sub(
            r":::\{audio-examples\}.*?\n:::\n\n",
            "",
            s,
            count=1,
            flags=re.S,
        ),
        "no track: end the body section each track practises",
    ),
    "a phrase table with nothing to note": (
        lambda s: s.replace("Used until about noon.", "", 1).replace(
            "With friends and family.", "\u2013", 1
        ),
        "every Notes cell is empty",
    ),
    "a target title of two lines": (
        lambda s: s.replace(
            "target-title: Jemanden begrüßen", "target-title: [Jemanden, begrüßen]", 1
        ),
        "'target-title:' is one line of text",
    ),
}
WRITING = {
    "no example": (
        lambda s: s.replace("## Example: Asking", "## Asking", 1),
        "not a section of a writing article",
    ),
    "lower case after the colon": (
        lambda s: s.replace("## Example: Asking", "## Example: asking", 1),
        "not a section of a writing article",
    ),
    "four examples": (
        lambda s: s.replace(
            "## Building blocks",
            "## Example: Two\n\nText.\n\n"
            "## Example: Three\n\nText.\n\n"
            "## Example: Four\n\nText.\n\n"
            "## Building blocks",
            1,
        ),
        "4 'Example: <Situation>' sections",
    ),
    "no building blocks": (
        lambda s: s.replace("## Building blocks", "## Phrases", 1),
        "the section '## Building blocks'",
    ),
    "an example that does not end in its track": (
        lambda s: s.replace(
            "Anna Kowalska\n:::\n", "Anna Kowalska\n:::\n\nA last word.\n", 1
        ),
        "'Example: Asking for time off' ends in its track",
    ),
    "a track before the note": (
        lambda s: s.replace(
            "The request comes first",
            ":::{audio-examples}\n:track: a1/writing/early\n:presenters: emilia\n"
            ":title: Früh\n:title-en: Early\n:mode: passage\n\nHallo.\n: Hello.\n"
            ":::\n\nThe request comes first",
            1,
        ),
        "the track closes the example, after the scene and its note",
    ),
    "building blocks after the example": (
        lambda s: s.replace(
            "## Summary",
            "## Building blocks\n\n| Phrase | Notes |\n|---|---|\n"
            "| {stack}`Hallo \\| Hi` | Informal. |\n\n## Summary",
            1,
        ).replace("## Building blocks\n", "## Other\n", 1),
        "a writing article runs Building blocks, Example: <Situation>, Summary",
    ),
    "an example with no scene": (
        lambda s: s.replace(
            ":::{scene}\nAnna needs a week off in August and writes to her boss, "
            "Frau Weber.\n:::\n\n",
            "",
            1,
        ),
        "'Example: Asking for time off' opens on ':::{scene}'",
    ),
    "a scene after the note": (
        lambda s: s.replace(
            "The request comes first, politely framed with *ich möchte gern*.\n",
            "",
            1,
        ).replace(
            ":::{scene}\n",
            "The request comes first.\n\n:::{scene}\n",
            1,
        ),
        "opens on ':::{scene}'",
    ),
    "a second scene in the example": (
        lambda s: s.replace(
            "The request comes first",
            ":::{scene}\nFrau Weber reads it.\n:::\n\nThe request comes first",
            1,
        ),
        "a scene opens an '## Example: ...' section and stands nowhere else",
    ),
    "a scene in the opening": (
        lambda s: s.replace(
            "## Building blocks",
            ":::{scene}\nAnna is at work.\n:::\n\n## Building blocks",
            1,
        ),
        "a scene opens an '## Example: ...' section and stands nowhere else",
    ),
    "a scene under Building blocks": (
        lambda s: s.replace(
            "## Example: Asking",
            ":::{scene}\nAnna is at work.\n:::\n\n## Example: Asking",
            1,
        ),
        "a scene opens an '## Example: ...' section and stands nowhere else",
    ),
    "a block quote of the model text": (
        lambda s: s.replace(
            "The request comes first",
            "> Sehr geehrte Frau Weber,\n\nThe request comes first",
            1,
        ),
        "a block quote: the app draws the model text from the track, so the "
        "example opens on ':::{scene}'",
    ),
    "a scene of three sentences": (
        lambda s: s.replace(
            "writes to her boss, Frau Weber.\n",
            "writes to her boss, Frau Weber. It is May. She is nervous.\n",
            1,
        ),
        "the scene is 3 sentences",
    ),
    "a long scene": (
        lambda s: s.replace(
            "writes to her boss, Frau Weber.\n",
            f"writes to her boss, Frau Weber, {WORDS_30[:-1]} {WORDS_30}\n",
            1,
        ),
        "(maximum 2 sentences and 50 words)",
    ),
    "a scene with a title": (
        lambda s: s.replace(":::{scene}\n", ":::{scene} At work\n", 1),
        "a scene takes no title and no options",
    ),
    "a scene with an option": (
        lambda s: s.replace(":::{scene}\n", ":::{scene}\n:class: tip\n", 1),
        "a scene takes no title and no options",
    ),
    "a scene holding a list": (
        lambda s: s.replace(
            "writes to her boss, Frau Weber.\n",
            "writes to her boss, Frau Weber.\n\n- A list.\n",
            1,
        ),
        "a scene holds its sentences and nothing else",
    ),
    "a scene holding a directive": (
        lambda s: s.replace(
            "writes to her boss, Frau Weber.\n:::\n",
            "writes to her boss, Frau Weber.\n\n```{note}\nA note.\n```\n:::\n",
            1,
        ),
        "a scene holds its sentences and nothing else",
    ),
    "an empty scene": (
        lambda s: s.replace(
            "Anna needs a week off in August and writes to her boss, Frau Weber.\n",
            "",
            1,
        ),
        "the scene is empty",
    ),
    "H3 audio section": (
        lambda s: s.replace(
            ":::{audio-examples}", "### Hear it in practice\n\n:::{audio-examples}", 1
        ),
        "'Hear it in practice' is no longer a heading",
    ),
    "H3 in an example": (
        lambda s: s.replace(
            ":::{audio-examples}", "### Listen\n\n:::{audio-examples}", 1
        ),
        "H3 'Listen' under 'Example: Asking for time off': a writing article has no H3",
    ),
    "long note": (
        lambda s: s.replace(
            "The request comes first, politely",
            f"{WORDS_30} {WORDS_30} {WORDS_30} The request",
            1,
        ),
        "the note in",
    ),
    "H3 outside an example": (
        lambda s: s.replace("## Summary\n", "## Summary\n\n### Points\n", 1),
        "has no H3 there",
    ),
    "H2 audio section": (
        lambda s: s.replace(
            "## Summary", "## Hear it in practice\n\nText.\n\n## Summary", 1
        ),
        "'Hear it in practice' is no longer a heading",
    ),
}
HEADER = "| Infinitiv | Perfekt | Präteritum |\n|---|---|---|"
VOCABULARY = {
    "no word section": (
        lambda s: s.replace("## The words", "## Words", 1),
        "the section '## The words'",
    ),
    "no track": (
        lambda s: s[: s.index("\n:::{audio-examples}")] + "\n",
        "'The words' ends in the pack's track, after its last table",
    ),
    "English column": (
        lambda s: s.replace("| Infinitiv | Perfekt |", "| Infinitiv | English |", 1),
        "'English' is a column for the translation",
    ),
    "five columns": (
        lambda s: s.replace(
            HEADER,
            "| Infinitiv | Perfekt | Präteritum | A | B |\n|---|---|---|---|---|",
            1,
        ),
        "5 columns (maximum 4)",
    ),
    "second table": (
        lambda s: s.replace(
            "\n:::{audio-examples}",
            "\n| Word | Plural |\n|---|---|\n\n:::{audio-examples}",
            1,
        ),
        "holds one word table, its notes and the track",
    ),
    "word without the stack role": (
        lambda s: s.replace("{stack}`machen \\| to do, to make`", "machen", 1),
        "is not written with the stack role",
    ),
    "a column stacked in some cells only": (
        lambda s: s.replace(
            "| hat gemacht |", "| {stack}`hat gemacht \\| has done` |", 1
        ),
        "column 'Perfekt' stacks a translation in some cells and not in others",
    ),
    "a row with no word": (
        lambda s: s.replace("| {stack}`machen \\| to do, to make` |", "|  |", 1),
        "a row has no word",
    ),
    "empty later header cell": (
        lambda s: s.replace("| Infinitiv | Perfekt |", "| Infinitiv |  |", 1),
        "a column has an empty header cell",
    ),
    "prose under the title": (
        lambda s: s.replace(
            "\n## The words",
            "\nEvery verb here keeps its vowel.\n\n## The words",
            1,
        ),
        "nothing stands between them",
    ),
    "summary": (
        lambda s: s + "\n## Summary\n\nThe verbs are regular.\n",
        "not a section of a vocabulary article",
    ),
    "other section": (
        lambda s: s + "\n## Words that look alike\n\nText.\n",
        "not a section of a vocabulary article",
    ),
    "text after the track": (
        lambda s: s + "\nListen.\n",
        "'The words' ends in the pack's track, after its last table",
    ),
    "a track above the table": (
        lambda s: (
            s[: s.index("## The words\n") + len("## The words\n")]
            + "\n"
            + s[s.index(":::{audio-examples}") :]
            + "\n"
            + s[
                s.index("## The words\n") + len("## The words\n") : s.index(
                    ":::{audio-examples}"
                )
            ]
        ),
        "'The words' ends in the pack's track, after its last table",
    ),
    "Hear it in practice above the track": (
        lambda s: s.replace(
            "\n:::{audio-examples}",
            "\n## Hear it in practice\n\n:::{audio-examples}",
            1,
        ),
        "'Hear it in practice' is no longer a heading",
    ),
    "text between the heading and the table": (
        lambda s: s.replace("## The words\n", "## The words\n\nText.\n", 1),
        "holds one word table, its notes and the track",
    ),
    "H3 in a vocabulary pack": (
        lambda s: s.replace("## The words\n", "## The words\n\n### Verbs\n", 1),
        "has no H3 there",
    ),
    "empty first header cell": (
        lambda s: s.replace("| Infinitiv | Perfekt |", "|  | Perfekt |", 1),
        "first header cell is empty",
    ),
}
TOPICS = {
    "an H3 not in the template": (
        lambda s: s.replace("### Verbs\n", "### Doing things\n", 1),
        "H3 'Doing things' under 'The words': its H3s are Nouns, Verbs, Adjectives",
    ),
    "the same H3 twice": (
        lambda s: s.replace("### Verbs\n", "### Nouns\n", 1),
        "'The words' repeats an H3",
    ),
    "a table above the H3s": (
        lambda s: s.replace(
            "## The words\n",
            "## The words\n\n| Word | Plural |\n|---|---|\n| a | b |\n",
            1,
        ),
        "holds its H3s and nothing above them",
    ),
    "Verbs before Nouns": (
        lambda s: (
            s.replace("### Nouns\n", "### Spare\n", 1)
            .replace("### Verbs\n", "### Nouns\n", 1)
            .replace("### Spare\n", "### Verbs\n", 1)
        ),
        "the H3s under 'The words' run in the order Nouns, Verbs, Adjectives",
    ),
    "H3s without Nouns": (
        lambda s: s.replace("### Nouns\n", "### Adjectives\n", 1),
        "'The words' splits into H3s, so it starts with 'Nouns'",
    ),
    "two tables under one H3": (
        lambda s: s.replace(
            "\n### Verbs",
            "\n| Word | Plural |\n|---|---|\n| {stack}`a \\| b` | c |\n\n### Verbs",
            1,
        ),
        "'Nouns' holds one word table, its notes and the track",
    ),
    "a plural without its translation": (
        lambda s: s.replace("{stack}`die Väter \\| the fathers`", "die Väter", 1),
        "column 'Plural' stacks a translation in some cells and not in others",
    ),
}


@pytest.mark.parametrize(
    ("category", "case"),
    [
        *(("how-to", case) for case in HOW_TO),
        *(("writing", case) for case in WRITING),
        *(("vocabulary", case) for case in VOCABULARY),
        *(("topics", case) for case in TOPICS),
    ],
    ids=[*HOW_TO, *WRITING, *VOCABULARY, *TOPICS],
)
def test_broken_article_is_red(tmp_path, category, case):
    breaker, expected = {
        "how-to": HOW_TO,
        "writing": WRITING,
        "vocabulary": VOCABULARY,
        "topics": TOPICS,
    }[category][case]
    source = fixture(category)
    broken = breaker(source)
    assert broken != source, "the mutation did not change the fixture"
    found = errors(tmp_path, category, broken)
    assert any(expected in msg for msg in found), found


FUNCTIONS = "how-to-article-functions.md"
"""A how-to article in the current shape: the When to use it notice in the
opening, and body sections that each open on a phrase table and close on a
track, with no Key phrases section."""
WHEN_NOTICE = (
    ":::{admonition} When to use it\n:class: note\n"
    "- [Introduce yourself](#a1-how-to-introduce-yourself)\n"
    "- [The nominative](#a1-grammar-cases-nominativ)\n:::\n\n"
)


def functions_fixture() -> str:
    return (FIXTURES / FUNCTIONS).read_text(encoding="utf-8")


def test_a_how_to_article_in_function_sections_passes(tmp_path):
    text = functions_fixture()
    assert WHEN_NOTICE in text
    assert "## Key phrases" not in text and "## When to use it" not in text
    assert errors(tmp_path, "how-to", text) == []
    warned = report_items(tmp_path, "how-to", text, "WARN")
    assert not any("When to use it" in m or "how-to track" in m for m in warned)


def test_a_how_to_article_may_leave_out_when_to_use_it(tmp_path):
    text = functions_fixture().replace(WHEN_NOTICE, "", 1)
    assert errors(tmp_path, "how-to", text) == []


def test_when_to_use_it_as_a_section_still_passes_with_a_warning(tmp_path):
    text = fixture("how-to")
    assert "## When to use it" in text and "## Key phrases" in text
    assert errors(tmp_path, "how-to", text) == []
    warned = report_items(tmp_path, "how-to", text, "WARN")
    assert any("'## When to use it' is a section" in m for m in warned), warned


def test_the_when_to_use_it_notice_may_follow_prerequisites(tmp_path):
    prerequisites = (
        ":::{admonition} Prerequisites\n:class: note\n"
        "- [The nominative](#a1-grammar-cases-nominativ)\n:::\n\n"
    )
    text = functions_fixture().replace(WHEN_NOTICE, prerequisites + WHEN_NOTICE, 1)
    assert errors(tmp_path, "how-to", text) == []


@pytest.mark.parametrize("before", ["## Saying goodbye", "## Summary"])
def test_the_when_to_use_it_notice_out_of_the_opening_is_red(tmp_path, before):
    text = functions_fixture().replace(WHEN_NOTICE, "", 1)
    text = text.replace(before, WHEN_NOTICE + before, 1)
    found = errors(tmp_path, "how-to", text)
    assert any(
        "the When to use it notice goes after the lead and the opening paragraph" in m
        for m in found
    ), found


def test_the_when_to_use_it_notice_takes_the_note_class(tmp_path):
    text = functions_fixture().replace(
        ":::{admonition} When to use it\n:class: note",
        ":::{admonition} When to use it\n:class: tip",
        1,
    )
    found = errors(tmp_path, "how-to", text)
    assert any("the When to use it notice takes ':class: note'" in m for m in found)


def test_the_when_to_use_it_notice_is_red_outside_how_to(tmp_path):
    text = fixture("grammar").replace(SECTION, WHEN_NOTICE + SECTION, 1)
    found = errors(tmp_path, "grammar", text)
    assert any("the notice titled 'When to use it'" in m for m in found), found


def test_a_phrase_table_in_any_how_to_section_has_two_columns(tmp_path):
    text = functions_fixture().replace(
        "## Saying goodbye\n\n| Phrase | Notes |\n|---|---|\n",
        "## Saying goodbye\n\n| Phrase | Notes | Use |\n|---|---|---|\n",
        1,
    )
    found = errors(tmp_path, "how-to", text)
    assert any("3 columns under 'Saying goodbye'" in m for m in found), found


def test_a_pairs_track_on_a_how_to_article_warns(tmp_path):
    text = functions_fixture().replace(
        ":track: a1/how-to/greetings\n:mode: examples\n",
        ":track: a1/how-to/greetings\n:mode: pairs\n",
        1,
    )
    assert not any("how-to track" in m for m in errors(tmp_path, "how-to", text))
    warned = report_items(tmp_path, "how-to", text, "WARN")
    assert any("a how-to track is ':mode: examples'" in m for m in warned), warned


@pytest.mark.parametrize("title", ["Bring a friend", "Introduce yourself"])
def test_a_how_to_title_may_open_on_any_verb(tmp_path, title):
    text = fixture("how-to").replace("# Greet someone", f"# {title}", 1)
    assert errors(tmp_path, "how-to", text) == []


def test_a_grammar_title_need_not_open_on_a_verb(tmp_path):
    text = fixture("grammar")
    assert not text.startswith("# Greet")
    assert not any("opens on" in msg for msg in errors(tmp_path, "grammar", text))


TRACK_BLOCK = """:::{{audio-examples}}
:track: a1/{category}/{track}
:duplicate:
:::
"""


def tracks_section(category: str, *parts: str) -> str:
    """The fixture with ``parts`` added after its audio block.

    A part beginning with ``#`` is a heading and any other names a track, except
    ``first``, which puts ``### First`` above the fixture's own block, the
    track that closes the last body section.
    """
    text = fixture(category)
    added = [
        part
        if part.startswith("#")
        else TRACK_BLOCK.format(category=category, track=part)
        for part in parts
        if part != "first"
    ]
    if "first" in parts:
        start = text.rindex(":::{audio-examples}")
        text = text[:start] + "### First\n\n" + text[start:]
    return text.replace("\n## Summary", "\n" + "\n".join(added) + "\n## Summary", 1)


@pytest.mark.parametrize("category", ["grammar", "how-to"])
def test_several_tracks_may_stand_without_h3s(tmp_path, category):
    assert errors(tmp_path, category, tracks_section(category, "other")) == []


def test_a_grammar_h3_may_split_the_last_section_each_part_closed_by_a_track(
    tmp_path,
):
    text = tracks_section("grammar", "first", "### Second", "other")
    assert errors(tmp_path, "grammar", text) == []


SECTION_TRACK = """:::{{audio-examples}}
:track: a1/{category}/{track}
:duplicate:
:::

"""


def tracks_at_section_ends(category: str, heading: str, *tracks: str) -> str:
    """The fixture with the track that closes its last body section moved.

    The fixture's own block closes ``heading``, after any ``tracks`` named.
    """
    text = fixture(category)
    start = text.rindex(":::{audio-examples}")
    end = text.index("\n:::\n", start) + len("\n:::\n")
    own = text[start:end].strip("\n")
    text = text[:start] + text[end:]
    added = "".join(SECTION_TRACK.format(category=category, track=t) for t in tracks)
    after = text.index("\n## ", text.index(heading) + len(heading))
    return text[:after] + "\n" + added + own + "\n" + text[after:]


@pytest.mark.parametrize(
    ("category", "heading"),
    [
        ("how-to", "## Formal or casual"),
        ("how-to", "## Key phrases"),
        ("grammar", "## Accusative: *der* becomes *den*"),
    ],
)
def test_a_track_may_close_any_body_section(tmp_path, category, heading):
    text = tracks_at_section_ends(category, heading)
    assert errors(tmp_path, category, text) == []


def test_two_tracks_may_close_one_section(tmp_path):
    text = tracks_at_section_ends("how-to", "## Formal or casual", "informal")
    assert errors(tmp_path, "how-to", text) == []


@pytest.mark.parametrize("category", ["grammar", "how-to"])
def test_a_track_for_the_whole_page_closes_the_last_body_section(tmp_path, category):
    text = fixture(category)
    start = text.rindex(":::{audio-examples}")
    assert text[text.index("\n:::\n", start) :].startswith("\n:::\n\n## Summary")
    assert errors(tmp_path, category, text) == []


@pytest.mark.parametrize("category", ["grammar", "how-to"])
@pytest.mark.parametrize("level", ["##", "###"])
def test_hear_it_in_practice_is_no_longer_a_heading(tmp_path, category, level):
    text = fixture(category).replace(
        "## Summary",
        f"{level} Hear it in practice\n\n"
        + SECTION_TRACK.format(category=category, track="more")
        + "## Summary",
        1,
    )
    rep = report(tmp_path, category, text)
    found = [m for lvl, m in rep.items if lvl == "ERROR"]
    assert any(
        "'Hear it in practice' is no longer a heading: the app labels every track. "
        "Put the track at the end of the section it practises." in m
        for m in found
    ), found
    assert rep.unbaselined


def test_a_page_without_the_retired_heading_is_not_unbaselined(tmp_path):
    assert not report(tmp_path, "how-to", fixture("how-to")).unbaselined


def test_a_heading_may_be_titled_like_its_track(tmp_path):
    text = fixture("how-to")
    for heading in ("## Greet someone", "## *Begrüßungen*"):
        titled = text.replace("## Formal or casual", heading, 1)
        assert titled != text
        assert not any("track's title" in m for m in errors(tmp_path, "how-to", titled))


def test_other_sections_past_the_limit_warn(tmp_path):
    text = fixture("how-to").replace(
        "## Formal or casual",
        "## One\n\nText.\n\n## Two\n\nText.\n\n## Three\n\nText.\n\n"
        "## Formal or casual",
        1,
    )
    assert not any("other sections" in m for m in errors(tmp_path, "how-to", text))
    warned = report_items(tmp_path, "how-to", text, "WARN")
    assert any("4 'other sections'" in m for m in warned), warned


def test_a_how_to_article_may_leave_out_the_opening_paragraph(tmp_path):
    text = fixture("how-to")
    explanation = next(p for p in text.split("\n\n") if p.startswith("A German"))
    text = text.replace(explanation + "\n\n", "", 1)
    assert errors(tmp_path, "how-to", text) == []


def test_without_the_opening_paragraph_prerequisites_follow_the_lead(tmp_path):
    text = fixture("how-to")
    explanation = next(p for p in text.split("\n\n") if p.startswith("A German"))
    prerequisites = (
        ":::{admonition} Prerequisites\n:class: note\n"
        "- [](#a1-how-to-introduce-yourself)\n:::"
    )
    text = text.replace(explanation, prerequisites, 1)
    assert errors(tmp_path, "how-to", text) == []


def test_a_grammar_article_still_needs_its_opening_paragraph(tmp_path):
    text = fixture("grammar")
    explanation = next(p for p in text.split("\n\n") if p.startswith(EXPLANATION))
    found = errors(tmp_path, "grammar", text.replace(explanation + "\n\n", "", 1))
    assert any("the opening paragraph" in m for m in found), found


def report_items(tmp_path, category, text, level):
    return [m for lvl, m in report(tmp_path, category, text).items if lvl == level]


def test_building_blocks_over_six_rows_is_warned_about(tmp_path):
    rows = "".join(
        f"| {{stack}}`Satz {i} … \\| Sentence {i} …` | A frame. |\n" for i in range(4)
    )
    text = fixture("writing").replace(
        "| {stack}`Mit freundlichen Grüßen",
        rows + "| {stack}`Mit freundlichen Grüßen",
        1,
    )
    assert errors(tmp_path, "writing", text) == []
    warnings = report_items(tmp_path, "writing", text, "WARN")
    assert any("'Building blocks' holds 7 phrases" in m for m in warnings), warnings


def test_building_blocks_of_six_rows_is_not_warned_about(tmp_path):
    rows = "".join(
        f"| {{stack}}`Satz {i} … \\| Sentence {i} …` | A frame. |\n" for i in range(3)
    )
    text = fixture("writing").replace(
        "| {stack}`Mit freundlichen Grüßen",
        rows + "| {stack}`Mit freundlichen Grüßen",
        1,
    )
    warnings = report_items(tmp_path, "writing", text, "WARN")
    assert not any("Building blocks" in m for m in warnings), warnings


def test_a_how_to_article_without_a_target_title_is_warned_about(tmp_path):
    text = fixture("how-to").replace("target-title: Jemanden begrüßen\n", "", 1)
    assert errors(tmp_path, "how-to", text) == []
    warnings = report_items(tmp_path, "how-to", text, "WARN")
    assert any("no 'target-title:'" in m for m in warnings), warnings


def test_any_article_may_have_a_target_title(tmp_path):
    text = fixture("grammar").replace("---\n", "---\ntarget-title: Der Artikel\n", 1)
    assert errors(tmp_path, "grammar", text) == []
    assert not any(
        "target-title" in m for m in report_items(tmp_path, "grammar", text, "WARN")
    )


def test_a_title_in_the_language_taught_may_have_an_english_target_title(tmp_path):
    text = fixture("grammar").replace("---\n", "---\ntarget-title: the\n", 1)
    text = text.replace("# Definite Articles", "# *der*, *die* & *das*", 1)
    assert errors(tmp_path, "grammar", text) == []
    assert not any(
        "target-title" in m for m in report_items(tmp_path, "grammar", text, "WARN")
    )


def test_a_culture_note_heading_is_warned_about_and_points_to_the_directive(tmp_path):
    text = fixture("how-to").replace(
        "## Summary",
        "## Culture note\n\nRegional words.\n\n## Summary",
        1,
    )
    assert errors(tmp_path, "how-to", text) == []
    warnings = report_items(tmp_path, "how-to", text, "WARN")
    assert any("write the note as ':::{culture-note}'" in m for m in warnings), warnings


@pytest.mark.parametrize(
    ("category", "anchor"),
    [("grammar", "\n## Accusative"), ("writing", "\n## Example: Asking")],
)
def test_a_culture_note_may_sit_in_a_grammar_or_writing_article(
    tmp_path, category, anchor
):
    note = "\n:::{culture-note}\nA short note.\n:::\n"
    text = fixture(category).replace(anchor, note + anchor, 1)
    assert text != fixture(category)
    assert errors(tmp_path, category, text) == []


@pytest.mark.parametrize(
    ("category", "anchor"),
    [
        ("vocabulary", "\n:::{audio-examples}"),
        ("situations", "\n## What to listen for"),
    ],
)
def test_a_culture_note_is_red_elsewhere(tmp_path, category, anchor):
    note = "\n:::{culture-note}\nA short note.\n:::\n"
    text = fixture(category).replace(anchor, note + anchor, 1)
    found = errors(tmp_path, category, text)
    assert any("culture-note on this page" in m for m in found), found


def test_a_common_mistake_may_end_with_a_link_to_the_article(tmp_path):
    text = fixture("grammar").replace(
        "\n:::\n\n:::{audio-examples}",
        " (learn more: [](#a1-grammar-cases-akkusativ))\n:::\n\n:::{audio-examples}",
        1,
    )
    assert "(learn more: [](#a1-grammar-cases-akkusativ))" in text
    assert errors(tmp_path, "grammar", text) == []


def test_a_common_mistake_may_link_to_a_wanted_page(tmp_path):
    text = fixture("grammar").replace(
        "\n:::\n\n:::{audio-examples}",
        " (learn more in [The dative](#a1-grammar-cases-dativ))\n:::\n\n"
        ":::{audio-examples}",
        1,
    )
    assert "#a1-grammar-cases-dativ" in text
    assert errors(tmp_path, "grammar", text) == []


def test_track_h3s_count_towards_the_limit(tmp_path):
    parts = ["first"]
    for number in range(4):
        parts += [f"### Track {'abcd'[number]}", f"track-{number}"]
    text = tracks_section("how-to", *parts)
    found = report_items(tmp_path, "how-to", text, "WARN")
    assert any("7 H3" in msg for msg in found), found


def test_a_table_of_forms_stays_within_its_limit_only_in_grammar(tmp_path):
    forms = "| | A | B | C | D |\n|-|-|-|-|-|\n| x | 1 | 2 | 3 | 4 |\n\n## Summary"
    assert not any(
        "columns" in msg
        for msg in errors(
            tmp_path, "grammar", fixture("grammar").replace("## Summary", forms, 1)
        )
    )
    found = errors(
        tmp_path, "how-to", fixture("how-to").replace("## Summary", forms, 1)
    )
    assert any("5 columns (maximum 3)" in msg for msg in found), found


def test_a_heading_may_quote_the_word_you(tmp_path):
    quoted = fixture("grammar").replace(SECTION, '## Two ways to say "you"', 1)
    assert not any(
        "addresses the reader" in msg for msg in errors(tmp_path, "grammar", quoted)
    )


def test_a_long_average_warns_and_does_not_fail(tmp_path):
    sentence = " ".join(["word"] * 24) + ". "
    long_prose = fixture("how-to").replace(
        "Strangers and customers get the formal greeting.", sentence * 5, 1
    )
    items = report(tmp_path, "how-to", long_prose).items
    assert any(lvl == "WARN" and "words a sentence" in m for lvl, m in items)
    assert not any(lvl == "ERROR" and "words a sentence" in m for lvl, m in items)


def with_table(category: str, header: str) -> str:
    """The category's fixture with a table of that header before its last section."""
    cells = header.count("|") - 1
    rows = f"{header}\n|{'-|' * cells}\n|{' a |' * cells}\n\n"
    last = re.findall(r"^## .+$", fixture(category), re.M)[-1]
    return fixture(category).replace(last, rows + last, 1)


@pytest.mark.parametrize("category", PATHS)
@pytest.mark.parametrize(
    ("header", "cell"),
    [
        ("| Formal | Informal | English |", "English"),
        ("| Word | Meaning | Example |", "Meaning"),
        ("| Nominative | Accusative | English |", "English"),
        ("| Preposition | Core meaning | Example |", "Core meaning"),
        ("| English meaning | Example |", "English meaning"),
        ("| Translation | Notes |", "Translation"),
        ("| Verb | **MEANING** |", "MEANING"),
    ],
)
def test_a_translation_column_is_red_in_any_category(tmp_path, category, header, cell):
    found = errors(tmp_path, category, with_table(category, header))
    assert any(
        f"'{cell}' is a column for the translation" in msg
        and "stack role" in msg
        and "Notes" in msg
        for msg in found
    ), found


def test_an_unnamed_column_is_red(tmp_path):
    table = with_table("grammar", "| Singular | | Plural | |")
    found = errors(tmp_path, "grammar", table)
    assert any("empty header cell" in msg and "stack role" in msg for msg in found)


@pytest.mark.parametrize(
    "header",
    [
        "| | Masculine | Feminine | Neuter | Plural |",
        "| Person | Ending | Example |",
        "| Englishman | Meaningful |",
    ],
)
def test_a_table_with_no_translation_column_passes(tmp_path, header):
    found = errors(tmp_path, "grammar", with_table("grammar", header))
    assert not any(
        "column for the translation" in msg or "empty header cell" in msg
        for msg in found
    ), found


def test_a_language_adds_its_own_translation_headers(tmp_path):
    table = with_table("grammar", "| Verb | Bedeutung | Beispiel |")
    assert not any(
        "column for the translation" in msg
        for msg in errors(tmp_path, "grammar", table)
    )
    (tmp_path / "open-language.yml").write_text(
        "language: German\ntranslation_headers:\n  - Bedeutung\n", encoding="utf-8"
    )
    page = tmp_path / PATHS["grammar"]
    assert any(
        "'Bedeutung' is a column for the translation" in msg
        for _, msg in validate_file(page, tmp_path).items
    )


def test_a_table_in_a_fence_is_not_read(tmp_path):
    fenced = fixture("grammar").replace(
        "## Accusative",
        "```text\n| German | English |\n|-|-|\n```\n\n## Accusative",
        1,
    )
    assert errors(tmp_path, "grammar", fenced) == []


@pytest.mark.parametrize("category", PATHS)
def test_a_template_has_the_sections_of_its_category(category):
    text = (TEMPLATES_DIR / f"{category}-article.md").read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    # The build draws Related articles from front matter, so no template writes
    # it. A how-to article still accepts its two older sections, which the
    # template no longer writes.
    left_out = {"Related articles"}
    if category == "how-to":
        left_out |= {"When to use it", "Key phrases"}
    named = [
        part["heading"]
        for part in SPECS["types"][category]["sections"]
        if "heading" in part and part["heading"] not in left_out
    ]
    in_template = re.findall(r"^## (.+)$", text, re.M)
    assert [title for title in in_template if title in named] == named


class TestReading:
    def test_an_abbreviation_does_not_end_a_sentence(self):
        assert len(sentences("Use a word, e.g. Hund, here. Then stop.")) == 2

    def test_a_quotation_closes_its_sentence(self):
        assert len(sentences('He said "Hallo." Then he left.')) == 2

    @pytest.mark.parametrize(
        ("text", "count"),
        [
            ("Vraiment\u00a0? Oui.", 2),
            ("Bonjour\u00a0! Écoute.", 2),
            ("Il dit\u00a0: «\u00a0Oui.\u00a0» Puis il part.", 2),
            ("Il dit\u00a0: «\u202fOui.\u202f» Puis il part.", 2),
            ("Elle part. «\u00a0Au revoir\u00a0!\u00a0» dit-elle.", 2),
        ],
    )
    def test_french_typography_splits_where_a_sentence_ends(self, text, count):
        assert len(sentences(text)) == count

    def test_a_guillemet_and_its_space_do_not_start_a_sentence(self):
        assert sentences("Il dit\u00a0: «\u00a0Oui.\u00a0» Puis il part.")[1] == (
            "Puis il part."
        )

    @pytest.mark.parametrize(
        "text",
        [
            "Voici M. Dupont.",
            "MM. Dupont et Martin arrivent.",
            "Des fruits, p. ex. Des pommes.",
            "Le matin, c.-à-d. Avant midi.",
            "Il faut env. Dix minutes.",
            "En 52 av. J.-C. César gagne.",
        ],
    )
    def test_a_french_abbreviation_does_not_end_a_sentence(self, text):
        assert len(sentences(text)) == 1

    def test_a_translation_is_not_counted_as_words(self):
        assert plain("{stack}`Guten Tag | Good day`") == "Guten Tag"

    def test_a_term_counts_as_what_the_reader_sees(self):
        assert plain("{term}`nouns <noun>` and [a link](/a.md)") == "nouns and a link"

    def test_an_arrow_is_not_a_word(self):
        assert word_count("Wrong → right") == 2

    def test_a_page_splits_at_its_h2s(self):
        opening, found = sections(parse("# T\n\nA.\n\n## B\n\nC.\n\n### D\n"))
        assert [b.text for b in opening] == ["A."]
        assert [s.title for s in found] == ["B"]


SIDEBAR = "---\nhtml_theme.sidebar_secondary.remove:\n---\n"


@pytest.fixture
def pages(tmp_path, write_menu):
    root = repository(write_menu(tmp_path))
    return root


def level_errors(root: Path, breaker) -> list[str]:
    page = root / "a1/index.md"
    page.write_text(breaker(page.read_text(encoding="utf-8")), encoding="utf-8")
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def introduction_errors(root: Path, breaker) -> list[str]:
    page = root / "index.md"
    page.write_text(breaker(page.read_text(encoding="utf-8")), encoding="utf-8")
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def test_the_level_page_passes(pages):
    assert level_errors(pages, lambda s: s) == []


def test_the_introduction_passes(pages):
    assert introduction_errors(pages, lambda s: s) == []


LEVEL_PAGE = {
    "title with more than the level": (
        lambda s: s.replace("# A1", "# A1 German", 1),
        "bare level name",
    ),
    "no lead": (
        lambda s: s.replace("The first level of the course.\n\n", "", 1),
        "lead paragraph",
    ),
    "long lead": (
        lambda s: s.replace("The first level", WORDS_30 + " " + WORDS_30, 1),
        "lead paragraph is",
    ),
    "sections swapped": (
        lambda s: (
            s.replace("What learners know", "TEMP")
            .replace("What learners can do", "What learners know")
            .replace("TEMP", "What learners can do")
        ),
        "in that order",
    ),
    "two things known": (
        lambda s: s.replace("- Word order.\n", "", 1),
        "'What learners know' has 2 bullets",
    ),
    "seven things to do": (
        lambda s: s.replace("- Spell a name.\n", "- Spell.\n" * 4, 1),
        "'What learners can do' has 7 bullets",
    ),
    "long bullet": (
        lambda s: s.replace("- Word order.", "- " + " ".join(["word"] * 16), 1),
        "is 16 words",
    ),
    "bullet not a base-form verb": (
        lambda s: s.replace("- Order food.", "- Ordering food.", 1),
        "does not start with a verb",
    ),
    "a verb that merely ends like one": (
        lambda s: s.replace("- Order food.", "- Bring food.", 1),
        None,
    ),
    "third person verb": (
        lambda s: s.replace("- Order food.", "- Orders food.", 1),
        "does not start with a verb",
    ),
    "overview too long": (
        lambda s: (
            s.replace(
                "The first level of the course.", " ".join(["word"] * 39) + ".", 1
            )
            .replace(
                "- The articles.\n- The present tense.\n- Word order.",
                "\n".join("- " + " ".join(["word"] * 15) for _ in range(5)),
                1,
            )
            .replace(
                "- Greet someone.\n- Order food.\n- Ask the way.\n- Spell a name.",
                "\n".join("- Say " + " ".join(["word"] * 14) for _ in range(6)),
                1,
            )
        ),
        "words together",
    ),
    "toctree after the reading": (
        lambda s: (
            s[: s.index("```{toctree}")]
            + s[s.index("## Additional reading") :]
            + "\n"
            + s[s.index("```{toctree}") : s.index("## Additional reading")]
        ),
        "the toctree comes after 2",
    ),
    "no additional reading": (
        lambda s: s[: s.index("## Additional reading")],
        "in that order",
    ),
    "no categories": (
        lambda s: s[: s.index("## Categories")] + s[s.index("## Additional reading") :],
        "in that order",
    ),
    "category cards out of order": (
        lambda s: (
            s.replace(":link: how-to/index", "TEMP", 1)
            .replace(":link: grammar/index", ":link: how-to/index", 1)
            .replace("TEMP", ":link: grammar/index", 1)
        ),
        "the cards link the pages of the toctree, in its order",
    ),
    "category card titled otherwise": (
        lambda s: s.replace("{grid-item-card} How to", "{grid-item-card} Phrases", 1),
        "titled as the page it opens, 'How to'",
    ),
    "long category sentence": (
        lambda s: s.replace("What to say.", " ".join(["word"] * 16) + ".", 1),
        "is 16 words (maximum 15)",
    ),
    "internal link in the reading": (
        lambda s: s.replace("https://example.org/list", "a1/grammar/index.md", 1),
        "external links only",
    ),
}
INTRODUCTION_PAGE = {
    "long lead": (
        lambda s: s.replace("A free, open coursebook.", " ".join(["word"] * 61), 1),
        "lead is 61 words",
    ),
    "section in the wrong place": (
        lambda s: (
            s.replace("## Levels", "## TEMP")
            .replace("## Categories", "## Levels")
            .replace("## TEMP", "## Categories")
        ),
        "in that order",
    ),
    "extra section": (
        lambda s: s.replace("## Levels", "## News\n\nText.\n\n## Levels", 1),
        "and no others",
    ),
    "long how it works": (
        lambda s: s.replace("Any page can be read first.", WORDS_30 * 3, 1),
        "'How the course works' is",
    ),
    "a level that does not exist": (
        lambda s: s.replace(
            "The first days.\n:::\n",
            "The first days.\n:::\n\n:::{grid-item-card} A2\n:link: a2/index\n"
            ":link-type: doc\n\nNext.\n:::\n",
            1,
        ),
        "'Levels' has a card for each level that exists",
    ),
    "a level link somewhere else": (
        lambda s: s.replace(":link: a1/index\n", ":link: a2/index\n", 1),
        "each linking to its level page",
    ),
    "long level card": (
        lambda s: s.replace("The first days.", " ".join(["word"] * 21) + ".", 1),
        "the card 'A1' is 21 words (maximum 20)",
    ),
    "long category card": (
        lambda s: s.replace("What to say.", " ".join(["word"] * 26) + ".", 1),
        "the card 'How to' is 26 words (maximum 25)",
    ),
    "categories out of order": (
        lambda s: s.replace(":link: a1/how-to/index", ":link: a1/grammar/index", 1),
        "'Categories' has a card for each category the first level has, linking in order",
    ),
    "three categories": (
        lambda s: s.replace(
            ":::{grid-item-card} Writing\n:link: a1/writing/index\n"
            ":link-type: doc\n\nModel texts.\n:::\n",
            "",
            1,
        ),
        "'Categories' has a card for each category the first level has",
    ),
    "one place to start": (
        lambda s: s.replace("- New to the language: [A1](#a1-index).\n", "", 1),
        "'Where to start' has 1 bullets",
    ),
    "a place to start without a link": (
        lambda s: s.replace("- New to the language: [A1](#a1-index).", "- New.", 1),
        "has a link",
    ),
    "glossary is not last": (
        lambda s: s.replace("[the glossary](#glossary-page)", "[A1](#a1-index)", 1),
        "links to the glossary",
    ),
    "page too long": (
        lambda s: s.replace("## Levels", (WORDS_30 + "\n\n") * 13 + "## Levels", 1),
        "the page is",
    ),
    "toctree before the sections": (
        lambda s: (
            s[: s.index("## How the course works")]
            + s[s.index("```{toctree}") :]
            + "\n"
            + s[s.index("## How the course works") : s.index("```{toctree}")]
        ),
        "the toctree comes",
    ),
}


@pytest.mark.parametrize("case", LEVEL_PAGE, ids=list(LEVEL_PAGE))
def test_broken_level_page_is_red(pages, case):
    breaker, expected = LEVEL_PAGE[case]
    found = level_errors(pages, breaker)
    if expected is None:
        assert found == []
    else:
        assert any(expected in msg for msg in found), found


@pytest.mark.parametrize("case", INTRODUCTION_PAGE, ids=list(INTRODUCTION_PAGE))
def test_broken_introduction_is_red(pages, case):
    breaker, expected = INTRODUCTION_PAGE[case]
    found = introduction_errors(pages, breaker)
    assert any(expected in msg for msg in found), found


def category_index_errors(root: Path, text: str) -> list[str]:
    page = root / "a1/grammar/index.md"
    page.write_text(text, encoding="utf-8")
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def test_a_category_index_opens_with_one_to_three_sentences(pages):
    index = (pages / "a1/grammar/index.md").read_text(encoding="utf-8")
    assert category_index_errors(pages, index) == []
    found = category_index_errors(
        pages, index.replace("The grammar articles.\n\n", "", 1)
    )
    assert any("opens with 0 sentences" in msg for msg in found), found
    found = category_index_errors(
        pages, index.replace("The grammar articles.", "One. Two. Three. Four.", 1)
    )
    assert any("opens with 4 sentences" in msg for msg in found), found


def test_an_index_page_has_no_on_this_page_navigation(pages):
    index = (pages / "a1/grammar/index.md").read_text(encoding="utf-8")
    found = category_index_errors(pages, index.replace(SIDEBAR, "", 1))
    assert any("no on-this-page navigation" in msg for msg in found), found


def without_common_mistakes(text: str) -> str:
    start = text.index(":::{admonition} Common mistakes")
    end = text.index(":::\n", text.index("\n- ", start)) + len(":::\n")
    return text[:start] + text[end:]


def test_common_mistakes_are_optional_in_grammar(tmp_path):
    text = without_common_mistakes(fixture("grammar"))
    assert "Common mistakes" not in text
    assert errors(tmp_path, "grammar", text) == []


def test_common_mistakes_may_stand_in_the_summary(tmp_path):
    text = without_common_mistakes(fixture("grammar"))
    text = text.replace(
        "## Related articles", COMMON_MISTAKES + "\n## Related articles", 1
    )
    assert errors(tmp_path, "grammar", text) == []


def test_the_summary_may_hold_one_notice_of_each_kind(tmp_path):
    notices = (
        NOTICE_IMPORTANT
        + ":::{warning}\nNever *das Mann*.\n:::\n\n"
        + ":::{tip}\nSay the article aloud.\n:::\n\n"
    )
    text = fixture("grammar").replace(
        "## Related articles", notices + "## Related articles", 1
    )
    assert errors(tmp_path, "grammar", text) == []


OPENING_BOX = """,

:::{ol-examples}
:presenters: emilia
{akk}`Den` Turm sehe ich.
: I see the tower.
:::

The sentence goes on after the box."""


def test_the_opening_paragraph_may_lead_into_an_examples_box(tmp_path):
    source = fixture("grammar")
    para = next(p for p in source.split("\n\n") if p.startswith(EXPLANATION))
    text = source.replace(para, para.rstrip(".") + OPENING_BOX, 1)
    assert errors(tmp_path, "grammar", text) == []


def test_only_the_examples_box_joins_the_opening(tmp_path):
    source = fixture("grammar")
    para = next(p for p in source.split("\n\n") if p.startswith(EXPLANATION))
    text = source.replace(para, para + "\n\n" + NOTICE_IMPORTANT.strip(), 1)
    found = errors(tmp_path, "grammar", text)
    assert any("only a Prerequisites admonition" in m for m in found), found


def h3_tracks(*parts: str) -> str:
    """The grammar fixture with an H2 of H3s, each part a heading, text or track."""
    blocks = []
    for part in parts:
        if part.startswith("#"):
            blocks.append(part + "\n")
        elif part.startswith("track-"):
            blocks.append(SECTION_TRACK.format(category="grammar", track=part))
        else:
            blocks.append(part + "\n")
    return fixture("grammar").replace(
        "## Summary",
        "## Forms in questions\n\n" + "\n".join(blocks) + "\n## Summary",
        1,
    )


def test_a_track_may_close_an_h3_section(tmp_path):
    text = h3_tracks(
        "### With *wer*", "Text.", "track-wer", "### With *wo*", "Text.", "track-wo"
    )
    assert not any("OL-W9" in m for m in errors(tmp_path, "grammar", text))


def test_a_track_inside_an_h3_section_is_red(tmp_path):
    text = h3_tracks("### With *wer*", "track-wer", "Text.", "### With *wo*", "Text.")
    found = errors(tmp_path, "grammar", text)
    assert any("OL-W9" in m and "its H2 or H3 section" in m for m in found), found


SHORT_ROW = "| {stack}`sagen \\| to say` | sagte |"
LONG_ROW = "| {stack}`sagen \\| to say` | | hat gesagt | sagte |"


@pytest.mark.parametrize(("row", "cells"), [(SHORT_ROW, 2), (LONG_ROW, 4)])
def test_a_row_with_a_cell_too_few_or_too_many_is_red(tmp_path, row, cells):
    text = fixture("vocabulary").replace(
        "| {stack}`sagen \\| to say` | hat gesagt | sagte |", row, 1
    )
    found = errors(tmp_path, "vocabulary", text)
    assert any(
        msg.startswith(f"OL-S108: line 15: the row has {cells} cells and the header 3")
        for msg in found
    ), found


def test_a_row_in_a_grammar_table_is_counted_too(tmp_path):
    text = fixture("grammar").replace(
        "| Accusative | **den** | die | das | die |",
        "| Accusative | **den** | die | das |",
        1,
    )
    found = errors(tmp_path, "grammar", text)
    assert any("the row has 4 cells and the header 5" in msg for msg in found), found


def test_a_pipe_written_inside_a_cell_is_not_a_new_cell():
    assert written_cells("| {stack}`sagen \\| to say` | hat gesagt | sagte |") == 3
    assert written_cells("{stack}`sagen \\| to say` | hat gesagt | sagte") == 3
    assert written_cells("| a | | c |") == 3


def test_a_row_inside_a_directive_names_its_own_line():
    body = ":::{tab-item} Formal\n:sync: formal\n\n| A | B |\n|---|---|\n| 1 |\n:::\n"
    table = next(b for b in walk(parse(body)) if b.kind == "table")
    assert table.widths == [(6, 1)]


def test_line_numbers_count_only_newlines():
    body = "a\u2028b\n\n| A | B |\n|---|---|\n| 1 |\n"
    table = next(b for b in parse(body) if b.kind == "table")
    assert table.widths == [(5, 1)]


def test_an_indented_row_without_outer_pipes_is_counted():
    body = "  A | B\n  ---|---\n  1 | 2 | 3\n"
    table = next(b for b in parse(body) if b.kind == "table")
    assert table.widths == [(3, 3)]


def test_a_lead_without_a_learner_phrasing_is_a_warning(tmp_path):
    text = fixture("grammar").replace(
        LEAD, "The small word before a noun shows which one is meant. " * 2, 1
    )
    items = report(tmp_path, "grammar", text).items
    assert not [m for lvl, m in items if lvl == "ERROR" and "OL-S33" in m]
    assert [m for lvl, m in items if lvl == "WARN" and "OL-S33" in m], items


def test_a_writing_article_may_hold_three_examples(tmp_path):
    text = fixture("writing")
    example = text[text.index("## Example: ") : text.index("## Summary")]
    third = example.replace("## Example: Asking", "## Example: Asking again", 1)
    second = example.replace("## Example: Asking", "## Example: Asking once more", 1)
    text = text.replace("## Summary", second + third + "## Summary", 1)
    found = [m for m in errors(tmp_path, "writing", text) if "OL-S44" in m]
    assert found == [], found


def test_text_for_readers_of_one_language_may_follow_the_opening(tmp_path):
    text = fixture("grammar").replace(
        "## The forms",
        ":::{for-readers} es\nUn párrafo solo para lectores en español.\n:::\n\n"
        "## The forms",
        1,
    )

    assert "for-readers" in text
    assert not [m for m in errors(tmp_path, "grammar", text) if "OL-S37" in m]
