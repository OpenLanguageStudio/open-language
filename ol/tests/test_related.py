"""Related articles lists pages by label, and is held to its rules."""

from __future__ import annotations

from pathlib import Path

import pytest
from test_validate import ARTICLE, FIXTURE, errors, write_index, write_page

from ol.authoring.validate import validate_file

FLAT_ARTICLE = "a1/grammar/bestimmter-artikel.md"
LISTED = (
    "a1-grammar-cases-nominativ\na1-grammar-cases-akkusativ\n"
    "a1-grammar-other-nomen-genus-plural\n"
)


@pytest.fixture
def source() -> str:
    return FIXTURE.read_text(encoding="utf-8")


def listing(source: str, *labels: str) -> str:
    """The article with Related articles listing ``labels``."""
    return source.replace(LISTED, "".join(f"{label}\n" for label in labels), 1)


def items(tmp_path: Path, text: str, name: str = ARTICLE):
    errors(tmp_path, text, name)
    return validate_file(tmp_path / name, tmp_path).items


class TestRelatedArticles:
    def test_labels_of_pages_pass(self, tmp_path, source):
        write_page(tmp_path, "a1/grammar/other/sein.md")
        text = listing(source, "a1-grammar-other-sein", "a1-grammar-cases-nominativ")
        assert errors(tmp_path, text) == []

    @pytest.mark.parametrize(
        ("labels", "expected"),
        [
            (("a1-grammar-other-missing",), "which is the label of no page"),
            (("a1-grammar-articles-bestimmter-artikel",), "lists the page itself"),
            (
                ("a1-grammar-cases-nominativ", "a1-grammar-cases-nominativ"),
                "is listed twice",
            ),
        ],
    )
    def test_a_bad_entry_is_red(self, tmp_path, source, labels, expected):
        found = errors(tmp_path, listing(source, *labels))
        assert any(expected in m for m in found), found

    @pytest.mark.parametrize(
        "comment",
        [
            "<!-- OL-S1 bent: the title needs its six words -->\n",
            "<!-- OL-S1 bent: the title\n     needs its six words -->\n",
        ],
    )
    def test_a_label_with_a_comment_before_its_title_is_a_page(
        self, tmp_path, source, comment
    ):
        page = tmp_path / "a1/grammar/other/sein.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(
            f"(a1-grammar-other-sein)=\n{comment}# Page\n", encoding="utf-8"
        )
        text = listing(source, "a1-grammar-other-sein", "a1-grammar-cases-nominativ")
        assert errors(tmp_path, text) == []

    def test_an_entry_is_held_to_the_subcategory_rule(self, tmp_path, source):
        write_page(tmp_path, "a1/grammar/articles/negativartikel.md")
        found = errors(tmp_path, listing(source, "a1-grammar-articles-negativartikel"))
        assert any("same subcategory" in m for m in found), found

    def test_an_entry_is_held_to_the_toctree_neighbour_rule(self, tmp_path, source):
        write_index(tmp_path, "a1/grammar", "bestimmter-artikel", "sein")
        write_page(tmp_path, "a1/grammar/sein.md")
        text = listing(source, "a1-grammar-sein").replace(
            "(a1-grammar-articles-bestimmter-artikel)=",
            "(a1-grammar-bestimmter-artikel)=",
        )
        found = errors(tmp_path, text, FLAT_ARTICLE)
        assert any("next to this article in the toctree" in m for m in found), found

    def test_front_matter_related_is_red(self, tmp_path, source):
        text = source.replace("---\n", "---\nrelated: [/a1/grammar/cases/dativ]\n", 1)
        found = errors(tmp_path, text)
        assert any("front matter 'related:' is retired" in m for m in found), found

    def test_a_list_of_links_in_place_of_the_directive_is_red(self, tmp_path, source):
        text = source.replace(
            f":::{{related-articles}}\n{LISTED}:::\n",
            "- [](#a1-grammar-cases-nominativ)\n",
            1,
        )
        found = errors(tmp_path, text)
        assert any("':::{related-articles}'" in m for m in found), found

    def test_the_directive_outside_its_section_is_red(self, tmp_path, source):
        text = source.replace(
            "## Summary",
            ":::{related-articles}\na1-grammar-cases-dativ\n:::\n\n## Summary",
            1,
        )
        found = errors(tmp_path, text)
        assert any("related-articles" in m for m in found), found
