"""The build draws the title's subtitle, culture notes, scenes and wanted pages."""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from docutils import nodes
from sphinx.application import Sphinx
from typer.testing import CliRunner

from ol.authoring.wanted import near_page, page_link, wanted_pages, words_of
from ol.cli import app
from ol.docs.roles import TAUGHT_CLASS, subtitle_language


class Build:
    def __init__(
        self,
        root: Path,
        pages: dict[str, str],
        builder: str = "html",
        conf: str = "",
    ):
        self.src = root / "src"
        self.src.mkdir(parents=True)
        (self.src / "conf.py").write_text(
            'extensions = ["myst_parser", "sphinx_design", "ol.docs.audio_examples"]\n'
            'myst_enable_extensions = ["colon_fence"]\n'
            "suppress_warnings = ['toc.not_included']\n" + conf
        )
        for name, text in pages.items():
            page = self.src / f"{name}.md"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(text, encoding="utf-8")
        self.out = root / "out"
        self.builder = builder
        self.warnings = StringIO()
        self.status = StringIO()
        self.app = Sphinx(
            str(self.src),
            str(self.src),
            str(self.out),
            str(root / "doctrees"),
            builder,
            status=self.status,
            warning=self.warnings,
            freshenv=True,
            warningiserror=True,
        )
        self.app.build()

    def html(self, name: str = "index") -> str:
        return (self.out / f"{name}.html").read_text(encoding="utf-8")

    def doctree(self, name: str = "index"):
        return self.app.env.get_doctree(name)

    def latex(self) -> str:
        return next(self.out.glob("*.tex")).read_text(encoding="utf-8")


@pytest.fixture
def language_repository(tmp_path, monkeypatch):
    config = tmp_path / "open-language.yml"
    config.write_text("language: German\nlanguage_code: de\n", encoding="utf-8")
    monkeypatch.setenv("OPEN_LANGUAGE_CONFIG", str(config))
    return config


@pytest.fixture
def build(tmp_path, language_repository):
    def run(pages, builder="html", conf=""):
        if isinstance(pages, str):
            pages = {"index": pages}
        return Build(tmp_path / builder, pages, builder, conf)

    return run


TITLED = "---\ntarget-title: Sich vorstellen\n---\n# Introduce yourself\n\nThe lead.\n"
NOTE = ":::{culture-note}\nGermans often give only their surname at work.\n:::\n"


class TestTargetTitle:
    def test_it_is_drawn_straight_under_the_h1_in_the_language_taught(self, build):
        html = build(TITLED).html()
        title = '<p class="ol-target-title" lang="de">Sich vorstellen</p>'
        assert title in html
        assert html.index("<h1>Introduce yourself") < html.index(title)
        assert html.index(title) < html.index("The lead.")

    def test_it_is_not_a_heading(self, build):
        html = build(TITLED).html()
        assert "<h2>Sich vorstellen" not in html
        assert 'id="sich-vorstellen"' not in html

    def test_a_page_without_one_has_none(self, build):
        html = build("# Introduce yourself\n\nThe lead.\n").html()
        assert "ol-target-title" not in html

    @pytest.mark.parametrize(
        ("title", "subtitle"),
        [
            ("*sein* & *haben*", "to be & to have"),
            ("*dieser* & *welcher*", "this & which"),
        ],
    )
    def test_a_title_in_the_language_taught_gets_an_english_subtitle(
        self, build, title, subtitle
    ):
        page = f"---\ntarget-title: {subtitle}\n---\n# {title}\n\nThe lead.\n"
        html = build(page).html()
        drawn = subtitle.replace("&", "&amp;")
        assert f'<p class="ol-target-title" lang="en">{drawn}</p>' in html

    def test_a_title_opening_on_a_taught_role_gets_an_english_subtitle(
        self, language_repository
    ):
        word = nodes.inline("sein", "sein", classes=[TAUGHT_CLASS, "language-de"])
        assert subtitle_language(nodes.title("", "", word)) == "en"

    def test_a_title_with_a_taught_word_later_on_stays_english(self, build):
        page = "---\ntarget-title: Das Verb sein\n---\n# The verb *sein*\n\nLead.\n"
        html = build(page).html()
        assert '<p class="ol-target-title" lang="de">Das Verb sein</p>' in html

    def test_the_latex_output_sets_it_under_the_title(self, build):
        tex = build(TITLED, "latex").latex()
        assert "\\begingroup\\large\\itshape Sich vorstellen\\par\\endgroup" in tex


EYEBROW_ON = "ol_target_title_eyebrow = True\n"


class TestTargetTitleAsEyebrow:
    def test_it_becomes_the_eyebrow_and_no_subtitle_is_drawn(self, build):
        built = build(TITLED, conf=EYEBROW_ON)
        metadata = built.app.env.metadata["index"]
        assert metadata["eyebrow"] == "Sich vorstellen"
        assert built.app.env.ol_eyebrow_languages["index"] == "de"
        assert "ol-target-title" not in built.html()

    def test_an_english_eyebrow_carries_english(self, build):
        page = "---\ntarget-title: to be & to have\n---\n# *sein* & *haben*\n\nL.\n"
        built = build(page, conf=EYEBROW_ON)
        assert built.app.env.ol_eyebrow_languages["index"] == "en"

    def test_a_page_s_own_eyebrow_wins_and_the_subtitle_stays(self, build):
        page = "---\ntarget-title: Sich vorstellen\neyebrow: A1 How to\n---\n# Hi\n\nLead.\n"
        built = build(page, conf=EYEBROW_ON)
        metadata = built.app.env.metadata["index"]
        assert metadata["eyebrow"] == "A1 How to"
        assert "index" not in built.app.env.ol_eyebrow_languages
        assert (
            '<p class="ol-target-title" lang="de">Sich vorstellen</p>' in built.html()
        )

    def test_a_page_without_one_gets_no_eyebrow(self, build):
        built = build("# Introduce yourself\n\nThe lead.\n", conf=EYEBROW_ON)
        assert "eyebrow" not in built.app.env.metadata["index"]

    def test_off_keeps_the_subtitle(self, build):
        built = build(TITLED, conf="ol_target_title_eyebrow = False\n")
        assert "eyebrow" not in built.app.env.metadata["index"]
        assert '<p class="ol-target-title" lang="de">' in built.html()

    def test_latex_still_sets_it_under_the_title(self, build):
        tex = build(TITLED, "latex", conf=EYEBROW_ON).latex()
        assert "\\begingroup\\large\\itshape Sich vorstellen\\par\\endgroup" in tex

    def test_the_written_eyebrow_carries_the_title_s_language(self):
        from ol.docs.target_title import mark_language

        body = (
            '<hgroup class="daisy-sphinx-title-group">'
            '<p class="daisy-sphinx-eyebrow">Sich vorstellen</p><h1>Hi</h1></hgroup>'
            '<p class="daisy-sphinx-eyebrow">Not the page title</p>'
        )
        assert mark_language(body, "de") == (
            '<hgroup class="daisy-sphinx-title-group">'
            '<p class="daisy-sphinx-eyebrow" lang="de">Sich vorstellen</p>'
            "<h1>Hi</h1></hgroup>"
            '<p class="daisy-sphinx-eyebrow">Not the page title</p>'
        )

    def test_an_eyebrow_outside_the_title_group_is_left_alone(self):
        from ol.docs.target_title import mark_language

        body = '<p class="daisy-sphinx-eyebrow">Raw HTML</p>'
        assert mark_language(body, "de") == body

    @pytest.mark.parametrize(
        ("page", "eyebrow"),
        [
            (TITLED, '<p class="daisy-sphinx-eyebrow" lang="de">Sich vorstellen</p>'),
            (
                "---\ntarget-title: to be & to have\n---\n# *sein* & *haben*\n\nL.\n",
                '<p class="daisy-sphinx-eyebrow" lang="en">to be &amp; to have</p>',
            ),
            (
                "---\ntarget-title: Sich vorstellen\neyebrow: A1 How to\n---\n"
                "# Hi\n\nLead.\n",
                '<p class="daisy-sphinx-eyebrow">A1 How to</p>',
            ),
        ],
    )
    def test_the_theme_draws_the_eyebrow_with_its_language(self, build, page, eyebrow):
        html = build(page, conf='html_theme = "daisyui"\n').html()
        assert eyebrow in html

    def test_only_a_page_whose_eyebrow_it_set_is_marked(self):
        from ol.docs.target_title import write_language

        env = SimpleNamespace(ol_eyebrow_languages={"a1/greet": "de"})
        app = SimpleNamespace(env=env)
        eyebrow = (
            '<hgroup class="daisy-sphinx-title-group">'
            '<p class="daisy-sphinx-eyebrow">A1 How to</p>'
        )
        own, ours = {"body": eyebrow}, {"body": eyebrow}
        write_language(app, "a1/own", "page.html", own, None)
        write_language(app, "a1/greet", "page.html", ours, None)
        assert own["body"] == eyebrow
        assert 'lang="de"' in ours["body"]

    @pytest.mark.parametrize(
        ("theme", "setting", "expected"),
        [
            ("daisyui", None, True),
            ("pydata_sphinx_theme", None, False),
            ("pydata_sphinx_theme", True, True),
            ("daisyui", False, False),
        ],
    )
    def test_the_theme_and_the_setting_decide(self, theme, setting, expected):
        from ol.docs.target_title import eyebrow_wanted

        config = SimpleNamespace(html_theme=theme, ol_target_title_eyebrow=setting)
        assert eyebrow_wanted(config) is expected

    @pytest.mark.parametrize(
        ("setting", "draws_eyebrows", "marked", "expected"),
        [
            (None, True, True, True),
            (None, False, True, False),
            (True, False, True, True),
            (None, True, False, False),
        ],
    )
    def test_the_html_writer_leaves_it_out_only_where_it_is_the_eyebrow(
        self, setting, draws_eyebrows, marked, expected
    ):
        from ol.docs.target_title import drawn_as_eyebrow, target_title

        translator = SimpleNamespace(
            config=SimpleNamespace(ol_target_title_eyebrow=setting)
        )
        if draws_eyebrows:
            translator.open_eyebrow = lambda node: None
        node = target_title("x", "x")
        if marked:
            node["eyebrow"] = True
        assert drawn_as_eyebrow(translator, node) is expected


class TestCultureNote:
    def test_it_is_a_notice_with_its_own_title_and_class(self, build):
        html = build(f"# Greet\n\nThe lead.\n\n{NOTE}").html()
        assert 'class="ol-culture-note admonition"' in html
        assert '<p class="admonition-title">Culture note</p>' in html
        assert "only their surname at work" in html

    def test_the_latex_output_draws_it_in_its_own_colours(self, build):
        tex = build(f"# Greet\n\nThe lead.\n\n{NOTE}", "latex").latex()
        assert "div.note_border-TeXcolor={HTML}{6B3D99}" in tex
        assert "\\begin{sphinxadmonition}{note}" in tex
        assert "\\end{sphinxadmonition}}" in tex


SCENE = ":::{scene}\nJulia's heating stops, and she writes to *Herr Braun*.\n:::\n"


class TestScene:
    def test_it_is_its_sentences_in_a_container_of_its_own(self, build):
        html = build(f"# Email\n\nThe lead.\n\n## Example: Heating\n\n{SCENE}").html()
        assert '<div class="ol-scene docutils container">' in html
        assert "Julia’s heating stops" in html or "Julia's heating stops" in html
        assert "admonition" not in html

    def test_the_latex_output_draws_its_sentences(self, build):
        tex = build(f"# Email\n\nThe lead.\n\n{SCENE}", "latex").latex()
        assert "heating stops" in tex

    def test_the_stylesheet_sets_it_apart(self):
        css = (
            Path(__file__).parents[1] / "docs" / "_static" / "page-parts.css"
        ).read_text(encoding="utf-8")
        rule = css[css.index(".ol-scene {") :]
        rule = rule[: rule.index("}")]
        assert "font-style: italic" in rule
        assert "border-left: 2px solid var(--rule-strong" in rule
        assert "color: var(--text-muted" in rule


class TestWantedPages:
    PAGES = {
        "index": "# Course\n\n```{toctree}\na1/greet\n```\n",
        "a1/greet": (
            "(a1-greet)=\n# Greet\n\n"
            "Use [the formal form](#a1-grammar-formal-you).\n\n"
            "Read [the dative](#a1-grammar-dativ) first.\n"
        ),
    }
    DATIV = "(a1-grammar-dativ)=\n# Dativ\n\nThe case.\n"

    def test_a_link_to_a_missing_page_is_drawn_as_its_text(self, build):
        html = build(self.PAGES).html("a1/greet")
        assert '<span class="ol-wanted">the dative</span>' in html

    def test_the_build_passes_and_logs_each_wanted_page(self, build):
        done = build(self.PAGES)
        assert "greet.md" not in done.warnings.getvalue()
        assert "wanted page a1-grammar-dativ\n" in done.status.getvalue()

    def test_a_link_with_no_text_is_a_warning_and_shows_the_page_name(self, build):
        pages = dict(self.PAGES)
        pages["a1/greet"] = "# Greet\n\nSee ([](#a1-grammar-formal-you)).\n"
        done = build(pages)
        assert '<span class="ol-wanted">You</span>' in done.html("a1/greet")
        assert (
            "the link to a1-grammar-formal-you, a page not written yet, has no text"
            in done.warnings.getvalue()
        )

    def test_a_link_close_to_a_label_that_exists_is_a_warning(self, build):
        pages = {
            "index": "# Course\n\n```{toctree}\na1/greet\na1/grammar/dativ\n```\n",
            "a1/grammar/dativ": self.DATIV,
            "a1/greet": "# Greet\n\nRead [the dative](#a1-grammar-dative).\n",
        }
        done = build(pages)
        assert (
            "broken link to a1-grammar-dative, did you mean a1-grammar-dativ?"
            in done.warnings.getvalue()
        )

    def test_a_link_to_a_page_that_exists_is_still_a_link(self, build):
        pages = dict(self.PAGES)
        pages["index"] = "# Course\n\n```{toctree}\na1/greet\na1/grammar/dativ\n```\n"
        pages["a1/grammar/dativ"] = self.DATIV
        html = build(pages).html("a1/greet")
        assert 'ol-wanted">the dative' not in html
        assert 'href="grammar/dativ.html#a1-grammar-dativ"' in html
        assert '<span class="ol-wanted">the formal form</span>' in html

    def test_a_label_link_resolves_in_the_json_build(self, build):
        pages = dict(self.PAGES)
        pages["index"] = "# Course\n\n```{toctree}\na1/greet\na1/grammar/dativ\n```\n"
        pages["a1/grammar/dativ"] = self.DATIV
        done = build(pages, "json")
        body = json.loads(
            (done.out / "a1" / "greet.fjson").read_text(encoding="utf-8")
        )["body"]
        assert "grammar/dativ/#a1-grammar-dativ" in body
        assert "myst.xref_missing" not in done.warnings.getvalue()

    def test_a_path_link_to_a_missing_page_is_drawn_as_its_text(self, build):
        pages = dict(self.PAGES)
        pages["a1/greet"] = "# Greet\n\nRead [the dative](/a1/grammar/dativ.md).\n"
        html = build(pages).html("a1/greet")
        assert '<span class="ol-wanted">the dative</span>' in html


class TestExampleTabs:
    def test_example_blocks_in_formal_and_informal_tabs_are_drawn(self, build):
        block = ":::{{ol-examples}}\n:presenters: emilia\n{}\n: Hello.\n:::\n"
        page = (
            "# Greet\n\nThe lead.\n\n::::::{tab-set}\n\n"
            f":::::{{tab-item}} Informal\n{block.format('Hallo')}:::::\n\n"
            f":::::{{tab-item}} Formal\n{block.format('Guten Tag')}:::::\n\n"
            "::::::\n"
        )
        html = build(page).html()
        assert html.count("sd-tab-item") >= 2
        assert html.count('class="ol-examples') == 2
        assert "Hallo" in html
        assert "Guten Tag" in html


class TestPageLink:
    @pytest.mark.parametrize(
        ("target", "page"),
        [
            ("/a1/grammar/cases/dativ.md", "a1/grammar/cases/dativ"),
            ("/a1/grammar/cases/dativ", "a1/grammar/cases/dativ"),
            ("dativ.md#use", "a1/grammar/dativ"),
            ("../how-to/greet.md", "a1/how-to/greet"),
        ],
    )
    def test_a_page_link_names_its_page(self, target, page):
        assert page_link("a1/grammar/akkusativ", target) == page

    @pytest.mark.parametrize(
        "target",
        ["https://example.org/a.md", "#use", "dativ", "/a1/_static/sound.mp3"],
    )
    def test_anything_else_names_no_page(self, target):
        assert page_link("a1/grammar/akkusativ", target) is None

    def test_the_words_of_a_page_name(self):
        assert words_of("a1/grammar/formal-you") == "Formal you"


def write(root: Path, name: str, text: str) -> None:
    page = root / f"{name}.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")


def test_wanted_pages_maps_each_missing_label_to_its_linking_pages(tmp_path):
    write(
        tmp_path,
        "a1/grammar/dativ",
        "(a1-grammar-dativ)=\n# Dativ\n\nSee [x](#a1-grammar-akkusativ).\n",
    )
    write(tmp_path, "a1/how-to/greet", "# Greet\n\nSee [x](#a1-grammar-akkusativ).\n")
    write(tmp_path, "a1/how-to/thank", "# Thank\n\nSee [x](#a1-grammar-dativ).\n")
    found = wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md")))
    assert found == {"a1-grammar-akkusativ": ["a1/grammar/dativ", "a1/how-to/greet"]}


def test_a_link_close_to_a_label_that_exists_is_not_wanted(tmp_path):
    write(tmp_path, "a1/grammar/dativ", "(a1-grammar-dativ)=\n# Dativ\n\nThe case.\n")
    write(tmp_path, "a1/how-to/greet", "# Greet\n\n[x](#a1-grammar-dative).\n")
    assert wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md"))) == {}


def test_a_link_to_a_page_of_another_level_with_the_same_name_is_wanted(tmp_path):
    write(
        tmp_path,
        "a2/topics/health-and-wellbeing/at-the-doctors",
        "(a2-topics-at-the-doctors)=\n# At the doctor's\n\nA visit.\n",
    )
    write(tmp_path, "a1/how-to/greet", "# Greet\n\n[x](#a1-topics-at-the-doctors).\n")
    assert wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md"))) == {
        "a1-topics-at-the-doctors": ["a1/how-to/greet"]
    }


def test_a_link_to_a_section_anchor_of_another_page_is_not_wanted(tmp_path):
    write(
        tmp_path,
        "a1/grammar/verbs/modal-verbs",
        "(a1-grammar-verbs-modal-verbs)=\n# Modal verbs\n\nThe lead.\n\n"
        "(a1-grammar-verbs-modal-verbs-can)=\n## Can\n\nAbility.\n",
    )
    write(
        tmp_path,
        "a1/how-to/ask",
        "# Ask\n\nSee [can](#a1-grammar-verbs-modal-verbs-can).\n",
    )
    assert wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md"))) == {}


def test_a_label_in_code_is_no_target(tmp_path):
    write(
        tmp_path,
        "a1/grammar/verbs/modal-verbs",
        "(a1-grammar-verbs-modal-verbs)=\n# Modal verbs\n\n"
        "```\n(a1-grammar-verbs-modal-verbs-must)=\n```\n",
    )
    write(
        tmp_path,
        "a1/how-to/ask",
        "# Ask\n\nSee [must](#a1-grammar-verbs-modal-verbs-must).\n",
    )
    assert wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md"))) == {
        "a1-grammar-verbs-modal-verbs-must": ["a1/how-to/ask"]
    }


def test_a_link_to_an_anchor_on_the_page_is_not_wanted(tmp_path):
    write(tmp_path, "a1/how-to/greet", "# Greet\n\n[x](#formal-or-casual).\n")
    assert wanted_pages(tmp_path, sorted(tmp_path.rglob("*.md"))) == {}


class TestNearPage:
    PAGES = {"a1/grammar/cases/akkusativ", "a1/grammar/cases/dativ", "a1/index"}

    @pytest.mark.parametrize(
        ("page", "near"),
        [
            ("a1/grammar/cases/akusativ", "a1/grammar/cases/akkusativ"),
            ("a1/grammar/cases/akkusativs", "a1/grammar/cases/akkusativ"),
            ("a1/grammar/cases/datv", "a1/grammar/cases/dativ"),
            ("a1/grammar/akkusativ", "a1/grammar/cases/akkusativ"),
            ("b1/grammar/cases/dativ", "a1/grammar/cases/dativ"),
        ],
    )
    def test_a_near_miss_names_the_page_it_was_meant_for(self, page, near):
        assert near_page(page, self.PAGES) == near

    @pytest.mark.parametrize(
        "page",
        [
            "a1/grammar/cases/genitiv",
            "a1/grammar/cases/dat",
            "a2/index",
            "a1/how-to/akkusativ-or-dativ",
        ],
    )
    def test_a_new_page_is_near_nothing(self, page):
        assert near_page(page, self.PAGES) is None


def test_a_link_in_code_is_not_wanted(tmp_path):
    write(tmp_path, "a1/how-to/greet", "# Greet\n\n```\n[x](#a1-grammar-gone)\n```\n")
    assert wanted_pages(tmp_path, [tmp_path / "a1/how-to/greet.md"]) == {}


def test_ol_wanted_lists_each_page_with_the_pages_that_link_to_it(tmp_path):
    (tmp_path / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    write(tmp_path, "a1/how-to/greet", "# Greet\n\nSee [x](#a1-grammar-dativ).\n")
    result = CliRunner().invoke(app, ["wanted", "--workspace", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "a1-grammar-dativ\n    linked from a1/how-to/greet" in result.output


def test_ol_wanted_writes_json(tmp_path):
    (tmp_path / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    write(tmp_path, "a1/how-to/greet", "# Greet\n\nSee [x](#a1-grammar-dativ).\n")
    write(tmp_path, "a1/how-to/thank", "# Thank\n\nSee [x](#a1-grammar-dativ).\n")
    result = CliRunner().invoke(
        app, ["wanted", "--workspace", str(tmp_path), "--format", "json"]
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.output) == [
        {
            "label": "a1-grammar-dativ",
            "linked_from": ["a1/how-to/greet", "a1/how-to/thank"],
        }
    ]


def test_ol_wanted_refuses_another_format(tmp_path):
    result = CliRunner().invoke(
        app, ["wanted", "--workspace", str(tmp_path), "--format", "xml"]
    )
    assert result.exit_code != 0


def test_ol_wanted_says_when_nothing_is_wanted(tmp_path):
    (tmp_path / "open-language.yml").write_text("language: German\nlanguage_code: de\n")
    write(tmp_path, "a1/how-to/greet", "# Greet\n\nNo links.\n")
    result = CliRunner().invoke(app, ["wanted", "--workspace", str(tmp_path)])
    assert result.exit_code == 0
    assert "No wanted pages" in result.output


def test_a_related_entry_that_names_no_page_still_stops_the_build(build):
    pages = {
        "index": "# Course\n\n```{toctree}\na1/greet\n```\n",
        "a1/greet": (
            "# Greet\n\nLead.\n\n## Related articles\n\n"
            ":::{related-articles}\na1-grammar-missing\n:::\n"
        ),
    }
    with pytest.raises(Exception, match="not pages"):
        build(pages)
