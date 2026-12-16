"""Every menu rule must go red on a deliberately broken language repository.

The good menu is the Introduction page listing How to use, then every level from
A1 to B2, each listing its categories in order, then the Glossary and
Contributing. Each case breaks exactly one thing and asserts the error it should
raise.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from ol.authoring.menu import CATEGORY_NAMES, TOP_LEVEL_PAGES, check_menu, toctrees
from ol.authoring.validate import validate_file
from ol.cli import app

runner = CliRunner()

TOP_LEVEL = ("how_to_use", "glossary", "contributing")


def toctree(*entries: str) -> str:
    return (
        "```{toctree}\n:maxdepth: 2\n:hidden:\n\n"
        + "".join(f"{e}\n" for e in entries)
        + "```\n"
    )


def root_index(*entries: str, h1: str = "Introduction") -> str:
    return f"---\ntitle: Home\n---\n# {h1}\n\nThe coursebook.\n\n" + toctree(*entries)


def level_index(level: str, *entries: str, orphan: bool = False) -> str:
    frontmatter = "---\norphan: true\n---\n" if orphan else ""
    return f"{frontmatter}# {level.upper()}\n\n" + toctree(*entries)


LEVEL_ENTRIES = ("a1/index", "a2/index", "b1/index", "b2/index")
GOOD_ROOT_ENTRIES = ("how_to_use", *LEVEL_ENTRIES, "glossary", "contributing")
GOOD_ROOT = root_index(*GOOD_ROOT_ENTRIES)
GOOD_LEVEL = ("how-to/index", "grammar/index", "writing/index", "vocabulary/index")


def menu_repository(tmp_path: Path) -> Path:
    (tmp_path / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    (tmp_path / "index.md").write_text(GOOD_ROOT)
    for page in TOP_LEVEL:
        (tmp_path / f"{page}.md").write_text(
            f"# {TOP_LEVEL_PAGES[page]}\n\nWhat the page says.\n"
        )
    for level in ("a1", "a2", "b1", "b2"):
        for category in ("how-to", "grammar", "writing", "vocabulary"):
            (tmp_path / level / category).mkdir(parents=True)
            (tmp_path / level / category / "index.md").write_text(
                f"# {CATEGORY_NAMES[category]}\n"
            )
        (tmp_path / level / "index.md").write_text(level_index(level, *GOOD_LEVEL))
    return tmp_path


def menu_errors(repository: Path) -> dict[str, list[str]]:
    return check_menu(repository)


def test_good_menu_passes(tmp_path):
    assert menu_errors(menu_repository(tmp_path)) == {}


def test_a_level_may_leave_a_category_out(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a2/index.md").write_text(
        level_index("a2", "how-to/index", "grammar/index")
    )
    assert menu_errors(repo) == {}


def test_menu_entries_may_carry_a_title_or_a_leading_slash(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "index.md").write_text(
        root_index(
            "How to use <how_to_use>",
            "a1/index",
            "a2/index",
            "b1/index",
            "b2/index",
            "/glossary",
            "contributing",
        )
    )
    assert menu_errors(repo) == {}


def test_a_commented_out_toctree_is_not_read():
    body = (
        "# Introduction\n\n"
        + toctree("a1/index")
        + "<!--\n"
        + toctree("b1/x")
        + "-->\n"
    )
    assert toctrees(body) == [["a1/index"]]


def test_readme_and_agents_at_the_top_are_not_pages(tmp_path):
    repo = menu_repository(tmp_path)
    write(repo, "README.md", "# German\n")
    write(repo, "AGENTS.md", "# Agents\n")
    assert menu_errors(repo) == {}


def write(repo: Path, rel: str, text: str) -> None:
    (repo / rel).write_text(text)


def test_how_to_use_and_contributing_may_be_left_out(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "how_to_use.md").unlink()
    (repo / "contributing.md").unlink()
    write(repo, "index.md", root_index(*LEVEL_ENTRIES, "glossary"))
    assert menu_errors(repo) == {}


@pytest.mark.parametrize("page", ["how_to_use", "contributing"])
def test_either_optional_page_may_be_left_out_alone(tmp_path, page):
    repo = menu_repository(tmp_path)
    (repo / f"{page}.md").unlink()
    write(
        repo,
        "index.md",
        root_index(*(p for p in GOOD_ROOT_ENTRIES if p != page)),
    )
    assert menu_errors(repo) == {}


@pytest.mark.parametrize("page", ["how_to_use", "contributing"])
def test_an_optional_page_the_menu_lists_must_exist(tmp_path, page):
    repo = menu_repository(tmp_path)
    (repo / f"{page}.md").unlink()
    assert menu_errors(repo) == {
        "index.md": [f"menu: '{page}' has no page {page}.md: remove it"]
    }


def test_the_coursebook_without_optional_pages_passes_validate(tmp_path, write_menu):
    repo = write_menu(tmp_path)
    (repo / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    (repo / "how_to_use.md").unlink()
    (repo / "contributing.md").unlink()
    index = repo / "index.md"
    index.write_text(
        index.read_text().replace("how_to_use\n", "").replace("contributing\n", "")
    )
    result = runner.invoke(app, ["validate", "--workspace", str(repo)])
    assert result.exit_code == 0, result.output


CASES = {
    # 1. The root page is the Introduction, then top-level pages, then levels.
    "root page is not the Introduction": (
        lambda r: write(r, "index.md", GOOD_ROOT.replace("# Introduction", "# Home")),
        "index.md",
        "the H1 of index.md is 'Introduction' (found 'Home')",
    ),
    "root page is a stub": (
        lambda r: write(r, "index.md", GOOD_ROOT.replace("The coursebook.\n", "")),
        "index.md",
        "index.md has no prose below its H1: write at least one paragraph",
    ),
    "standard page missing": (
        lambda r: (r / "glossary.md").unlink(),
        "glossary.md",
        "no glossary.md at the top level: every Coursebook has the page 'Glossary'",
    ),
    "standard page with the wrong H1": (
        lambda r: write(r, "how_to_use.md", "# How To Use\n\nText.\n"),
        "how_to_use.md",
        "the H1 of how_to_use.md is 'How to use' (found 'How To Use')",
    ),
    "standard page that is a stub": (
        lambda r: write(r, "how_to_use.md", "# How to use\n"),
        "how_to_use.md",
        "how_to_use.md has no prose below its H1",
    ),
    "glossary page under its old name": (
        lambda r: (r / "glossary.md").rename(r / "terminology.md"),
        "terminology.md",
        "terminology.md is now glossary.md: rename the file",
    ),
    "another page at the top level": (
        lambda r: write(r, "about.md", "# About\n\nWords.\n"),
        "about.md",
        "about.md is not a standard top-level page",
    ),
    "top-level pages out of order": (
        lambda r: write(
            r,
            "index.md",
            root_index("how_to_use", *LEVEL_ENTRIES, "contributing", "glossary"),
        ),
        "index.md",
        "list the top-level pages in the order how_to_use, glossary, contributing",
    ),
    "standard page missing from the menu": (
        lambda r: write(r, "index.md", root_index(*GOOD_ROOT_ENTRIES[1:])),
        "index.md",
        "'how_to_use' is missing from the toctree: list it above the levels",
    ),
    "Contributing page there but missing from the menu": (
        lambda r: write(
            r, "index.md", root_index("how_to_use", *LEVEL_ENTRIES, "glossary")
        ),
        "index.md",
        "'contributing' is missing from the toctree: list it below the levels",
    ),
    "Glossary page missing from the menu": (
        lambda r: write(
            r, "index.md", root_index("how_to_use", *LEVEL_ENTRIES, "contributing")
        ),
        "index.md",
        "'glossary' is missing from the toctree: list it below the levels",
    ),
    "optional page there but out of order": (
        lambda r: (
            (r / "how_to_use.md").unlink(),
            write(
                r, "index.md", root_index(*LEVEL_ENTRIES, "contributing", "glossary")
            ),
        ),
        "index.md",
        "list the top-level pages in the order how_to_use, glossary, contributing",
    ),
    "optional page there with the wrong H1": (
        lambda r: write(r, "contributing.md", "# Contribute\n\nText.\n"),
        "contributing.md",
        "the H1 of contributing.md is 'Contributing' (found 'Contribute')",
    ),
    "top-level page after a level": (
        lambda r: write(
            r,
            "index.md",
            root_index(*LEVEL_ENTRIES, "how_to_use", "glossary", "contributing"),
        ),
        "index.md",
        "top-level page 'how_to_use' comes after 'a1/index': "
        "move it above the first level",
    ),
    "Glossary page above the levels": (
        lambda r: write(
            r,
            "index.md",
            root_index("how_to_use", "glossary", *LEVEL_ENTRIES, "contributing"),
        ),
        "index.md",
        "top-level page 'glossary' comes before 'a1/index': "
        "move it below the last level",
    ),
    "another page in the menu": (
        lambda r: write(r, "index.md", root_index("about", *GOOD_ROOT_ENTRIES)),
        "index.md",
        "'about' is not a standard top-level page: the menu lists only "
        "how_to_use, glossary, contributing and the levels, remove it",
    ),
    "root has no toctree": (
        lambda r: write(r, "index.md", "# Introduction\n\nWelcome.\n"),
        "index.md",
        "no toctree: this page holds the menu, add one",
    ),
    "root has no index.md": (
        lambda r: (r / "index.md").unlink(),
        "index.md",
        "no index.md at the top level",
    ),
    # 2. Levels A1 to B2, in order, all listed, none orphaned.
    "levels out of order": (
        lambda r: write(
            r,
            "index.md",
            root_index(
                "how_to_use",
                "a2/index",
                "a1/index",
                "b1/index",
                "b2/index",
                "glossary",
                "contributing",
            ),
        ),
        "index.md",
        "'a1/index' comes after 'a2/index': list the levels in order from A1 to B2",
    ),
    "level directory above B2": (
        lambda r: (r / "c1").mkdir(),
        "c1/",
        "c1/ is not a level from A1 to B2",
    ),
    "level above B2 in the menu": (
        lambda r: write(
            r, "index.md", GOOD_ROOT.replace("b2/index\n", "b2/index\nc1/index\n")
        ),
        "index.md",
        "'c1/index' is not a level from A1 to B2",
    ),
    "level not in the menu": (
        lambda r: write(
            r,
            "index.md",
            root_index(
                "how_to_use",
                "a1/index",
                "a2/index",
                "b1/index",
                "glossary",
                "contributing",
            ),
        ),
        "b2/index.md",
        "b2/index is not in the top-level index.md toctree",
    ),
    "level index marked orphan": (
        lambda r: write(r, "b1/index.md", level_index("b1", *GOOD_LEVEL, orphan=True)),
        "b1/index.md",
        "marked 'orphan: true': remove it",
    ),
    "level directory without an index": (
        lambda r: (r / "b2/index.md").unlink(),
        "b2/index.md",
        "b2/ has no index.md",
    ),
    "level in the menu without a directory": (
        lambda r: shutil.rmtree(r / "b2"),
        "index.md",
        "'b2/index' has no page b2/index.md: remove it",
    ),
    "page listed twice": (
        lambda r: write(r, "index.md", root_index("how_to_use", *GOOD_ROOT_ENTRIES)),
        "index.md",
        "'how_to_use' is listed twice: remove the second one",
    ),
    # 3. Each level lists only its six categories, in order.
    "categories out of order": (
        lambda r: write(
            r, "a1/index.md", level_index("a1", "grammar/index", "how-to/index")
        ),
        "a1/index.md",
        "'how-to/index' comes after 'grammar/index': list the categories in the order how-to, grammar, writing, vocabulary, topics",
    ),
    "another category in a level": (
        lambda r: write(
            r, "b2/index.md", level_index("b2", *GOOD_LEVEL, "culture/index")
        ),
        "b2/index.md",
        "'culture/index' is not a category index",
    ),
    "an overview page in a level": (
        lambda r: write(r, "b1/index.md", level_index("b1", "overview", *GOOD_LEVEL)),
        "b1/index.md",
        "'overview' is not a category index",
    ),
    "another category directory": (
        lambda r: (r / "b2/scenarios").mkdir(),
        "b2/index.md",
        "category directory b2/scenarios/ is not one of how-to, grammar, writing, vocabulary, topics",
    ),
    # 4. Nothing else in the menu.
    "external link in the root": (
        lambda r: write(
            r,
            "index.md",
            GOOD_ROOT.replace("b2/index\n", "b2/index\nhttps://example.com\n"),
        ),
        "index.md",
        "external link 'https://example.com' in the menu: remove it",
    ),
    "page below a level in the root": (
        lambda r: write(
            r,
            "index.md",
            GOOD_ROOT.replace("b2/index\n", "b2/index\nb2/grammar/index\n"),
        ),
        "index.md",
        "'b2/grammar/index' is not a top-level page or a level index",
    ),
    "second toctree in the root": (
        lambda r: write(r, "index.md", GOOD_ROOT + "\n" + toctree("b2/grammar/index")),
        "index.md",
        "2 toctrees: keep the menu in the first toctree and remove the others",
    ),
    "second toctree in a level": (
        lambda r: write(
            r, "a1/index.md", level_index("a1", *GOOD_LEVEL) + toctree("how-to/index")
        ),
        "a1/index.md",
        "2 toctrees",
    ),
    "a level toctree shown": (
        lambda r: write(
            r,
            "a1/index.md",
            level_index("a1", *GOOD_LEVEL).replace(":hidden:\n", "", 1),
        ),
        "a1/index.md",
        "the toctree of a level page is hidden",
    ),
    "external link in a level": (
        lambda r: write(
            r, "a1/index.md", level_index("a1", *GOOD_LEVEL, "https://example.com")
        ),
        "a1/index.md",
        "'https://example.com' is not a category index",
    ),
}


@pytest.mark.parametrize("case", CASES, ids=list(CASES))
def test_broken_menu_is_red(tmp_path, case):
    breaks, where, expected = CASES[case]
    repo = menu_repository(tmp_path)
    breaks(repo)
    found = menu_errors(repo)
    assert any(expected in msg for msg in found.get(where, [])), found


def test_validate_fails_on_a_menu_error(tmp_path):
    repo = menu_repository(tmp_path)
    write(repo, "b1/index.md", level_index("b1", *GOOD_LEVEL, orphan=True))
    result = runner.invoke(app, ["validate", "--workspace", str(repo)])
    assert result.exit_code == 1, result.output
    assert "[FAIL] b1/index.md" in result.output
    assert "marked 'orphan: true'" in result.output


def test_validate_reports_a_menu_error_on_the_root_index(tmp_path):
    repo = menu_repository(tmp_path)
    write(
        repo,
        "index.md",
        root_index(*TOP_LEVEL, *LEVEL_ENTRIES),
    )
    result = runner.invoke(app, ["validate", "--workspace", str(repo)])
    assert result.exit_code == 1, result.output
    assert "[FAIL] index.md" in result.output


def test_the_baseline_does_not_cover_a_menu_error(tmp_path):
    repo = menu_repository(tmp_path)
    write(repo, "b2/index.md", level_index("b2", *GOOD_LEVEL, "culture/index"))
    (repo / ".ol-validate-baseline").write_text("b2/index.md\n")
    result = runner.invoke(app, ["validate", "--workspace", str(repo)])
    assert result.exit_code == 1, result.output
    assert "'culture/index' is not a category index" in result.output


def test_check_fails_on_a_menu_error(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "c2").mkdir()
    result = runner.invoke(app, ["check", "--workspace", str(repo), "--skip-build"])
    assert result.exit_code == 1, result.output
    assert "[FAIL] c2/" in result.output


def test_validate_of_named_files_skips_the_menu(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "c2").mkdir()
    result = runner.invoke(
        app, ["validate", "--workspace", str(repo), str(repo / "a1/index.md")]
    )
    assert "c2/" not in result.output


def test_an_article_outside_the_categories_is_told_where_to_go(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "b2/culture").mkdir()
    article = repo / "b2/culture/smalltalk.md"
    article.write_text("# Smalltalk\n")
    errors = [msg for lvl, msg in validate_file(article, repo).items if lvl == "ERROR"]
    assert errors == [
        "OL-S84: b2/culture/ is not a category: move the article into one of "
        "how-to/, grammar/, writing/, vocabulary/, topics/"
    ]


def test_an_article_in_the_retired_situations_directory_is_told_where_to_go(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "b2/situations").mkdir()
    article = repo / "b2/situations/at-a-party.md"
    article.write_text("# At a party\n")
    errors = [msg for lvl, msg in validate_file(article, repo).items if lvl == "ERROR"]
    assert errors == [
        "OL-S84: b2/situations/ is no longer a category: a situation page lives "
        "in a topics group, <level>/topics/<group>/<name>.md, marked by its "
        "how-to: front matter"
    ]


def test_a_situations_directory_is_a_menu_error(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a1/situations").mkdir()
    assert any(
        "category directory a1/situations/ is not one of" in error
        for error in menu_errors(repo)["a1/index.md"]
    )


def test_a_numbered_toctree_is_a_menu_error_on_any_page(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a1/grammar/index.md").write_text(
        "# Grammar\n\n```{toctree}\n:numbered:\n\nfirst\n```\n"
    )
    assert any(":numbered:" in e for e in menu_errors(repo)["a1/grammar/index.md"])


def test_a_toctree_in_a_comment_is_not_read_for_numbering(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a1/grammar/index.md").write_text(
        "# Grammar\n\n<!--\n```{toctree}\n:numbered:\n```\n-->\n"
    )
    assert menu_errors(repo) == {}


def test_the_root_toctree_is_hidden(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "index.md").write_text(GOOD_ROOT.replace(":hidden:\n", ""))
    assert any(":hidden:" in e for e in menu_errors(repo)["index.md"])


@pytest.mark.parametrize("title", ["Grammar Topics", "A1 Grammar", "grammar"])
def test_a_category_index_has_the_bare_category_name(tmp_path, title):
    repo = menu_repository(tmp_path)
    (repo / "a1/grammar/index.md").write_text(f"# {title}\n")
    assert any("'Grammar'" in e for e in menu_errors(repo)["a1/grammar/index.md"])


def test_a_subcategory_index_keeps_its_own_name(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a1/grammar/articles").mkdir()
    (repo / "a1/grammar/articles/index.md").write_text("# Articles\n")
    assert menu_errors(repo) == {}


def test_a_title_in_the_level_toctree_is_the_category_name(tmp_path):
    repo = menu_repository(tmp_path)
    (repo / "a1/index.md").write_text(
        level_index("a1", "Sentences <grammar/index>", "vocabulary/index")
    )
    assert any("'Sentences'" in e for e in menu_errors(repo)["a1/index.md"])


def test_a_menu_error_is_never_baselined(tmp_path, write_menu):
    repo = write_menu(tmp_path)
    (repo / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    index = repo / "a1/grammar/index.md"
    index.write_text(index.read_text().replace("# Grammar", "# Grammar Topics"))
    (repo / ".ol-validate-baseline").write_text("a1/grammar/index.md\n")
    result = runner.invoke(app, ["validate", "--workspace", str(repo)])
    assert result.exit_code == 1, result.output
    assert "H1 of a category index" in result.output
