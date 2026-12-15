"""The build draws Related articles from the directive, grouped by kind."""

from __future__ import annotations

import re

import pytest
from sphinx.errors import SphinxError
from test_link_boxes import COURSE, Build, index, situation

from ol.tests.pages import labelled

PAGES = {
    "index": index("Course", "a1/index", "b1/index"),
    "a1/index": index("A1", "how-to/index"),
    "a1/how-to/index": index("How to", "greet", "thank"),
    "a1/how-to/greet": "# Greet\n\nText.\n",
    "a1/how-to/thank": "# Thank\n\nText.\n",
    "a1/grammar/verbs": "# Verbs\n\nText.\n",
    "a1/grammar/cases": "# Cases\n\nText.\n",
    "a1/vocabulary/food-1": "# Food\n\nText.\n",
    "a1/writing/letter-1": "# Letter\n\nText.\n",
    "a1/topics/people/at-a-party": situation("At a party", "a1/how-to/greet"),
    "a1/extra": "# Extra\n\nText.\n",
    "b1/index": index("B1", "grammar/past"),
    "b1/grammar/past": "# Past\n\nText.\n",
}


def page(*labels: str, title: str = "Page") -> str:
    """A page whose Related articles lists ``labels``."""
    listed = "".join(f"{label}\n" for label in labels)
    return (
        f"# {title}\n\nText.\n\n## Related articles\n\n"
        f":::{{related-articles}}\n{listed}:::\n"
    )


def named(pages: dict[str, str]) -> dict[str, str]:
    return {k.replace("__", "/").replace("_", "-"): v for k, v in pages.items()}


def with_labels(pages: dict[str, str]) -> dict[str, str]:
    """Every page with its label above its title."""
    return {name: labelled(name, text) for name, text in pages.items()}


def course(tmp_path, **pages: str):
    done = Build(tmp_path, extension="ol.docs.related")
    return done.run(with_labels({**PAGES, **named(pages)}))


def stopped(tmp_path, **pages: str) -> str:
    """The warnings of a build that stops, which must name the page at fault."""
    done = Build(tmp_path, extension="ol.docs.related")
    with pytest.raises(SphinxError):
        done.run(with_labels({**PAGES, **named(pages)}))
    return done.warnings.getvalue()


def section(done: Build, name: str) -> str:
    html = done.html(name)
    found = re.search(r'<section id="related-articles">.*?</section>', html, re.S)
    return found.group(0) if found else ""


def kinds(done: Build, name: str) -> list[str]:
    return re.findall(
        r'<p class="ol-related-kind"><strong>(.*?)</strong></p>', section(done, name)
    )


def links(done: Build, name: str) -> list[list[str]]:
    items = re.findall(r"<li>(.*?)</li>", section(done, name), re.S)
    return [re.sub(r"<[^>]+>", "", item).split() for item in items]


class TestRelatedSection:
    def test_the_directive_draws_its_list_in_the_pages_own_section(self, tmp_path):
        done = course(tmp_path, a1__extra=page("a1-grammar-verbs"))
        drawn = section(done, "a1/extra")
        assert "<h2>Related articles" in drawn
        assert links(done, "a1/extra") == [["Verbs"]]

    def test_the_section_is_named_in_the_pages_contents(self, tmp_path):
        done = course(tmp_path, a1__extra=page("a1-grammar-verbs"))
        toc = done.app.env.tocs["a1/extra"].astext()
        assert "Related articles" in toc

    def test_pages_are_grouped_by_kind_in_category_order(self, tmp_path):
        done = course(
            tmp_path,
            a1__extra=page(
                "a1-vocabulary-food-1",
                "a1-extra2",
                "a1-grammar-verbs",
                "a1-topics-people-at-a-party",
                "a1-how-to-thank",
            ),
            a1__extra2="# Extra two\n\nText.\n",
        )
        assert kinds(done, "a1/extra") == [
            "How to",
            "Situations",
            "Grammar",
            "Vocabulary",
            "More",
        ]

    def test_a_situation_is_grouped_apart_from_the_topics_beside_it(self, tmp_path):
        done = course(
            tmp_path,
            a1__extra=page("a1-topics-people-family-1", "a1-topics-people-at-a-party"),
            a1__topics__people__family_1="# Family\n\nText.\n",
        )
        assert kinds(done, "a1/extra") == ["Situations", "Topics"]
        assert links(done, "a1/extra") == [["At", "a", "party"], ["Family"]]

    def test_links_keep_the_authors_order_within_a_kind(self, tmp_path):
        done = course(tmp_path, a1__extra=page("a1-grammar-verbs", "a1-grammar-cases"))
        assert links(done, "a1/extra") == [["Verbs"], ["Cases"]]

    def test_a_page_of_another_level_carries_its_badge_and_one_of_the_same_does_not(
        self, tmp_path
    ):
        done = course(tmp_path, a1__extra=page("b1-grammar-past", "a1-grammar-verbs"))
        assert links(done, "a1/extra") == [["Past", "B1"], ["Verbs"]]

    def test_a_label_follows_its_page_when_the_page_moves(self, tmp_path):
        moved = {
            "a1/grammar/tenses/verbs": "(a1-grammar-verbs)=\n# Verbs\n\nText.\n",
        }
        done = Build(tmp_path, extension="ol.docs.related")
        pages = with_labels({**PAGES, "a1/extra": page("a1-grammar-verbs")})
        pages.pop("a1/grammar/verbs")
        done.run({**pages, **moved})
        assert links(done, "a1/extra") == [["Verbs"]]
        assert "tenses/verbs" in section(done, "a1/extra")

    def test_the_section_holds_no_nested_section_and_no_link_box_class(self, tmp_path):
        done = course(tmp_path, a1__extra=page("a1-grammar-verbs"))
        drawn = section(done, "a1/extra")
        assert "ol-links" not in drawn
        assert drawn.count("<section") == 1

    def test_a_how_to_article_folds_in_the_situations_naming_it(self, tmp_path):
        done = course(tmp_path)
        assert kinds(done, "a1/how-to/greet") == ["Situations"]
        assert links(done, "a1/how-to/greet") == [["At", "a", "party"]]

    def test_a_situation_folds_in_the_how_to_articles_it_names(self, tmp_path):
        done = course(tmp_path)
        assert kinds(done, "a1/topics/people/at-a-party") == ["How to"]
        assert links(done, "a1/topics/people/at-a-party") == [["Greet"]]

    def test_folded_links_follow_the_pages_own_entries_in_their_kind(self, tmp_path):
        done = course(
            tmp_path,
            a1__how_to__greet=page("a1-how-to-thank", "a1-grammar-verbs"),
        )
        assert kinds(done, "a1/how-to/greet") == ["How to", "Situations", "Grammar"]

    def test_an_empty_directive_draws_the_folded_links(self, tmp_path):
        done = course(tmp_path, a1__how_to__greet=page(title="Greet"))
        assert links(done, "a1/how-to/greet") == [["At", "a", "party"]]

    def test_a_page_with_no_links_has_no_section(self, tmp_path):
        done = course(tmp_path)
        assert section(done, "a1/how-to/thank") == ""

    def test_the_boxes_draw_nothing_where_the_section_is_drawn(self, tmp_path):
        done = Build(tmp_path, extension="ol.docs.related").run(COURSE)
        assert "ol-links" not in done.html("a1/how-to/say-hello")
        assert "ol-links" not in done.html("a1/topics/people/at-a-party")
        assert links(done, "a1/how-to/say-hello")

    def test_a_box_on_a_page_whose_section_is_drawn_does_not_warn(self, tmp_path):
        done = Build(tmp_path, extension="ol.docs.related").run(COURSE)
        assert "box" not in done.warnings.getvalue()

    def test_a_label_no_page_has_stops_the_build_and_names_the_page(self, tmp_path):
        found = stopped(tmp_path, a1__extra=page("a1-grammar-gone"))
        assert "a1/extra" in found
        assert "a1-grammar-gone" in found

    def test_the_pages_own_label_stops_the_build(self, tmp_path):
        found = stopped(tmp_path, a1__extra=page("a1-extra"))
        assert "the page's own label" in found

    def test_front_matter_related_stops_the_build(self, tmp_path):
        found = stopped(tmp_path, a1__extra="---\nrelated: [verbs]\n---\n# Extra\n")
        assert "a1/extra" in found
        assert "'related:' in the front matter is retired" in found

    def test_adding_a_situation_redraws_the_how_to_article_it_names(self, tmp_path):
        done = course(tmp_path)
        done.run(
            with_labels(
                {
                    "a1/topics/food/in-a-cafe": situation(
                        "In a cafe", "a1/how-to/thank"
                    ),
                    "a1/topics/food/index": index("Food", "in-a-cafe"),
                }
            )
        )
        assert links(done, "a1/how-to/thank") == [["In", "a", "cafe"]]
