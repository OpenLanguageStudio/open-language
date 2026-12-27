"""Sections beside the levels, declared in open-language.yml (ADR 7).

A section's pages are held to the rules of topics pages, read as B1. Each case
breaks one rule a section is held to, or shows that a rule of the levels does
not reach it.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_menu import GOOD_ROOT_ENTRIES, menu_errors, menu_repository, root_index
from test_standard import fixture, repository

from ol import sections
from ol.authoring.validate import infer_context, validate_file
from ol.authoring.wanted import wanted_pages
from ol.cli import _article_files

SECTIONS = "sections:\n  citizenship:\n    title: Citizenship test\n"
PAGE = "citizenship/family-matters/family.md"


def declare(repo: Path, block: str = SECTIONS) -> Path:
    config = repo / "open-language.yml"
    config.write_text(config.read_text() + block, encoding="utf-8")
    return repo


def section_index(
    title: str = "Citizenship test",
    entries=("family-matters/index",),
    hidden=True,
    style="group",
) -> str:
    option = ":hidden:\n" if hidden else ""
    listed = "".join(f"{e}\n" for e in entries)
    front = f"---\nmenu_style: {style}\n---\n" if style else ""
    return (
        f"{front}(citizenship-index)=\n# {title}\n\n"
        "These pages teach the words behind the test. They hold one subject each. "
        "Their tracks state the facts. The questions close each page.\n\n"
        f"```{{toctree}}\n:maxdepth: 1\n{option}\n{listed}```\n\n"
        "::::{grid} 1 1 2 2\n\n:::{grid-item-card} Family matters\n"
        ":link: family-matters/index\n:link-type: doc\n\nThe family.\n:::\n::::\n"
    )


def group_index() -> str:
    return (
        "---\nmenu_hidden: true\n---\n(citizenship-family-matters-index)=\n"
        "# Family matters\n\nThe words of the family.\n\n"
        "```{toctree}\n:maxdepth: 1\n\nfamily\n```\n"
    )


def with_sections(*names: str) -> tuple[str, ...]:
    """The good root entries with the sections listed after B2."""
    entries = list(GOOD_ROOT_ENTRIES)
    at = entries.index("b2/index") + 1
    return (*entries[:at], *names, *entries[at:])


def section_repository(tmp_path: Path) -> Path:
    repo = declare(menu_repository(tmp_path))
    (repo / "index.md").write_text(
        root_index(*with_sections("citizenship/index")), encoding="utf-8"
    )
    (repo / "citizenship/family-matters").mkdir(parents=True)
    (repo / "citizenship/index.md").write_text(section_index(), encoding="utf-8")
    (repo / "citizenship/family-matters/index.md").write_text(
        group_index(), encoding="utf-8"
    )
    return repo


def section_page(text: str | None = None) -> str:
    page = fixture("topics") if text is None else text
    return (
        page.replace("(a1-topics-family-1)=", "(citizenship-family)=")
        .replace("# Family 1\n", "# Family\n")
        .replace('keywords: "a1, topics, family"', 'keywords: "topics, family"')
        .replace(":track: a1/topics/family-1", ":track: citizenship/topics/family")
    )


def page_report(tmp_path: Path, text: str, rel: str = PAGE):
    repo = declare(repository(tmp_path))
    page = repo / rel
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return validate_file(page, repo)


def found(report, level: str) -> list[str]:
    return [m for lvl, m in report.items if lvl == level]


# -- the configuration ---------------------------------------------------------


def test_sections_are_read_in_the_order_they_are_declared(tmp_path):
    repo = declare(
        repository(tmp_path),
        "sections:\n  citizenship:\n    title: Citizenship test\n"
        "  driving:\n    title: Driving test\n",
    )
    assert sections.declared(repo) == {
        "citizenship": "Citizenship test",
        "driving": "Driving test",
    }


def test_a_repository_without_sections_declares_none(tmp_path):
    assert sections.declared(repository(tmp_path)) == {}


@pytest.mark.parametrize(
    "block, problem",
    [
        ("sections: [citizenship]\n", "'sections:' is a mapping"),
        ("sections:\n  citizenship: {}\n", "section 'citizenship' has no 'title:'"),
        ("sections:\n  b1:\n    title: B1\n", "has the name of a level"),
        ("sections:\n  Citizenship:\n    title: C\n", "is not a directory name"),
        (
            "sections:\n  citizenship:\n    title: C\n"
            "    closing_sections: Questions\n",
            "'closing_sections:' is a list of headings",
        ),
    ],
)
def test_a_section_declared_wrongly_is_a_menu_error(tmp_path, block, problem):
    repo = declare(menu_repository(tmp_path), block)
    errors = menu_errors(repo)["open-language.yml"]
    assert any(problem in e for e in errors), errors


def test_a_section_page_is_read_as_a_b1_topics_page(tmp_path):
    repo = section_repository(tmp_path)
    page = repo / PAGE
    page.write_text(section_page(), encoding="utf-8")
    assert infer_context(page, repo)[1:] == ("b1", "topics")


def test_a_section_page_with_how_to_is_a_situation(tmp_path):
    repo = section_repository(tmp_path)
    page = repo / "citizenship/family-matters/at-the-town-hall.md"
    page.write_text(fixture("situations"), encoding="utf-8")
    assert infer_context(page, repo)[2] == "situations"


def test_check_reads_the_pages_of_a_section(tmp_path):
    repo = section_repository(tmp_path)
    (repo / PAGE).write_text(section_page(), encoding="utf-8")
    files = [p.relative_to(repo).as_posix() for p in _article_files(repo)]
    assert PAGE in files
    assert "citizenship/index.md" in files


def test_an_undeclared_directory_is_not_read_as_a_section(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "citizenship").mkdir()
    (repo / "citizenship/index.md").write_text("# Citizenship test\n")
    files = [p.relative_to(repo).as_posix() for p in _article_files(repo)]
    assert "citizenship/index.md" not in files


# -- the menu ------------------------------------------------------------------


def test_a_section_after_the_levels_passes(tmp_path):
    assert menu_errors(section_repository(tmp_path)) == {}


def test_a_section_before_a_level_is_a_menu_error(tmp_path):
    repo = section_repository(tmp_path)
    entries = list(GOOD_ROOT_ENTRIES)
    entries.insert(entries.index("b2/index"), "citizenship/index")
    (repo / "index.md").write_text(root_index(*entries))
    assert menu_errors(repo)["index.md"] == [
        "menu: 'b2/index' comes after 'citizenship/index': list the sections "
        "after the levels"
    ]


def test_the_glossary_above_a_section_is_a_menu_error(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "index.md").write_text(
        root_index(
            *GOOD_ROOT_ENTRIES[:-2], "glossary", "citizenship/index", "contributing"
        )
    )
    assert menu_errors(repo)["index.md"] == [
        "menu: top-level page 'glossary' comes before 'citizenship/index': "
        "move it below the last section"
    ]


def test_sections_are_listed_in_the_order_they_are_declared(tmp_path):
    repo = section_repository(tmp_path)
    declare(repo, "  driving:\n    title: Driving test\n")
    (repo / "driving").mkdir()
    (repo / "driving/index.md").write_text(
        section_index("Driving test").replace("citizenship-index", "driving-index")
    )
    (repo / "driving/family-matters").mkdir()
    (repo / "driving/family-matters/index.md").write_text(group_index())
    (repo / "index.md").write_text(
        root_index(*with_sections("driving/index", "citizenship/index"))
    )
    errors = menu_errors(repo)["index.md"]
    assert any("in the order open-language.yml declares them" in e for e in errors)


def test_an_undeclared_section_in_the_menu_is_told_to_declare_it(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    assert menu_errors(repo)["index.md"] == [
        "menu: 'citizenship/index' is not a level or a section: declare "
        "citizenship/ under 'sections:' in open-language.yml, with its title, "
        "or remove it"
    ]


def test_a_declared_section_missing_from_the_menu_is_a_menu_error(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "index.md").write_text(root_index(*GOOD_ROOT_ENTRIES))
    assert menu_errors(repo)["citizenship/index.md"] == [
        "menu: citizenship/index is not in the top-level index.md toctree: list "
        "it there, after the levels and before the Glossary"
    ]


def test_a_section_index_has_the_section_title_as_its_h1(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "citizenship/index.md").write_text(section_index("Citizenship"))
    assert menu_errors(repo)["citizenship/index.md"] == [
        "menu: the H1 of a section index is the section's title in "
        "open-language.yml, 'Citizenship test' (found 'Citizenship')"
    ]


def test_a_section_index_lists_only_group_indexes(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "citizenship/index.md").write_text(
        section_index(entries=("family-matters/index", "family-matters/family"))
    )
    errors = menu_errors(repo)["citizenship/index.md"]
    assert errors == [
        "menu: 'family-matters/family' is not a group index: a section lists only "
        "the index of each of its groups, <group>/index, remove it"
    ]


def test_a_section_index_hides_its_toctree(tmp_path):
    repo = section_repository(tmp_path)
    (repo / "citizenship/index.md").write_text(section_index(hidden=False))
    assert any(":hidden:" in e for e in menu_errors(repo)["citizenship/index.md"])


@pytest.mark.parametrize("style", ["", "collapse"])
def test_a_section_index_is_drawn_as_a_group(tmp_path, style):
    repo = section_repository(tmp_path)
    (repo / "citizenship/index.md").write_text(section_index(style=style))
    assert menu_errors(repo)["citizenship/index.md"] == [
        "menu: a section index needs 'menu_style: group' in its front matter: "
        "without it the sidebar draws the section as a plain entry, not as a "
        "group like the levels"
    ]


def test_the_section_index_template_is_drawn_as_a_group():
    from ol.authoring.situations import front_matter
    from ol.authoring.validate import TEMPLATES_DIR

    text = (TEMPLATES_DIR / "section-index.md").read_text(encoding="utf-8")
    body = text[text.index("-->") + 3 :].lstrip()
    assert front_matter(body)["menu_style"] == "group"


def test_a_numbered_toctree_in_a_section_is_a_menu_error(tmp_path):
    repo = section_repository(tmp_path)
    group = repo / "citizenship/family-matters/index.md"
    group.write_text(group.read_text().replace(":maxdepth: 1\n", ":numbered:\n"))
    assert any(
        ":numbered:" in e
        for e in menu_errors(repo)["citizenship/family-matters/index.md"]
    )


def test_a_section_index_may_open_with_more_than_three_sentences(tmp_path):
    repo = section_repository(tmp_path)
    report = validate_file(repo / "citizenship/index.md", repo)
    assert not [m for m in found(report, "ERROR") if "OL-I11" in m], report.items


# -- the pages -----------------------------------------------------------------


def test_a_section_page_passes_as_a_topics_page(tmp_path):
    report = page_report(tmp_path, section_page())
    assert found(report, "ERROR") == []
    assert not [m for m in found(report, "WARN") if "OL-A22" in m]


def test_a_section_page_needs_no_running_number(tmp_path):
    report = page_report(tmp_path, section_page())
    assert not [m for m in report.items if "OL-S87" in m[1]]


def test_a_section_page_is_held_to_the_topics_rules(tmp_path):
    text = section_page().replace("## The words", "## Words", 1)
    assert found(page_report(tmp_path, text), "ERROR")


def test_a_section_track_of_another_address_is_warned_about(tmp_path):
    text = section_page().replace(
        ":track: citizenship/topics/family", ":track: b1/topics/family"
    )
    warnings = [m for m in found(page_report(tmp_path, text), "WARN") if "OL-A22" in m]
    assert warnings == [
        next(m for m in warnings if "b1/topics/family is not a track" in m)
    ]
    assert "such as citizenship/topics/family" in warnings[0]


def test_a_section_page_without_a_label_is_given_its_section_label(tmp_path):
    text = section_page().replace("(citizenship-family)=\n", "")
    errors = found(page_report(tmp_path, text), "ERROR")
    assert any("'(citizenship-family)='" in m for m in errors), errors


def test_a_link_to_an_unwritten_section_page_is_wanted(tmp_path):
    repo = declare(repository(tmp_path))
    page = repo / PAGE
    page.parent.mkdir(parents=True)
    page.write_text(
        section_page().replace(
            "## The words", "See [Hamburg](#citizenship-hamburg).\n\n## The words", 1
        ),
        encoding="utf-8",
    )
    assert wanted_pages(repo, [page]) == {"citizenship-hamburg": [PAGE[:-3]]}


def test_a_section_page_counts_as_b1_for_level_badges(tmp_path):
    from ol.authoring.components import Page

    repo = declare(repository(tmp_path))
    page = Page("article", repo / PAGE, repo, "topics")
    assert page.level == "b1"
    assert page.level_of("#citizenship-hamburg") == "b1"


def test_a_label_is_a_section_label_only_for_a_declared_section(tmp_path):
    repo = declare(repository(tmp_path))
    assert sections.is_section_label("citizenship-berlin", repo)
    assert not sections.is_section_label("driving-berlin", repo)
    assert not sections.is_section_label("citizenship", repo)
    assert not sections.is_section_label("citizenship-berlin", None)


def test_a_path_link_to_an_unwritten_section_page_suggests_its_section_label(
    tmp_path,
):
    text = section_page().replace(
        "## The words",
        "See [Hamburg](/citizenship/federal-states/hamburg.md).\n\n## The words",
        1,
    )
    errors = found(page_report(tmp_path, text), "ERROR")
    assert any("(#citizenship-hamburg)" in m for m in errors), errors


def test_without_a_workspace_a_section_label_is_an_anchor_on_the_page():
    from ol.authoring.glossary import links_to_article

    assert not links_to_article("See [Berlin](#citizenship-berlin).")


def test_a_link_to_a_section_page_counts_as_a_link_to_a_page(tmp_path):
    from ol.authoring.glossary import links_to_article

    repo = declare(repository(tmp_path))
    assert links_to_article("See [Berlin](#citizenship-berlin).", repo)


QUESTIONS = (
    "\n## Questions\n\n"
    "| Question |\n|---|\n"
    "| {stack}`Wer wählt den Bundestag? \\| Who elects the Bundestag?` |\n"
)
CLOSING = (
    "sections:\n  citizenship:\n    title: Citizenship test\n"
    "    closing_sections: [Questions]\n"
)


def with_questions(page: str) -> str:
    return page.rstrip("\n") + "\n" + QUESTIONS


def closing_report(tmp_path: Path, text: str, block: str):
    repo = repository(tmp_path)
    declare(repo, block)
    page = repo / PAGE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return validate_file(page, repo)


def test_a_closing_section_the_section_declares_passes(tmp_path):
    report = closing_report(tmp_path, with_questions(section_page()), CLOSING)
    assert not [m for m in found(report, "ERROR") if "OL-S41" in m], report.items


def test_a_closing_section_the_section_does_not_declare_fails(tmp_path):
    report = closing_report(tmp_path, with_questions(section_page()), SECTIONS)
    assert [m for m in found(report, "ERROR") if "OL-S41" in m], report.items


def test_the_closing_sections_are_read_through_the_sections_module(tmp_path):
    repo = declare(repository(tmp_path), CLOSING)
    assert sections.closing_sections(repo, "citizenship") == ("Questions",)
    assert sections.closing_sections(repo, "elsewhere") == ()


def test_a_section_page_needs_no_skills(tmp_path):
    report = page_report(tmp_path, section_page())
    assert not [m for _, m in report.items if m.startswith("OL-F16")], report.items


def test_a_topics_page_of_a_level_still_needs_skills(tmp_path):
    report = page_report(tmp_path, fixture("topics"), "a1/topics/family/family-1.md")
    assert [m for _, m in report.items if m.startswith("OL-F16")], report.items
