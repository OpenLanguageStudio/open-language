"""A heading's subtitle, a marked word's note and words in the language taught."""

from __future__ import annotations

import pytest

from ol.blocks import BlockReader
from ol.tests import test_page_parts as parts
from ol.tests.test_page_parts import Build

build = parts.build
language_repository = parts.language_repository

PAGE = """# Questions

The lead.

## Question words

:::{{subtitle}} W-Fragen
:::

Text.

### {heading}

:::{{subtitle}} who
:::

More text.
"""


class TestHeadingSubtitle:
    def test_an_english_heading_gets_a_subtitle_in_the_language_taught(self, build):
        html = build(PAGE.format(heading="*wer*")).html()
        subtitle = (
            '<p class="ol-target-title ol-heading-subtitle" lang="de">W-Fragen</p>'
        )
        assert subtitle in html
        assert html.index("Question words") < html.index(subtitle) < html.index("Text.")

    def test_a_heading_in_the_language_taught_gets_an_english_subtitle(self, build):
        html = build(PAGE.format(heading="*wer*, *wen* & *wem*")).html()
        assert (
            '<p class="ol-target-title ol-heading-subtitle" lang="en">who</p>' in html
        )

    def test_it_is_not_a_heading_and_no_contents_list_names_it(self, build):
        html = build(PAGE.format(heading="*wer*")).html()
        assert 'id="w-fragen"' not in html
        assert "<h2>W-Fragen" not in html

    def test_a_subtitle_away_from_a_heading_warns(self, build):
        built = build("# Questions\n\nThe lead.\n\n:::{subtitle} Fragen\n:::\n")
        assert "straight under an H2 or H3" in built.warnings.getvalue()


NOTED = (
    "# Modal verbs\n\nThe lead.\n\n"
    ":::{ol-examples}\n:presenters: maria\n"
    "Max {verb}`möchte <conjugated, second place>` Fußball {verb}`spielen`.\n"
    ": Max would like to play football.\n:::\n"
)
CONF_ROLES = (
    "extensions.append('ol.docs.roles')\ncustom_roles = ['verb']\n"
    "myst_enable_extensions = ['colon_fence', 'deflist']\n"
)


@pytest.fixture
def build_roles(tmp_path, language_repository):
    def run(page, builder="html"):
        return Build(tmp_path / builder, {"index": page}, builder, CONF_ROLES)

    return run


class TestRoleNote:
    def test_a_note_opens_in_a_popover_from_the_word(self, build_roles):
        html = build_roles(NOTED).html()
        assert (
            '<button type="button" class="ol-mark ol-mark--verb verb ol-mark--noted" '
            'popovertarget="ol-note-1">möchte</button>'
        ) in html
        assert (
            '<span id="ol-note-1" class="ol-mark-note" popover>conjugated, second '
            "place</span>"
        ) in html

    def test_a_word_without_a_note_is_a_plain_mark(self, build_roles):
        html = build_roles(NOTED).html()
        assert '<span class="ol-mark ol-mark--verb verb">spielen</span>' in html

    def test_the_sentence_read_from_the_page_holds_no_note(self, build_roles):
        from ol.docs.page_examples import PageExamples

        built = build_roles(NOTED)
        sentences = [example.sentence for example in PageExamples.read(built.doctree())]
        assert sentences == ["Max möchte Fußball spielen."]

    def test_the_spoken_sentence_holds_no_note(self):
        spoken = BlockReader.spoken(
            "Max {verb}`möchte <conjugated, second place>` Fußball {verb}`spielen`."
        )
        assert spoken == "Max möchte Fußball spielen."

    def test_latex_gives_the_note_as_a_footnote(self, build_roles):
        tex = build_roles(NOTED, "latex").latex()
        assert "\\verbdef{möchte}\\footnote{conjugated, second place}" in tex


class TestTaughtRole:
    def test_it_draws_the_words_with_their_language(self, build_roles):
        html = build_roles(
            "# Help\n\nThe lead: {de}`Soll ich …?` offers help.\n"
        ).html()
        assert '<span class="ol-taught" lang="de">Soll ich …?</span>' in html
