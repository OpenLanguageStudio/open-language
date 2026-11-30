"""The ``subtitle`` directive: a section heading's subtitle in the other language.

An H2 or H3 may have a subtitle, drawn like the page title's (``target-title:``)
and pulled up close to its heading. The directive stands straight under the
heading and holds the subtitle as its argument::

    ## Question words

    :::{subtitle} W-Fragen
    :::

The subtitle is in the other language from its heading's. A heading that opens
on a word in the language taught, written in italics or with a role, such as
``## *möchten*``, gets an English subtitle. Any other heading gets one in the
language taught. The paragraph carries that language as ``lang``, so a screen
reader says it in the right voice::

    <p class="ol-target-title ol-heading-subtitle" lang="de">W-Fragen</p>

It is a subtitle, not a heading, so no contents list names it.
"""

from __future__ import annotations

from html import escape

from docutils import nodes
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

from ol.docs.roles import TAUGHT_CLASS, language_code
from ol.docs.target_title import CLASS as TITLE_CLASS

logger = logging.getLogger(__name__)

NAME = "subtitle"
CLASS = "ol-heading-subtitle"
INSTRUCTION_LANGUAGE = "en"
"""The language every heading and translation is written in besides the one taught."""


class heading_subtitle(nodes.paragraph):
    """A heading's subtitle. Drawn as a paragraph by every builder but HTML and LaTeX."""


def opens_in_language_taught(title: nodes.title) -> bool:
    """Whether a heading opens on a word in the language taught.

    Such a word is written in italics or with a role: the first thing in the
    heading is an emphasis or an inline element.

    Args:
        title: The heading.

    Returns:
        True when the heading opens on a word in the language taught.
    """
    first = next(
        (
            child
            for child in title.children
            if not (isinstance(child, nodes.Text) and not child.astext().strip())
        ),
        None,
    )
    if isinstance(first, nodes.emphasis):
        return True
    return isinstance(first, nodes.inline) and (
        TAUGHT_CLASS in first["classes"] or "ol-mark" in first["classes"]
    )


class SubtitleDirective(SphinxDirective):
    """Draw a heading's subtitle from the directive's argument.

    Its language is set once the page is read, from the heading above it.
    """

    has_content = False
    required_arguments = 1
    optional_arguments = 0
    final_argument_whitespace = True
    option_spec: dict = {}

    def run(self) -> list[nodes.Node]:
        """Draw the subtitle.

        Returns:
            The subtitle paragraph.
        """
        text = " ".join(self.arguments[0].split())
        node = heading_subtitle(text, text, classes=[TITLE_CLASS, CLASS])
        self.set_source_info(node)
        return [node]


def set_languages(app, doctree):
    """Give each subtitle the other language from its heading's.

    A subtitle that does not stand straight under an H2 or H3 is warned about.
    """
    for node in list(doctree.findall(heading_subtitle)):
        section = node.parent
        title = section[0] if isinstance(section, nodes.section) else None
        depth = 0
        parent = section
        while parent is not None and not isinstance(parent, nodes.document):
            depth += 1
            parent = parent.parent
        if (
            not isinstance(title, nodes.title)
            or section.index(node) != 1
            or depth not in (2, 3)
        ):
            logger.warning(
                "a subtitle stands straight under an H2 or H3 heading", location=node
            )
            continue
        lang = (
            INSTRUCTION_LANGUAGE if opens_in_language_taught(title) else language_code()
        )
        if lang:
            node["lang"] = lang


def visit_html(self, node: heading_subtitle) -> None:
    """Open the paragraph with the language of its text."""
    lang = f' lang="{escape(node["lang"])}"' if node.get("lang") else ""
    self.body.append(f'<p class="{TITLE_CLASS} {CLASS}"{lang}>')


def depart_html(self, node: heading_subtitle) -> None:
    """Close the paragraph."""
    self.body.append("</p>\n")


def visit_latex(self, node: heading_subtitle) -> None:
    """Set the subtitle in italics, under its section title."""
    self.body.append("\n\\begingroup\\itshape ")


def depart_latex(self, node: heading_subtitle) -> None:
    """End the subtitle's paragraph and its style."""
    self.body.append("\\par\\endgroup\n\n")


def setup(app):
    """Register the directive and its node.

    Returns:
        The extension's metadata.
    """
    app.add_node(
        heading_subtitle,
        html=(visit_html, depart_html),
        latex=(visit_latex, depart_latex),
    )
    app.add_directive(NAME, SubtitleDirective)
    app.connect("doctree-read", set_languages)
    return {
        "version": "1.0",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
