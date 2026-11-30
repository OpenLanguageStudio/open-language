"""A standalone Sphinx build renders blocks in the app's form."""

from __future__ import annotations

import re
from io import StringIO
from pathlib import Path

import pytest
from docutils import nodes
from sphinx.application import Sphinx

from ol.blocks import Example
from ol.docs.page_examples import PageExamples

WRITER = """# Weil

:::{audio-examples}
:track: a2/grammar/weil
:presenters: lina
:title: Nebensatz mit weil

Ich bleibe zu Hause, weil ich <krank> bin.
: I am staying at home because I am ill.
:::
"""

DUPLICATE = """# Denn

:::{audio-examples}
:track: a2/grammar/weil
:duplicate:
:::
"""


class Build:
    def __init__(self, root: Path, pages: dict[str, str]):
        self.root = root
        self.src = root / "src"
        self.src.mkdir()
        (self.src / "conf.py").write_text(
            'extensions = ["myst_parser", "ol.docs.audio_examples"]\n'
            'myst_enable_extensions = ["colon_fence"]\n'
        )
        toctree = "\n".join(pages)
        (self.src / "index.md").write_text(
            f"# Index\n\n```{{toctree}}\n{toctree}\n```\n"
        )
        self.out = root / "out"
        self.run(pages, fresh=True)

    def run(self, pages: dict[str, str], fresh: bool = False) -> None:
        for name, text in pages.items():
            page = self.src / f"{name}.md"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(text, encoding="utf-8")
        self.warnings = StringIO()
        Sphinx(
            str(self.src),
            str(self.src),
            str(self.out),
            str(self.root / "doctrees"),
            "html",
            status=None,
            warning=self.warnings,
            freshenv=fresh,
        ).build()

    def html(self, name: str) -> str:
        return (self.out / f"{name}.html").read_text(encoding="utf-8")


@pytest.fixture
def build(tmp_path):
    return lambda pages: Build(tmp_path, pages)


PLAIN = """# Hafen

:::{ol-examples}
:presenters: emilia
{mark}`Der` Hafen ist **groß**.
: The harbour is big.

Die Brücke heißt "Alsterbrücke".
: The bridge is called "Alsterbrücke".

    A second paragraph of the translation.
:::

:::{div} other
Nicht hier.
: Not here.
:::

:::{ol-examples}
:presenters: emilia
Der Satz.
: The sentence.
: Another translation.
:::

:::{ol-examples}
:presenters: emilia
Ein Absatz, kein Beispiel.
:::

:::{ol-examples}
:presenters: max
Noch ein Satz.
: One more sentence.
:::
"""


class TestPageExamples:
    def build(
        self,
        tmp_path: Path,
        page: str = PLAIN,
        extension: str = "ol.docs.page_examples",
    ) -> Sphinx:
        src = tmp_path / "src"
        src.mkdir()
        (src / "conf.py").write_text(
            f'extensions = ["myst_parser", "sphinx_design", "ol.docs.roles", '
            f'"{extension}"]\n'
            'myst_enable_extensions = ["colon_fence", "deflist"]\n'
            'custom_roles = ["mark"]\n'
            "suppress_warnings = ['toc.not_readable']\n"
        )
        (src / "index.md").write_text(page, encoding="utf-8")
        self.warnings = StringIO()
        app = Sphinx(
            str(src),
            str(src),
            str(tmp_path / "out"),
            str(tmp_path / "doctrees"),
            "html",
            status=None,
            warning=self.warnings,
        )
        app.build()
        return app

    def read(self, tmp_path: Path, page: str = PLAIN) -> list[Example]:
        app = self.build(tmp_path, page)
        return PageExamples.read(app.env.get_doctree("index"))

    def test_a_page_gives_what_its_blocks_show_with_no_markup(self, tmp_path):
        examples = self.read(tmp_path)
        assert examples[0] == Example(
            "Der Hafen ist groß.", "The harbour is big.", "emilia"
        )
        assert examples[1].sentence == "Die Brücke heißt “Alsterbrücke”."
        assert examples[1].translation.endswith(
            "\nA second paragraph of the translation."
        )

    def test_a_block_of_anything_but_pairs_gives_nothing(self, tmp_path):
        sentences = [example.sentence for example in self.read(tmp_path)]
        assert sentences[2:] == ["Noch ein Satz."]

    def test_each_example_is_said_by_the_presenter_its_box_names(self, tmp_path):
        presenters = [example.presenter for example in self.read(tmp_path)]
        assert presenters == ["emilia", "emilia", "max"]

    def test_the_box_is_drawn_as_a_div_of_its_class(self, tmp_path):
        self.build(tmp_path)
        html = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
        assert '<div class="ol-examples docutils">' in html

    @pytest.mark.parametrize("presenters", ["", ":presenters: emilia, max\n"])
    def test_a_box_that_does_not_name_one_presenter_warns_and_names_none(
        self, tmp_path, presenters
    ):
        page = f"# Hafen\n\n:::{{ol-examples}}\n{presenters}Ja.\n: Yes.\n:::\n"
        app = self.build(tmp_path, page)
        assert "presenter" in self.warnings.getvalue()
        examples = PageExamples.read(app.env.get_doctree("index"))
        assert [example.presenter for example in examples] == [""]

    def test_each_box_of_pairs_draws_the_shared_example_list(self, tmp_path):
        self.build(tmp_path)
        html = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
        lists = re.findall(r'<dl class="([^"]*)"', html)
        # The div of another class and the box whose pair has two
        # translations draw their lists as written.
        assert ["ol-example-list" in classes.split() for classes in lists] == [
            True,
            False,
            False,
            True,
        ]

    def test_a_box_of_anything_but_pairs_is_shown_as_written(self, tmp_path):
        self.build(tmp_path)
        html = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
        assert "Ein Absatz, kein Beispiel." in html

    DIALOGUE = (
        "# Käse\n\n:::{ol-examples}\n:mode: dialogue\n:presenters: emilia, deniz\n"
        "emilia: {mark}`Welchen` Käse möchten Sie?\n: Which cheese would you like?\n"
        "deniz: {mark}`Diesen` Käse, bitte.\n: This cheese, please.\n:::\n"
    )

    def test_a_dialogue_box_gives_each_line_with_who_says_it(self, tmp_path):
        assert self.read(tmp_path, self.DIALOGUE) == [
            Example(
                "Welchen Käse möchten Sie?", "Which cheese would you like?", "emilia"
            ),
            Example("Diesen Käse, bitte.", "This cheese, please.", "deniz"),
        ]
        assert "ERROR" not in self.warnings.getvalue()

    def test_a_dialogue_box_is_drawn_with_its_class_and_no_slugs(self, tmp_path):
        self.build(tmp_path, self.DIALOGUE)
        html = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
        assert '<div class="ol-examples ol-examples-dialogue docutils">' in html
        assert "emilia:" not in html
        assert "deniz:" not in html
        assert re.search(r'<dl class="[^"]*\bol-example-list\b', html)

    def test_a_dialogue_line_that_opens_on_a_role_loses_only_its_slug(self, tmp_path):
        app = self.build(tmp_path, self.DIALOGUE)
        doctree = app.env.get_doctree("index")
        terms = [term.astext() for term in doctree.findall(nodes.term)]
        assert terms == ["Welchen Käse möchten Sie?", "Diesen Käse, bitte."]

    @pytest.mark.parametrize(
        ("change", "problem"),
        [
            (("emilia, deniz", "emilia"), "names its two presenters"),
            (("deniz: {mark}", "max: {mark}"), "whom :presenters: does not list"),
            ((":mode: dialogue", ":mode: passage"), ":mode: is examples or dialogue"),
        ],
    )
    def test_a_dialogue_box_with_a_problem_is_reported_and_names_no_one(
        self, tmp_path, change, problem
    ):
        app = self.build(tmp_path, self.DIALOGUE.replace(*change))
        assert problem in self.warnings.getvalue()
        examples = PageExamples.read(app.env.get_doctree("index"))
        assert not any(example.presenter for example in examples)

    def test_the_audio_examples_extension_brings_the_box(self, tmp_path):
        app = self.build(tmp_path, extension="ol.docs.audio_examples")
        assert len(PageExamples.read(app.env.get_doctree("index"))) == 3


class TestAudioExamplesDirective:
    def test_a_paragraph_break_in_a_model_text_shows_as_a_gap(self, tmp_path):
        page = (
            "# Brief\n\n:::{audio-examples}\n:track: a1/writing/brief\n"
            ":mode: passage\n:presenters: lina\n\nLiebe Anna,\n\nbis bald.\n"
            ": Dear Anna,\n\n: see you soon.\n:::\n"
        )
        built = Build(tmp_path, {"brief": page})
        html = (built.out / "brief.html").read_text(encoding="utf-8")
        assert "Liebe Anna,<br><br>bis bald." in html
        assert "Dear Anna,<br><br>see you soon." in html

    def test_a_track_draws_the_list_a_box_draws_with_its_translations_hidden(
        self, build
    ):
        html = build({"a2/grammar/weil": WRITER}).html("a2/grammar/weil")
        (classes,) = re.findall(r'<dl class="([^"]*)"', html)
        assert {"ol-example-list", "ae-list", "ae-hidden"} <= set(classes.split())
        assert "<dt>Ich bleibe zu Hause" in html

    def test_a_track_shows_its_quotation_marks_as_they_are_spoken(self, build):
        page = WRITER.replace("<krank>", '"krank"')
        done = build({"a2/grammar/weil": page, "a2/grammar/denn": DUPLICATE})
        for name in ("a2/grammar/weil", "a2/grammar/denn"):
            assert "weil ich &quot;krank&quot; bin." in done.html(name)

    def test_a_block_that_writes_shows_its_examples_escaped(self, build):
        html = build({"a2/grammar/weil": WRITER}).html("a2/grammar/weil")
        assert "weil ich &lt;krank&gt; bin." in html
        assert "I am staying at home because I am ill." in html

    def test_a_duplicate_shows_the_examples_of_the_block_that_writes(self, build):
        done = build({"a2/grammar/weil": WRITER, "a2/grammar/denn": DUPLICATE})
        assert "weil ich &lt;krank&gt; bin." in done.html("a2/grammar/denn")
        assert "audio-examples:" not in done.warnings.getvalue()

    def test_a_duplicate_follows_its_track_when_only_the_writer_changes(self, build):
        done = build({"a2/grammar/weil": WRITER, "a2/grammar/denn": DUPLICATE})
        done.run({"a2/grammar/weil": WRITER.replace("krank", "müde")})
        assert "weil ich &lt;müde&gt; bin." in done.html("a2/grammar/denn")

    def test_a_duplicate_of_a_track_nobody_writes_warns(self, build):
        done = build({"a2/grammar/denn": DUPLICATE})
        assert "orphan_duplicate" in done.warnings.getvalue()

    def test_a_track_written_on_two_pages_warns(self, build):
        done = build({"a2/grammar/weil": WRITER, "a2/grammar/denn": WRITER})
        assert done.warnings.getvalue().count("written_twice") == 2

    def test_a_refused_block_warns_with_its_code(self, build):
        page = WRITER.replace(":title: Nebensatz mit weil\n", ":duplicate:\n")
        done = build({"a2/grammar/weil": page})
        assert "duplicate_writes" in done.warnings.getvalue()

    def test_a_block_that_cannot_be_read_warns(self, build):
        page = WRITER.replace("Ich bleibe", ": Ich bleibe")
        done = build({"a2/grammar/weil": page})
        assert "a2/grammar/weil" in done.warnings.getvalue()
