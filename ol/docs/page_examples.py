"""The ``ol-examples`` box, and reading a page's boxes from its doctree.

An examples box shows sentences beside the explanation they illustrate. It
holds a definition list, each term a sentence and each definition its
translation, and names the one presenter who says them::

    :::{ol-examples}
    :presenters: emilia
    Ich bin müde.
    : I am tired.
    :::

A box in ``dialogue`` mode holds one short exchange instead, where one
sentence cannot show the point. It names its two presenters, and each sentence
opens with the slug of the presenter who says it, as a line of a dialogue track
does::

    :::{ol-examples}
    :mode: dialogue
    :presenters: emilia, deniz
    emilia: Welchen Käse möchten Sie?
    : Which cheese would you like?
    deniz: Diesen Käse, bitte.
    : This cheese, please.
    :::

Markdown would read those lines as one definition running on, so the box's
list is drawn from its lines as ``ol.blocks.Box`` reads them: each sentence
without its slug, which is kept on the list item as ``presenter``.

A build reads the page, so a sentence here is the sentence as the reader sees
it: roles and emphasis are gone, and typographic quotation marks are in.

The box's list is read and drawn by ``ol.docs.example_list``, as a track's is.
"""

from __future__ import annotations

from typing import ClassVar

from docutils import nodes
from docutils.parsers.rst import Directive, directives
from docutils.statemachine import StringList

from ol.blocks import Box, Example
from ol.docs.example_list import ExampleList


class ExamplesBox(Directive):
    """An examples box: sentences and their translations, said by one presenter.

    It is drawn as a ``div`` of class ``ol-examples``, as sphinx-design's
    ``div`` draws one, and keeps its presenter's slug as ``presenter``. A box
    that does not name exactly one presenter by slug is reported and keeps
    none.

    A ``dialogue`` box is drawn with the class ``ol-examples-dialogue`` as
    well, keeps ``mode`` and ``presenters``, and keeps each sentence's
    presenter on its list item. A dialogue box with a problem is reported, and
    its sentences keep no presenter.
    """

    has_content = True
    option_spec: ClassVar[dict] = {
        "mode": directives.unchanged,
        "presenters": directives.unchanged,
    }

    def run(self) -> list[nodes.Node]:
        """Draw the box and keep who says its sentences.

        Returns:
            The box, after an error for each problem it has.
        """
        box = Box.read(self.options, list(self.content))
        classes = [PageExamples.CLASS]
        if box.mode == "dialogue":
            classes.append(PageExamples.DIALOGUE_CLASS)
        node = nodes.container(classes=classes, is_div=True)
        found: list[nodes.Node] = [
            self.state_machine.reporter.error(
                f"ol-examples: {problem}", line=self.lineno
            )
            for problem in box.problems
        ]
        if box.mode == "examples" and not box.problems:
            node["presenter"] = box.presenters[0]
        elif box.mode == "dialogue":
            node["mode"] = box.mode
            node["presenters"] = list(box.presenters)
        parsed = nodes.container()
        self.state.nested_parse(self.body(box), self.content_offset, parsed)
        pairs = ExampleList.read(parsed[0]) if len(parsed) == 1 else None
        if pairs is None:
            # Anything else than sentences and translations is shown as written.
            node += parsed.children
            return [*found, node]
        drawn = ExampleList.draw(
            ((term.children, definition.children) for term, definition in pairs),
            parsed[0]["classes"],
        )
        if box.lines and not box.problems:
            for item, line in zip(drawn.children, box.lines, strict=True):
                item["presenter"] = line.presenter
        node += drawn
        return [*found, node]

    def body(self, box: Box) -> StringList:
        """The Markdown the box's list is parsed from.

        A dialogue's lines follow each other with no blank line, which Markdown
        reads as one definition running on. So a dialogue box whose lines were
        read is parsed from its sentences without their slugs, a blank line
        after each translation. Any other box is parsed as written.

        Args:
            box: The box as read.

        Returns:
            The lines to parse.
        """
        if not box.lines:
            return self.content
        source = self.content.source(0) if self.content else ""
        written: list[str] = []
        for line in box.lines:
            written += [line.sentence, f": {line.translation}", ""]
        return StringList(written, source)


class PageExamples:
    """The examples a page shows in its ``ol-examples`` boxes."""

    CLASS = "ol-examples"
    #: The class a ``dialogue`` box carries as well.
    DIALOGUE_CLASS = "ol-examples-dialogue"

    @classmethod
    def read(cls, doctree: nodes.document) -> list[Example]:
        """Read every ``ol-examples`` box of a page.

        Args:
            doctree: The page's doctree.

        Returns:
            The examples, in page order, each with the presenter its box
            names, or in a dialogue box the presenter who says it. An example
            has none when its box names none, or is a dialogue box with a
            problem. A box holding anything but sentences and their
            translations gives none.
        """
        found: list[Example] = []
        for block in doctree.findall(nodes.container):
            if cls.CLASS in block["classes"]:
                found += cls.pairs(block)
        return found

    @staticmethod
    def pairs(block: nodes.container) -> list[Example]:
        """Read one box's sentences and translations, and who says each.

        Args:
            block: The box.

        Returns:
            The examples, or none when the box is anything else than one
            definition list of one term and one definition each.
        """
        children = list(block.children)
        pairs = ExampleList.read(children[0]) if len(children) == 1 else None
        named = block.get("presenter", "")
        return [
            ExampleList.example(term, definition)._replace(
                presenter=named or term.parent.get("presenter", "")
            )
            for term, definition in pairs or []
        ]


def setup(app):
    """Register the ``ol-examples`` directive.

    Args:
        app: The Sphinx application.

    Returns:
        The extension's metadata.
    """
    app.add_directive("ol-examples", ExamplesBox)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
