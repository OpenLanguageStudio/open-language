"""A standalone Sphinx build stacks a phrase over its translation."""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path

import pytest
from sphinx.application import Sphinx

STACKED = (
    '<span class="ol-stack"><span class="ol-stack-target" lang="de">'
    'Guten Morgen</span><span class="ol-stack-translation">Good morning'
    "</span></span>"
)
PHRASE = "{stack}`Guten Morgen | Good morning`"


class Build:
    def __init__(self, root: Path, page: str, builder: str = "html"):
        self.src = root / "src"
        self.src.mkdir(parents=True)
        (self.src / "conf.py").write_text(
            'extensions = ["myst_parser", "ol.docs.roles"]\n'
        )
        (self.src / "index.md").write_text(page, encoding="utf-8")
        self.out = root / "out"
        self.warnings = StringIO()
        Sphinx(
            str(self.src),
            str(self.src),
            str(self.out),
            str(root / "doctrees"),
            builder,
            status=None,
            warning=self.warnings,
            freshenv=True,
        ).build()

    def output(self, filename: str = "index.html") -> str:
        return (self.out / filename).read_text(encoding="utf-8")


@pytest.fixture
def language_repository(tmp_path, monkeypatch):
    """Point the build at a language repository's configuration."""
    config = tmp_path / "open-language.yml"
    config.write_text("language: German\nlanguage_code: de\n", encoding="utf-8")
    monkeypatch.setenv("OPEN_LANGUAGE_CONFIG", str(config))
    return config


@pytest.fixture
def build(tmp_path, language_repository):
    return lambda page, builder="html": Build(tmp_path / "site", page, builder)


class TestStackRole:
    def test_a_paragraph_shows_the_translation_beneath_the_phrase(self, build):
        done = build(f"# Index\n\nSay {PHRASE} to a friend.\n")
        assert STACKED in done.output()

    def test_a_table_cell_shows_the_translation_beneath_the_phrase(self, build):
        # A pipe table splits a cell at every pipe, so the separator is escaped.
        phrase = PHRASE.replace(" | ", r" \| ")
        table = f"| Phrase | Notes |\n|---|---|\n| {phrase} | Until noon. |\n"
        done = build(f"# Index\n\n{table}")
        assert STACKED in done.output()
        assert done.output().count("<td>") == 2

    def test_a_list_item_shows_the_translation_beneath_the_phrase(self, build):
        done = build(f"# Index\n\n- {PHRASE}\n- Something else\n")
        assert STACKED in done.output()

    def test_the_dirhtml_builder_renders_the_same_markup(self, build):
        done = build(f"# Index\n\n{PHRASE}\n", "dirhtml")
        assert STACKED in done.output("index.html")

    def test_the_json_builder_renders_the_same_markup(self, build):
        done = build(f"# Index\n\n{PHRASE}\n", "json")
        assert STACKED in json.loads(done.output("index.fjson"))["body"]

    def test_the_phrase_and_translation_are_escaped(self, build):
        done = build('# Index\n\n{stack}`<b>Hallo</b> | Hi & "bye"`\n')
        assert "&lt;b&gt;Hallo&lt;/b&gt;" in done.output()
        assert "Hi &amp; &quot;bye&quot;" in done.output()

    def test_only_the_first_separator_splits_the_text(self, build):
        done = build("# Index\n\n{stack}`Ja | Yes | of course`\n")
        assert '<span class="ol-stack-translation">Yes | of course</span>' in (
            done.output()
        )

    def test_no_lang_is_written_when_the_repository_sets_no_language_code(
        self, build, language_repository
    ):
        language_repository.write_text("language: German\n", encoding="utf-8")
        done = build(f"# Index\n\n{PHRASE}\n")
        assert '<span class="ol-stack-target">Guten Morgen</span>' in done.output()

    def test_a_missing_separator_warns_with_the_page_and_line(self, build):
        done = build("# Index\n\nFirst line.\n\nSay {stack}`Guten Morgen` here.\n")
        assert "index.md:5" in done.warnings.getvalue()

    def test_a_missing_separator_shows_the_text_unstacked(self, build):
        done = build("# Index\n\nSay {stack}`Guten Morgen` here.\n")
        assert "ol-stack" not in done.output()
        assert "Say Guten Morgen here." in done.output()


GLOSSARY = """# Terms

A {term}`noun`.

```{glossary}
Noun : Nomen
  A word that names a thing. *Example: der Hund, the dog.*
```
"""


class TestGlossary:
    def test_an_entry_shows_its_name_in_brackets(self, build):
        assert '<span class="ol-term-name"> (Nomen)</span>' in build(GLOSSARY).output()

    def test_the_role_links_to_the_entry(self, build):
        assert 'href="#term-Noun"' in build(GLOSSARY).output()

    def test_a_term_with_no_entry_is_a_build_warning(self, build):
        site = build(GLOSSARY.replace("{term}`noun`", "{term}`verb`"))
        assert "term not in glossary: 'verb'" in site.warnings.getvalue()


B1_BADGE = (
    '<span class="ol-level ol-level--b1" style="background-color: #79b3a8; '
    'color: #1e1a15">B1</span>'
)


class TestLevelRole:
    def test_a_level_is_a_badge_in_the_level_colour(self, build):
        done = build("# Index\n\n- [](other.md) {level}`B1`\n")
        assert B1_BADGE in done.output()

    def test_the_level_is_read_in_any_case(self, build):
        assert B1_BADGE in build("# Index\n\n{level}`b1`\n").output()

    def test_a_dark_level_carries_light_text(self, build):
        done = build("# Index\n\n{level}`A2`\n")
        assert "background-color: #a4563a; color: #fbf7f0" in done.output()

    def test_the_json_builder_writes_the_badge_with_its_colour(self, build):
        done = build("# Index\n\n{level}`B1`\n", "json")
        assert B1_BADGE in json.loads(done.output("index.fjson"))["body"]

    def test_an_unknown_level_is_a_build_warning_with_the_page_and_line(self, build):
        done = build("# Index\n\nFirst line.\n\nSee {level}`C3` here.\n")
        warnings = done.warnings.getvalue()
        assert "index.md:5" in warnings
        assert "'C3' is not a level" in warnings

    def test_an_unknown_level_shows_its_text_without_a_badge(self, build):
        done = build("# Index\n\nSee {level}`C3` here.\n")
        assert "ol-level" not in done.output()
        assert "See C3 here." in done.output()


class TestStylesheet:
    STATIC = Path(__file__).parent.parent / "docs" / "_static"

    def test_the_site_stylesheet_imports_the_marks(self):
        stylesheet = (self.STATIC / "stylesheet.css").read_text(encoding="utf-8")
        assert '@import url("marks.css");' in stylesheet

    def test_the_site_stylesheet_imports_the_page_parts(self):
        stylesheet = (self.STATIC / "stylesheet.css").read_text(encoding="utf-8")
        assert '@import url("page-parts.css");' in stylesheet

    def test_no_stylesheet_holds_a_level_colour(self):
        # The level role writes the colour from ol/levels.py, its one source.
        from ol.levels import LEVEL_COLOURS

        for sheet in self.STATIC.glob("*.css"):
            text = sheet.read_text(encoding="utf-8").lower()
            for colour in LEVEL_COLOURS.values():
                assert colour.background not in text, sheet.name


class TestMarkInsideAWord:
    """A mark written against letters draws flush with them."""

    @pytest.fixture
    def marks(self, tmp_path, language_repository):
        def build(page):
            done = Build(tmp_path / "site", page)
            return done.output()

        return build

    @pytest.fixture(autouse=True)
    def akk_role(self, monkeypatch):
        from docutils.parsers.rst import roles

        from ol.docs.roles import make_colored_role

        roles.register_local_role("akk", make_colored_role("akk", "akkdef"))
        yield
        roles._roles.pop("akk", None)

    def test_an_ending_marked_inside_a_word_is_glued(self, marks):
        html = marks("# Index\n\nIch habe ein{akk}`en` Hund.\n")
        assert 'class="ol-mark ol-mark--akk akk ol-mark--glued"' in html

    def test_a_mark_glued_on_its_right_is_glued(self, marks):
        html = marks("# Index\n\nIch sehe {akk}`ein`en Hund.\n")
        assert "ol-mark--glued" in html

    def test_a_whole_word_mark_keeps_its_padding(self, marks):
        html = marks("# Index\n\nIch habe {akk}`einen Hund`.\n")
        assert 'class="ol-mark ol-mark--akk akk"' in html
        assert "ol-mark--glued" not in html
