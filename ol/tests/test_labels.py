"""The pages that carry a label, and the label each is given."""

from __future__ import annotations

from ol.authoring.labels import label_of, pages


def test_the_readme_and_agents_file_are_not_pages(tmp_path):
    for name in ("README.md", "AGENTS.md", "index.md", "a1/index.md"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Page\n", encoding="utf-8")

    assert [docname for docname, _ in pages(tmp_path)] == ["a1/index", "index"]


def test_a_page_at_the_top_takes_the_page_suffix():
    assert label_of("terminology") == "terminology-page"
    assert label_of("a1/grammar/cases/dativ") == "a1-grammar-cases-dativ"
