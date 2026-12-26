"""The term lists, the glossary entries and the first use of a term."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from ol.authoring.glossary import TERMS_FILE, load_terms, prose, term_uses
from ol.authoring.validate import validate_file

CONFIG = "language: German\nlanguage_code: de\n"
SHIPPED_LIST = Path(__file__).parents[1] / "authoring" / TERMS_FILE
SHIPPED_TERMS = {
    "adverb",
    "clause",
    "comparative",
    "conjugation",
    "conjunction",
    "direct object",
    "imperative",
    "indirect object",
    "infinitive",
    "main clause",
    "negation",
    "object",
    "personal pronoun",
    "preposition",
    "pronoun",
    "relative clause",
    "subject",
    "subordinate clause",
    "superlative",
}
GLOSSARY_PAGE = """# Glossary

Grammar has its own words, each explained here in one plain sentence with one example.

## Parts of speech

```{glossary}
Noun : Nomen
  A word that names a person, place or thing. *Example: der Hund, the dog.*

Dative case : Dativ
  The case of the indirect object. *Example: mit dem Hund, with the dog.*
```
"""


@pytest.fixture
def repository(tmp_path):
    (tmp_path / "open-language.yml").write_text(CONFIG, encoding="utf-8")
    (tmp_path / "glossary-terms.yml").write_text(
        "terms:\n  - noun\n  - term: dative case\n    forms: [dative]\n",
        encoding="utf-8",
    )
    return tmp_path


@pytest.fixture
def shipped_items(monkeypatch):
    """Put back the list this package ships, and give its items as written."""
    monkeypatch.setattr("ol.authoring.glossary.SHARED_TERMS", SHIPPED_LIST)
    return yaml.safe_load(SHIPPED_LIST.read_text(encoding="utf-8"))["terms"]


def glossary_page_errors(root: Path, text: str) -> list[str]:
    page = root / "glossary.md"
    page.write_text(text, encoding="utf-8")
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def test_the_shared_list_is_read(shipped_items):
    forms = load_terms(None)
    assert set(forms.values()) == SHIPPED_TERMS
    assert forms["pronouns"] == "pronoun"
    assert forms["negated"] == "negation"


def test_every_shared_term_parses_and_no_form_collides(shipped_items):
    owners: dict[str, set[str]] = {}
    terms = []
    for item in shipped_items:
        if isinstance(item, str):
            term, extra = item, []
        else:
            assert set(item) <= {"term", "forms"}, item
            term, extra = item["term"], item.get("forms", [])
        terms.append(term.lower())
        for form in (term, f"{term}s", *extra):
            owners.setdefault(form.lower(), set()).add(term.lower())

    assert sorted(terms) == sorted(set(terms))
    assert {form: found for form, found in owners.items() if len(found) > 1} == {}
    assert load_terms(None) == {form: found.pop() for form, found in owners.items()}


def test_both_lists_are_read(repository, monkeypatch):
    (repository / "shared.yml").write_text("terms: [verb]\n", encoding="utf-8")
    monkeypatch.setattr("ol.authoring.glossary.SHARED_TERMS", repository / "shared.yml")
    forms = load_terms(repository)
    assert forms["verb"] == "verb"
    assert forms["verbs"] == "verb"
    assert forms["dative"] == "dative case"


def test_every_listed_term_with_its_entry_passes(repository):
    assert glossary_page_errors(repository, GLOSSARY_PAGE) == []


def test_a_listed_term_with_no_entry_is_red(repository):
    text = GLOSSARY_PAGE.replace("Noun : Nomen", "Pronoun : Pronomen", 1)
    assert any(
        "'noun' has no glossary entry" in m
        for m in glossary_page_errors(repository, text)
    )


def test_a_term_with_two_entries_is_red(repository):
    text = GLOSSARY_PAGE.replace(
        "```\n",
        "\nNoun\n  Another word for a thing. *Example: der Tisch, the table.*\n```\n",
    )
    assert any(
        "'noun' has 2 entries" in m for m in glossary_page_errors(repository, text)
    )


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ((" *Example: der Hund, the dog.*", ""), "has no example"),
        (
            (" names a person, place or thing.", " names things. It is common."),
            "2 sentences",
        ),
        (
            ("A word that names", "A " + "word " * 30 + "that names"),
            "words (maximum 30)",
        ),
    ],
)
def test_a_badly_shaped_entry_is_red(repository, change, expected):
    found = glossary_page_errors(repository, GLOSSARY_PAGE.replace(*change, 1))
    assert any(expected in msg for msg in found), found


def test_a_page_with_no_glossary_directive_is_red(repository):
    text = "# Glossary\n\n" + "A long page of text with no entries. " * 10 + "\n\n"
    found = glossary_page_errors(repository, text)
    assert any("no {glossary} directive" in msg for msg in found), found


def test_an_entry_may_give_the_term_in_several_forms(repository):
    text = GLOSSARY_PAGE.replace("Noun : Nomen\n", "Noun\nNomen\n", 1)
    assert glossary_page_errors(repository, text) == []


class TestUses:
    forms = {
        "noun": "noun",
        "nouns": "noun",
        "dative case": "dative case",
        "case": "case",
    }

    def test_a_bare_word_is_a_use(self):
        assert term_uses("A noun here.", self.forms) == [("noun", False)]

    def test_a_form_is_the_term(self):
        assert term_uses("Two Nouns here.", self.forms) == [("noun", False)]

    def test_the_role_is_a_linked_use(self):
        assert term_uses("A {term}`noun`.", self.forms) == [("noun", True)]

    def test_the_role_may_name_its_target(self):
        assert term_uses("Two {term}`names <noun>`.", self.forms) == [("noun", True)]

    def test_the_longest_term_wins(self):
        assert term_uses("The dative case.", self.forms) == [("dative case", False)]

    def test_part_of_a_word_is_not_a_use(self):
        assert term_uses("A pronoun.", self.forms) == []

    def test_another_role_is_not_a_use(self):
        assert term_uses("{stack}`noun | noun`", self.forms) == []

    def test_the_text_of_a_link_to_an_article_is_a_linked_use(self):
        assert term_uses("[The noun](/a1/noun.md)", self.forms) == [("noun", True)]

    def test_the_text_of_a_link_off_the_site_is_not_a_use(self):
        assert term_uses("[The noun](https://example.org/noun)", self.forms) == []

    def test_a_link_address_is_not_a_use(self):
        assert term_uses("[here](/a1/noun.md)", self.forms) == []

    def test_uses_keep_their_order_around_a_link(self):
        text = "A noun, [the case](/a1/case.md), then a {term}`dative case`."
        assert term_uses(text, self.forms) == [
            ("noun", False),
            ("case", True),
            ("dative case", True),
        ]


def test_the_shared_list_leaves_out_everyday_words(shipped_items):
    terms = set(load_terms(None).values())
    for word in ("question word", "noun", "verb", "plural", "past tense"):
        assert word not in terms


FIXTURE = Path(__file__).parent / "fixtures" / "how-to-article.md"
ARTICLE = "a1/how-to/greetings.md"
SENTENCE = "Strangers and customers get the formal greeting."
LEAD = "Saying hello in German depends"
EXPLANATION = "A German greeting is a small choice"


def article_errors(root: Path, text: str) -> list[str]:
    page = root / ARTICLE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return [m for lvl, m in validate_file(page, root).items if lvl == "ERROR"]


def test_a_first_use_that_is_linked_passes(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE, f"{SENTENCE} A {{term}}`noun` comes next, then a noun.", 1
    )
    assert article_errors(repository, text) == []


def test_a_first_use_whose_sentence_links_to_an_article_passes(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE,
        f"{SENTENCE} A noun names a thing, as in [introductions](#a1-how-to-introduce-yourself).",
        1,
    )
    assert article_errors(repository, text) == []


def test_a_first_use_whose_sentence_links_to_a_wanted_page_passes(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE,
        f"{SENTENCE} A noun names a thing ([more on nouns](#a1-grammar-nouns)).",
        1,
    )
    assert article_errors(repository, text) == []


def test_a_first_use_as_the_text_of_a_link_to_an_article_passes(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE, f"{SENTENCE} Each [noun](#a1-grammar-nouns) has a gender.", 1
    )
    assert article_errors(repository, text) == []


def test_a_link_in_the_next_sentence_does_not_meet_the_first_use(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE,
        f"{SENTENCE} A noun names a thing. More in [Nouns](#a1-grammar-nouns).",
        1,
    )
    found = article_errors(repository, text)
    assert any("first use of the term 'noun'" in msg for msg in found), found


def test_a_link_off_the_site_does_not_meet_the_first_use(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE, f"{SENTENCE} A noun names a thing ([a list](https://e.org)).", 1
    )
    found = article_errors(repository, text)
    assert any("first use of the term 'noun'" in msg for msg in found), found


def test_an_unlinked_first_use_is_red(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        SENTENCE, f"{SENTENCE} A noun comes next, then a {{term}}`noun`.", 1
    )
    found = article_errors(repository, text)
    assert any("first use of the term 'noun'" in msg for msg in found), found


def test_a_term_in_an_example_or_a_heading_is_exempt(repository):
    text = (
        FIXTURE.read_text(encoding="utf-8")
        .replace("## Formal or casual", "## Formal nouns", 1)
        .replace("Guten Tag, Frau Weber.", "Noun.", 1)
    )
    assert article_errors(repository, text) == []


def test_the_term_a_page_is_about_is_exempt_on_that_page(repository):
    text = (
        FIXTURE.read_text(encoding="utf-8")
        .replace("# Greet someone", "# Use a noun", 1)
        .replace(SENTENCE, f"{SENTENCE} A noun comes next.", 1)
    )
    assert article_errors(repository, text) == []


def test_a_term_first_used_in_the_opening_paragraph_is_linked_there(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        EXPLANATION, f"Each noun has a gender. {EXPLANATION}", 1
    )
    found = article_errors(repository, text)
    assert any("first use of the term 'noun'" in m for m in found), found


def test_a_term_linked_in_the_lead_is_red(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        LEAD, "Saying hello in German uses a {term}`noun` and depends", 1
    )
    text = text.replace(
        EXPLANATION, f"Each {{term}}`noun` has a gender. {EXPLANATION}", 1
    )
    found = article_errors(repository, text)
    assert any("the lead holds no links" in m for m in found), found


def test_a_page_linked_in_the_lead_is_red(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        LEAD, "Saying hello in [German](#a1-grammar-nouns) depends", 1
    )
    found = article_errors(repository, text)
    assert any("the lead holds no links" in m for m in found), found


def test_a_link_off_the_site_in_the_lead_is_not_a_page_link(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        LEAD, "Saying hello in [German](https://e.org) depends", 1
    )
    found = article_errors(repository, text)
    assert not any("the lead holds no links" in m for m in found), found


def test_a_term_in_the_lead_is_linked_at_its_first_use_in_the_body(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        LEAD, "Saying hello in German uses a noun and depends", 1
    )
    text = text.replace(
        EXPLANATION, f"Each {{term}}`noun` has a gender. {EXPLANATION}", 1
    )
    assert article_errors(repository, text) == []


def test_a_term_in_the_lead_left_unlinked_in_the_body_is_red(repository):
    text = FIXTURE.read_text(encoding="utf-8").replace(
        LEAD, "Saying hello in German uses a noun and depends", 1
    )
    text = text.replace(EXPLANATION, f"Each noun has a gender. {EXPLANATION}", 1)
    found = article_errors(repository, text)
    assert any("first use of the term 'noun'" in m for m in found), found


def test_a_label_in_related_articles_is_not_a_use_of_a_term():
    from ol.authoring.page import parse

    blocks = parse(
        "## Related articles\n\n:::{related-articles}\n"
        "a1-grammar-pronouns-personalpronomen\n:::\n"
    )
    assert prose(blocks) == []
