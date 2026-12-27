"""Every validator rule must go red on a deliberately broken article.

The fixture is a finished A1 grammar article that passes cleanly. Each case
breaks exactly one thing and asserts the specific error it should raise, so a
rule that silently stops firing fails here rather than in a content review.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from ol.authoring.labels import label_of
from ol.authoring.validate import validate_file

FIXTURE = Path(__file__).parent / "fixtures" / "grammar-article.md"
ARTICLE = "a1/grammar/articles/bestimmter-artikel.md"
LINK_TARGETS = [
    "a1/grammar/articles/unbestimmter-artikel.md",
    "a1/grammar/articles/negativartikel.md",
    "a1/grammar/cases/nominativ.md",
    "a1/grammar/cases/akkusativ.md",
    "a1/grammar/other/nomen-genus-plural.md",
]
H1 = "# Definite Articles\n"
TRACK = ":track: a1/grammar/bestimmter-artikel\n"
CONF = 'custom_roles = ["akk", "article"]\n'


def errors(tmp_path: Path, text: str, name: str = ARTICLE) -> list[str]:
    for target in LINK_TARGETS:
        page = tmp_path / target
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(labelled(target), encoding="utf-8")
    article = tmp_path / name
    article.write_text(text, encoding="utf-8")
    (tmp_path / "open-language.yml").write_text(
        "language: German\nlanguage_code: de\n", encoding="utf-8"
    )
    (tmp_path / "conf.py").write_text(CONF, encoding="utf-8")
    return [
        msg for lvl, msg in validate_file(article, tmp_path).items if lvl == "ERROR"
    ]


def labelled(target: str) -> str:
    """A page with its label above its title."""
    return f"({label_of(target.removesuffix('.md'))})=\n# Page\n"


@pytest.fixture
def source() -> str:
    return FIXTURE.read_text(encoding="utf-8")


def test_fixture_passes(tmp_path, source):
    assert errors(tmp_path, source) == []


def _break_first_audio_line(text: str) -> str:
    pattern = r"(:track: a1/grammar/bestimmter-artikel\n(?:.*\n)*?\n)(\S[^\n]*)"
    return re.sub(pattern, lambda m: m.group(1) + "`" + m.group(2), text, count=1)


def _keep_audio_pairs(text: str, keep: int) -> str:
    head, rest = text.split(":title-en: The definite article\n\n", 1)
    block, tail = rest.split("\n:::\n", 1)
    pairs = block.split("\n\n")[:keep]
    return (
        head
        + ":title-en: The definite article\n\n"
        + "\n\n".join(pairs)
        + "\n:::\n"
        + tail
    )


BROKEN_ARTICLES = {
    "a sentence twice in an examples block": (
        lambda s: s.replace(
            '{article}`Die` Brücke heißt „Alsterbrücke".',
            "**Der** Hafen ist groß.",
            1,
        ),
        "gives the sentence",
    ),
    "an examples box that names no presenter": (
        lambda s: s.replace(
            ":::{ol-examples}\n:presenters: emilia\n", ":::{ol-examples}\n", 1
        ),
        "no :presenters:",
    ),
    "an examples box with two presenters": (
        lambda s: s.replace(":presenters: emilia\n", ":presenters: emilia, max\n", 1),
        "names one presenter",
    ),
    "an examples box with a presenter that is not a slug": (
        lambda s: s.replace(":presenters: emilia\n", ":presenters: Emilia\n", 1),
        "names one presenter",
    ),
    "an audio block that names no presenter": (
        lambda s: s.replace(
            ":track: a1/grammar/bestimmter-artikel\n:presenters: emilia\n",
            ":track: a1/grammar/bestimmter-artikel\n",
            1,
        ),
        "missing_presenters",
    ),
    "too many inline examples": (
        lambda s: s.replace(
            "Sie liest {akk}`das` Buch.",
            "Ich lese {akk}`das` Heft.\n: I am reading the notebook.\n\n"
            "Wir nehmen {akk}`die` Tram.\n: We take the tram.\n\n"
            "Sie liest {akk}`das` Buch.",
            1,
        ),
        "5 examples",
    ),
    "too many marks in a sentence": (
        lambda s: s.replace(
            "Ich sehe {akk}`den` Turm.", "{nom}`Ich` {verb}`sehe` {akk}`den` Turm.", 1
        ),
        "different marks in one sentence",
    ),
    "too many marks in a block": (
        lambda s: s.replace(
            "Er kauft {akk}`den` Käse.", "{nom}`Er` kauft {dat}`dem` Käse.", 1
        ).replace("Sie liest {akk}`das`", "{verb}`Sie` liest {prep}`das`", 1),
        "different marks in one block",
    ),
    "too few audio examples": (
        lambda s: _keep_audio_pairs(s, 5),
        "5 examples (a track carries",
    ),
    "dash in a new store title": (
        lambda s: s.replace(
            ":title-en: The definite article", ":title-en: Articles - Definite", 1
        ),
        "contains a dash",
    ),
    "stock phrase": (
        lambda s: s.replace(
            "## The forms", "Additionally, gender matters.\n\n## The forms", 1
        ),
        "stock phrase 'Additionally'",
    ),
    "em dash": (
        lambda s: s.replace(
            "## The forms", "Articles — the basics.\n\n## The forms", 1
        ),
        "em dash",
    ),
    "no track anywhere": (
        lambda s: re.sub(
            r":::\{audio-examples\}.*?\n:::\n\n",
            "",
            s,
            count=1,
            flags=re.S,
        ),
        "no track: end the body section each track practises",
    ),
    "missing summary": (
        lambda s: s.replace("## Summary", "## Recap", 1),
        "the section '## Summary'",
    ),
    "blockquote subtitle": (
        lambda s: s.replace(H1, H1 + "\n> The words for 'the'\n", 1),
        "blockquote subtitle",
    ),
    "seealso block": (
        lambda s: s.replace("## Summary", ":::{seealso}\nx\n:::\n\n## Summary", 1),
        "seealso",
    ),
    "no frontmatter": (lambda s: s[s.index(H1) :], "frontmatter"),
    "html comment": (
        lambda s: s.replace("## Summary", "<!-- note -->\n\n## Summary", 1),
        "HTML comment",
    ),
    "unfilled placeholder": (
        lambda s: s.replace("## Summary", "{{TITLE}}\n\n## Summary", 1),
        "PLACEHOLDER",
    ),
    "stock opener": (
        lambda s: s.replace(
            H1, H1 + "\nAfter this page you can use der, die and das.\n", 1
        ),
        "stock opener",
    ),
    "hand-written prev/next": (
        lambda s: s.replace(
            "## Related articles",
            "## Related articles\n\n- Previous: [x](#a1-grammar-cases-nominativ)",
            1,
        ),
        "manual navigation link",
    ),
    "note for the author": (
        lambda s: s.replace("## Summary", "TODO: more examples.\n\n## Summary", 1),
        "TODO or FIXME note",
    ),
    "level in the title": (
        lambda s: s.replace(H1, "# A1 Definite Articles\n", 1),
        "contains the CEFR level",
    ),
    "category in the title": (
        lambda s: s.replace(H1, "# Grammar: Definite Articles\n", 1),
        "category prefix",
    ),
    "further reading in an article": (
        lambda s: s.replace(
            "## Related articles", "## Further reading\n\n- x\n\n## Related articles", 1
        ),
        "'Further reading' section",
    ),
    "see also heading": (
        lambda s: s.replace("## Related articles", "## See also", 1),
        "'See also' section",
    ),
    "hand-numbered heading": (
        lambda s: s.replace("## The forms", "## 1. The forms", 1),
        "numbered heading",
    ),
    "too many prerequisites": (
        lambda s: s.replace(
            H1,
            H1
            + "\n:::{admonition} Prerequisites\n:class: note\n"
            + "".join(
                f"- [Page](#{label_of(target[:-3])})\n" for target in LINK_TARGETS[1:]
            )
            + ":::\n",
            1,
        ),
        "4 prerequisites",
    ),
    "collapsed audio section": (
        lambda s: s.replace(
            "## Summary\n",
            ":::{dropdown} Listen\nx\n:::\n\n## Summary\n",
            1,
        ),
        "the dropdown directive is a collapsible",
    ),
    "markup in audio example": (_break_first_audio_line, "plain text"),
    "retired album option": (
        lambda s: s.replace(TRACK, TRACK + ":album: a1/grammar/part-1\n", 1),
        "unknown_option",
    ),
    "unknown display": (
        lambda s: s.replace(TRACK, TRACK + ":display: page\n", 1),
        "unknown_display",
    ),
    "no track": (lambda s: s.replace(TRACK, "", 1), "bad_address"),
    "examples on a duplicate": (
        lambda s: s.replace(TRACK, TRACK + ":duplicate:\n", 1),
        "duplicate_writes",
    ),
    "no examples": (lambda s: _keep_audio_pairs(s, 0), "missing_examples"),
    "sentence twice": (
        lambda s: s.replace(
            "Die Brücke ist alt.\n: The bridge is old.\n",
            "Die Brücke ist alt.\n: The bridge is old.\n\n"
            "Die Brücke ist *alt*.\n: The bridge is old indeed.\n",
            1,
        ),
        "sentence_twice",
    ),
}


@pytest.mark.parametrize("case", BROKEN_ARTICLES, ids=list(BROKEN_ARTICLES))
def test_broken_article_is_red(tmp_path, source, case):
    breaker, expected = BROKEN_ARTICLES[case]
    broken = breaker(source)
    assert broken != source, "the mutation did not change the fixture"
    found = errors(tmp_path, broken)
    assert any(expected in msg for msg in found), found


def test_a_link_in_the_text_to_a_missing_page_fails_nothing(tmp_path, source):
    wanted = source.replace(
        "[Indefinite Articles](#a1-grammar-articles-unbestimmter-artikel)",
        "[Plurals](#a1-grammar-other-plurals-of-nouns)",
        1,
    )
    assert wanted != source
    assert errors(tmp_path, wanted) == []
    report = validate_file(tmp_path / ARTICLE, tmp_path)
    assert any(
        "wanted page a1-grammar-other-plurals-of-nouns" in m
        for lvl, m in report.items
        if lvl == "INFO"
    ), report.items


def items(tmp_path: Path, text: str, level: str) -> list[str]:
    errors(tmp_path, text)
    report = validate_file(tmp_path / ARTICLE, tmp_path)
    return [m for lvl, m in report.items if lvl == level]


LINK = "[Indefinite Articles](#a1-grammar-articles-unbestimmter-artikel)"


@pytest.mark.parametrize(
    ("target", "near"),
    [
        ("a1-grammar-other-nomen-genus-plurl", "a1-grammar-other-nomen-genus-plural"),
        ("a1-grammar-cases-akusativ", "a1-grammar-cases-akkusativ"),
    ],
)
def test_a_missing_label_close_to_one_that_exists_is_a_broken_link(
    tmp_path, source, target, near
):
    text = source.replace(LINK, f"[More on plurals](#{target})", 1)
    found = errors(tmp_path, text)
    assert any(f"did you mean {near}?" in m for m in found), found


def test_a_missing_label_close_to_one_of_another_level_is_a_wanted_page(
    tmp_path, source
):
    page = tmp_path / "a2/topics/health-and-wellbeing/at-the-doctors.md"
    page.parent.mkdir(parents=True)
    page.write_text(
        "(a2-topics-at-the-doctors)=\n# At the doctor's\n", encoding="utf-8"
    )
    text = source.replace(LINK, "[At the doctor's](#a1-topics-at-the-doctors)", 1)
    assert errors(tmp_path, text) == []
    report = validate_file(tmp_path / ARTICLE, tmp_path)
    assert any(
        "wanted page a1-topics-at-the-doctors" in m
        for lvl, m in report.items
        if lvl == "INFO"
    ), report.items


def test_a_link_to_a_section_anchor_of_another_page_is_not_wanted(tmp_path, source):
    page = tmp_path / "a1/grammar/verbs/modal-verbs.md"
    page.parent.mkdir(parents=True)
    page.write_text(
        "(a1-grammar-verbs-modal-verbs)=\n# Modal verbs\n\n"
        "(a1-grammar-verbs-modal-verbs-can)=\n## Can\n",
        encoding="utf-8",
    )
    text = source.replace(LINK, "[can](#a1-grammar-verbs-modal-verbs-can)", 1)
    assert errors(tmp_path, text) == []
    report = validate_file(tmp_path / ARTICLE, tmp_path)
    assert not any("wanted page" in item[1] for item in report.items), report.items


def test_a_link_with_no_text_to_a_missing_page_is_red(tmp_path, source):
    text = source.replace(LINK, "[](#a1-grammar-other-plurals-of-nouns)", 1)
    found = errors(tmp_path, text)
    assert any("a page not written yet, has no text" in m for m in found), found


def test_a_link_with_no_text_to_a_page_that_exists_is_warned_about(tmp_path, source):
    text = source.replace(LINK, "[](#a1-grammar-articles-unbestimmter-artikel)", 1)
    warned = items(tmp_path, text, "WARN")
    assert any(
        "the link to a1-grammar-articles-unbestimmter-artikel has no text" in m
        for m in warned
    ), warned


def test_a_link_with_its_own_text_is_not_warned_about(tmp_path, source):
    warned = items(tmp_path, source, "WARN")
    assert not any("has no text" in m for m in warned), warned


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        (
            "/a1/grammar/articles/unbestimmter-artikel.md",
            "link a page by its label, [Indefinite Articles]"
            "(#a1-grammar-articles-unbestimmter-artikel)",
        ),
        (
            "../cases/dativ.md",
            "link a page not written yet by the label it will have, "
            "[Indefinite Articles](#a1-grammar-cases-dativ)",
        ),
    ],
)
def test_a_link_by_path_is_red(tmp_path, source, link, expected):
    text = source.replace(LINK, f"[Indefinite Articles]({link})", 1)
    found = errors(tmp_path, text)
    assert any(expected in m for m in found), found


def test_a_link_by_path_to_a_page_without_a_label_names_the_label_it_will_have(
    tmp_path, source
):
    page = tmp_path / "a1/grammar/cases/dativ.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("# Dative\n", encoding="utf-8")
    text = source.replace(LINK, "[Indefinite Articles](../cases/dativ.md)", 1)
    found = errors(tmp_path, text)
    assert any(
        "a link by path to a1/grammar/cases/dativ: link a page by its label, "
        "[Indefinite Articles](#a1-grammar-cases-dativ)" in m
        for m in found
    ), found


def test_a_page_without_a_label_is_red(tmp_path, source):
    text = source.replace("(a1-grammar-articles-bestimmter-artikel)=\n", "", 1)
    found = errors(tmp_path, text)
    assert any(
        "put '(a1-grammar-articles-bestimmter-artikel)=' on the line above" in m
        for m in found
    ), found


def test_a_label_two_pages_share_is_red(tmp_path, source):
    text = source.replace(
        "(a1-grammar-articles-bestimmter-artikel)=", "(a1-grammar-cases-nominativ)=", 1
    )
    found = errors(tmp_path, text)
    assert any("a1-grammar-cases-nominativ" in m and "also" in m for m in found), found


def test_stock_phrase_in_an_example_is_not_prose(tmp_path, source):
    glossed = source.replace(": The harbour is big.", ": The harbour is robust.", 1)
    assert errors(tmp_path, glossed) == []


def related(source: str, page: str) -> str:
    """The article with one more page listed under Related articles."""
    label = label_of(page.lstrip("/").removesuffix(".md"))
    return source[: source.rindex(":::")] + f"{label}\n:::\n"


def write_index(tmp_path: Path, directory: str, *entries: str) -> None:
    index = tmp_path / directory / "index.md"
    index.parent.mkdir(parents=True, exist_ok=True)
    toctree = "\n".join(entries)
    index.write_text(f"# Index\n\n```{{toctree}}\n{toctree}\n```\n", encoding="utf-8")


FLAT_ARTICLE = "a1/grammar/bestimmter-artikel.md"


def write_page(tmp_path: Path, name: str) -> None:
    page = tmp_path / name
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(labelled(name), encoding="utf-8")


def test_related_link_to_a_toctree_neighbour_is_red(tmp_path, source):
    write_index(tmp_path, "a1/grammar", "bestimmter-artikel", "sein")
    write_page(tmp_path, "a1/grammar/sein.md")
    found = errors(tmp_path, related(source, "/a1/grammar/sein.md"), FLAT_ARTICLE)
    assert any("next to this article in the toctree" in msg for msg in found), found


def test_related_link_past_a_toctree_neighbour_passes(tmp_path, source):
    write_index(tmp_path, "a1/grammar", "bestimmter-artikel", "haben", "sein")
    write_page(tmp_path, "a1/grammar/sein.md")
    linked = related(source, "/a1/grammar/sein.md")
    assert errors(tmp_path, linked, FLAT_ARTICLE) == []


def test_related_link_inside_the_subcategory_is_red(tmp_path, source):
    write_page(tmp_path, "a1/grammar/articles/negativartikel.md")
    found = errors(tmp_path, related(source, "a1/grammar/articles/negativartikel"))
    assert any("same subcategory" in msg for msg in found), found


def test_related_link_to_a_subcategory_neighbour_is_reported_once(tmp_path, source):
    write_index(tmp_path, "a1/grammar/articles", "bestimmter-artikel", "negativartikel")
    write_page(tmp_path, "a1/grammar/articles/negativartikel.md")
    linked = related(source, "/a1/grammar/articles/negativartikel.md")
    assert len(errors(tmp_path, linked)) == 1


@pytest.mark.parametrize(
    "target",
    [
        "a1/grammar/articles/index.md",
        "a1/grammar/articles.md",
        "a1/grammar/sein.md",
        "a2/grammar/articles/adjektivendungen.md",
    ],
)
def test_related_link_outside_the_subcategory_passes(tmp_path, source, target):
    write_page(tmp_path, target)
    assert errors(tmp_path, related(source, f"/{target}")) == []


def test_subcategory_rule_reads_only_related_articles(tmp_path, source):
    prerequisites = source.replace(
        "## The forms",
        ":::{admonition} Prerequisites\n:class: note\n"
        "- [Indefinite Articles](#a1-grammar-articles-unbestimmter-artikel)\n"
        ":::\n\n## The forms",
        1,
    )
    assert "same subcategory" not in " ".join(errors(tmp_path, prerequisites))


def vocabulary_findings(
    tmp_path: Path, words: int = 10, name: str = "regular-verbs-1"
) -> list[tuple[str, str]]:
    article = tmp_path / f"a1/vocabulary/{name}.md"
    article.parent.mkdir(parents=True)
    rows = "".join(f"| Wort {n} | word {n} |\n" for n in range(words))
    article.write_text(
        "# Regular verbs: Top 10\n\nThe most common regular verbs, with their past.\n\n"
        f"## The words\n\n| German | English |\n|---|---|\n{rows}\n"
        "## Summary\n\nSand, sea and sun.\n",
        encoding="utf-8",
    )
    return validate_file(article, tmp_path).items


def vocabulary_errors(tmp_path: Path, **kwargs) -> list[str]:
    return [
        msg for lvl, msg in vocabulary_findings(tmp_path, **kwargs) if lvl == "ERROR"
    ]


@pytest.mark.parametrize("words", [5, 25])
def test_vocabulary_pack_outside_its_size_warns_and_does_not_fail(tmp_path, words):
    items = vocabulary_findings(tmp_path, words)
    assert any(lvl == "WARN" and f"{words} words" in msg for lvl, msg in items), items
    assert not any(lvl == "ERROR" and "word list" in msg for lvl, msg in items)


def test_vocabulary_pack_of_its_size_raises_nothing(tmp_path):
    items = vocabulary_findings(tmp_path, 10)
    assert not any("word list" in msg for _lvl, msg in items), items


def test_pack_without_a_running_number_is_red(tmp_path):
    found = vocabulary_errors(tmp_path, name="regular-verbs")
    assert any("running number" in msg for msg in found), found


@pytest.mark.parametrize(
    ("mode", "writer", "words"),
    [("passage", "", 6), ("correspondence", "lina:\n", 7)],
)
def test_short_model_text_is_red(tmp_path, mode, writer, words):
    article = tmp_path / "a1/writing/postcard.md"
    article.parent.mkdir(parents=True)
    filler = "Writing a postcard is a small, friendly task. " * 6
    presenters = "lina" if mode == "passage" else "lina, roman"
    reply = "" if mode == "passage" else "\nroman:\nDanke!\n: Thanks!\n"
    article.write_text(
        f"# A Postcard\n\n{filler}\n\n"
        ":::{audio-examples}\n:track: a1/writing/postcard\n:title: Eine Postkarte\n"
        f":mode: {mode}\n:presenters: {presenters}\n\n{writer}"
        "Liebe Anna,\nviele Grüße aus Hamburg.\n"
        f": Dear Anna,\n: greetings from Hamburg.\n{reply}:::\n",
        encoding="utf-8",
    )
    found = [
        msg for lvl, msg in validate_file(article, tmp_path).items if lvl == "ERROR"
    ]
    assert any(f"model text is {words} words" in msg for msg in found), found


SHORT_BLOCKS = {
    "examples": (
        "lina",
        "Ich trinke Tee.\n: I drink tea.\n\nDu trinkst Kaffee.\n: You drink coffee.\n\n"
        "Er trinkt Wasser.\n: He drinks water.\n",
    ),
    "dialogue": (
        "lina, roman",
        "lina: Hast du Zeit?\n: Do you have time?\n"
        "roman: Ja, um drei.\n: Yes, at three.\n"
        "lina: Super, bis dann.\n: Great, see you then.\n",
    ),
    "correspondence": (
        "lina, roman",
        "lina:\nKommst du heute?\n: Are you coming today?\n\n"
        "roman:\nJa, um acht.\n: Yes, at eight.\n",
    ),
}


def short_block_errors(tmp_path: Path, mode: str) -> list[str]:
    article = tmp_path / "a1/grammar/short.md"
    article.parent.mkdir(parents=True)
    presenters, body = SHORT_BLOCKS[mode]
    article.write_text(
        "# Short\n\n"
        ":::{audio-examples}\n:track: a1/grammar/short\n:title: Kurz\n"
        f":title-en: Short\n:mode: {mode}\n:presenters: {presenters}\n\n{body}:::\n",
        encoding="utf-8",
    )
    return [
        msg for lvl, msg in validate_file(article, tmp_path).items if lvl == "ERROR"
    ]


@pytest.mark.parametrize("mode", ["dialogue", "correspondence"])
def test_conversation_is_not_held_to_the_track_example_count(tmp_path, mode):
    found = short_block_errors(tmp_path, mode)
    assert not any("a track carries" in msg for msg in found), found


def test_short_examples_block_is_red(tmp_path):
    found = short_block_errors(tmp_path, "examples")
    assert any("3 examples (a track carries" in msg for msg in found), found


def test_review_rubric_is_well_formed():
    import yaml

    from ol.authoring.specs_data import SPECS_PATH

    rubric = yaml.safe_load(
        (SPECS_PATH.parent / "review-rubric.yml").read_text(encoding="utf-8")
    )
    assert rubric["answers"] == ["pass", "concern", "fail"]
    ids = [item["id"] for item in rubric["items"]]
    assert len(ids) == len(set(ids))
    for item in rubric["items"]:
        assert item["question"].strip() and item["fail_when"].strip() and item["area"]


FIRST_BOX = (
    ":::{ol-examples}\n:presenters: emilia\n{article}`Der` Hafen ist groß.\n"
    ': The harbour is big.\n\n{article}`Die` Brücke heißt „Alsterbrücke".\n'
    ': The bridge is called "Alsterbrücke".\n\n'
    "{article}`Die` Schiffe sind im Hafen.\n: The ships are in the harbour.\n:::\n"
)
DIALOGUE_BOX = (
    ":::{ol-examples}\n:mode: dialogue\n:presenters: emilia, deniz\n"
    "emilia: Wo ist {article}`der` Hafen?\n: Where is the harbour?\n"
    "deniz: {article}`Der` Hafen ist dort.\n: The harbour is over there.\n:::\n"
)


def with_dialogue(source: str, box: str = DIALOGUE_BOX) -> str:
    assert FIRST_BOX in source
    return source.replace(FIRST_BOX, box, 1)


def test_a_dialogue_box_passes(tmp_path, source):
    assert errors(tmp_path, with_dialogue(source)) == []


BROKEN_DIALOGUES = {
    "an unknown mode": (
        lambda box: box.replace(":mode: dialogue", ":mode: pairs"),
        ":mode: is examples or dialogue, not 'pairs'",
    ),
    "one presenter": (
        lambda box: box.replace("emilia, deniz", "emilia"),
        "names its two presenters",
    ),
    "three presenters": (
        lambda box: box.replace("emilia, deniz", "emilia, deniz, max"),
        "names its two presenters",
    ),
    "a line with no speaker": (
        lambda box: box.replace("deniz: {article}", "{article}"),
        "opens with its presenter's slug",
    ),
    "a speaker not listed": (
        lambda box: box.replace("deniz: {article}", "max: {article}"),
        "said by 'max', whom :presenters: does not list",
    ),
    "a silent presenter": (
        lambda box: box.replace("deniz: {article}", "emilia: {article}"),
        "'deniz' says nothing in the dialogue",
    ),
    "one line": (
        lambda box: box.replace(
            "deniz: {article}`Der` Hafen ist dort.\n: The harbour is over there.\n",
            "",
        ),
        "has 2 to 4 lines, not 1",
    ),
    "five lines": (
        lambda box: box.replace(
            ":::\n",
            "emilia: Danke.\n: Thanks.\ndeniz: Bitte.\n: You're welcome.\n"
            "emilia: Tschüss.\n: Bye.\n:::\n",
        ),
        "has 2 to 4 lines, not 5",
    ),
    "a sentence twice": (
        lambda box: box.replace(
            "deniz: {article}`Der` Hafen ist dort.", "deniz: Wo ist der Hafen?"
        ),
        "gives the sentence 'Wo ist der Hafen?' twice",
    ),
}


@pytest.mark.parametrize("case", BROKEN_DIALOGUES, ids=list(BROKEN_DIALOGUES))
def test_broken_dialogue_box_is_red(tmp_path, source, case):
    breaker, expected = BROKEN_DIALOGUES[case]
    box = breaker(DIALOGUE_BOX)
    found = errors(tmp_path, with_dialogue(source, box))
    assert any(expected in msg for msg in found), found


def test_an_examples_box_still_names_one_presenter(tmp_path, source):
    box = FIRST_BOX.replace(":presenters: emilia", ":presenters: emilia, deniz")
    found = errors(tmp_path, source.replace(FIRST_BOX, box, 1))
    assert any("names one presenter" in msg for msg in found), found


def lead_findings(title: str, lead: str) -> list[str]:
    from ol.authoring.validate import Report, check_direct_address

    rep = Report(Path("page.md"))
    check_direct_address(rep, f"# {title}\n\n{lead}\n\n## Phrases\n")
    return [text for _, text in rep.items if text.startswith("OL-W27")]


@pytest.mark.parametrize(
    "lead",
    [
        "You use *der* for men and *die* for women.",
        "To say how you feel in English, start with *I feel*.",
        "You say *Guten Tag* to someone you don't know.",
    ],
)
def test_you_in_a_lead_is_not_flagged(lead):
    assert lead_findings("Definite Articles", lead) == []


@pytest.mark.parametrize(
    "lead",
    [
        "After this page you can use *der*, *die* and *das*.",
        "In this article the three articles are compared.",
        "Learn how to use *der* for men.",
    ],
)
def test_a_lead_that_talks_about_the_page_is_an_error(lead):
    found = lead_findings("Definite Articles", lead)
    assert len(found) == 1 and "stock opener" in found[0], found


def test_a_page_in_the_second_toctree_of_a_group_index_is_no_orphan(tmp_path):
    group = tmp_path / "a1/topics/family"
    group.mkdir(parents=True)
    for name in ("family-1", "a-family-dinner"):
        (group / f"{name}.md").write_text(labelled(f"a1/topics/family/{name}.md"))
    index = group / "index.md"
    index.write_text(
        "(a1-topics-family-index)=\n# Family\n\nThe words of the family.\n\n"
        "```{toctree}\n:maxdepth: 1\n\nfamily-1\n```\n\n"
        "```{toctree}\n:maxdepth: 1\n:caption: Situations\n\na-family-dinner\n```\n",
        encoding="utf-8",
    )
    report = validate_file(index, tmp_path)
    assert not [m for _, m in report.items if m.startswith("OL-I5")], report.items


def test_a_page_in_no_toctree_of_a_group_index_is_an_orphan(tmp_path):
    group = tmp_path / "a1/topics/family"
    group.mkdir(parents=True)
    for name in ("family-1", "a-family-dinner"):
        (group / f"{name}.md").write_text(labelled(f"a1/topics/family/{name}.md"))
    index = group / "index.md"
    index.write_text(
        "(a1-topics-family-index)=\n# Family\n\nThe words of the family.\n\n"
        "```{toctree}\n:maxdepth: 1\n\nfamily-1\n```\n",
        encoding="utf-8",
    )
    report = validate_file(index, tmp_path)
    found = [m for _, m in report.items if m.startswith("OL-I5")]
    assert found and "a-family-dinner.md" in found[0], report.items


def examples_box(count: int, start: int = 0) -> str:
    """An examples box of ``count`` different sentences."""
    pairs = "\n".join(
        f"{{article}}`Der` Hafen {number} ist groß.\n: Harbour {number} is big.\n"
        for number in range(start, start + count)
    )
    return f":::{{ol-examples}}\n:presenters: emilia\n{pairs}:::\n"


def test_an_examples_box_over_the_limit_fails(tmp_path, source):
    found = errors(tmp_path, with_dialogue(source, examples_box(5)))

    assert any("5 examples (maximum 4" in msg for msg in found), found


def tab_set(*boxes: str) -> str:
    """A tab set of the register tabs, one box in each."""
    labels = ("Formal (Sie)", "Informal (du)")
    tabs = "".join(
        f"::::{{tab-item}} {label}\n{box}::::\n\n"
        for label, box in zip(labels, boxes, strict=False)
    )
    return f":::::{{tab-set}}\n\n{tabs}:::::\n"


def test_a_grammar_section_over_its_examples_fails(tmp_path, source):
    found = errors(tmp_path, with_dialogue(source, examples_box(4)))

    assert any("has 4 inline examples (maximum 3)" in msg for msg in found), found


def test_a_tab_set_counts_as_its_largest_tab(tmp_path, source):
    tabs = tab_set(examples_box(3), examples_box(3, start=3))

    assert errors(tmp_path, with_dialogue(source, tabs)) == []


def test_a_tab_over_the_section_limit_fails(tmp_path, source):
    tabs = tab_set(examples_box(2), examples_box(4, start=2))
    found = errors(tmp_path, with_dialogue(source, tabs))

    assert any("has 4 inline examples (maximum 3)" in msg for msg in found), found
