"""The pages that carry a label, and the label each is given."""

from __future__ import annotations

from ol.authoring.labels import label_of, page_label, pages


def test_the_readme_and_agents_file_are_not_pages(tmp_path):
    for name in ("README.md", "AGENTS.md", "index.md", "a1/index.md"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Page\n", encoding="utf-8")

    assert [docname for docname, _ in pages(tmp_path)] == ["a1/index", "index"]


def test_listing_the_pages_opens_no_folder_that_holds_none(tmp_path, opened_folders):
    for name in (".git/objects/x.md", ".venv/lib/y.md", "_build/html/z.md"):
        path = tmp_path / name
        path.parent.mkdir(parents=True)
        path.write_text("# Not a page\n", encoding="utf-8")
    page = tmp_path / "a1/grammar/dativ.md"
    page.parent.mkdir(parents=True)
    page.write_text("# Page\n", encoding="utf-8")

    assert [docname for docname, _ in pages(tmp_path)] == ["a1/grammar/dativ"]
    skipped = tuple(str(tmp_path / name) for name in (".git", ".venv", "_build"))
    assert opened_folders
    assert not [path for path in opened_folders if path.startswith(skipped)]


def test_a_page_at_the_top_takes_the_page_suffix():
    assert label_of("glossary") == "glossary-page"
    assert label_of("a1/grammar/cases/dativ") == "a1-grammar-cases-dativ"


def test_a_comment_between_the_label_and_the_title_keeps_the_label():
    body = "(a1-x-y)=\n<!-- OL-S1 bent: reason -->\n\n# Title\n"
    assert page_label(body) == (1, "a1-x-y")


def test_a_comment_over_several_lines_keeps_the_label():
    body = "(a1-x-y)=\n<!-- OL-S1 bent: a reason\nthat runs on -->\n# Title\n"
    assert page_label(body) == (1, "a1-x-y")


def test_text_between_the_label_and_the_title_drops_the_label():
    assert page_label("(a1-x-y)=\nSome text.\n# Title\n") is None


def test_a_label_inside_a_comment_is_no_label():
    assert page_label("<!--\n(a1-x-y)=\n-->\n# Title\n") is None


def test_text_after_a_comment_on_its_line_drops_the_label():
    assert page_label("(a1-x-y)=\n<!-- OL-S1 bent: reason --> Text.\n# Title\n") is None


def test_an_empty_comment_closes_on_its_own_line():
    assert page_label("(a1-x-y)=\n<!-->\n# Title\n") == (1, "a1-x-y")


def test_a_second_label_after_a_comment_is_the_label():
    body = "(a1-x-y)=\n<!-- OL-S1 bent: reason -->\n(a1-x-z)=\n# Title\n"
    assert page_label(body) == (3, "a1-x-z")
