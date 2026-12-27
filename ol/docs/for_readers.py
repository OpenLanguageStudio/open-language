"""The ``for-readers`` directive: text written for readers of some reading languages.

A page is written in English and translated into a reading language with
Sphinx's gettext catalogs, ``locale/<code>/LC_MESSAGES/<page>.po``. A
translation replaces one paragraph, heading or list item, and can add nothing.
Text that readers of one language need and English readers do not, such as
that German *sein* is both Spanish *ser* and *estar*, goes in a
``for-readers`` block that names the languages it is for::

    :::{for-readers} es
    *Sein* traduce a la vez *ser* y *estar*.
    :::

The block takes one or more codes, ``es`` or ``es fr``. A build for one of
them, ``sphinx-build -D language=es``, shows its content in its place with no
wrapper, so a list in it continues the list before it. Every other build
leaves it out, the English one and the one that collects the strings to
translate included, so its text never reaches a catalog. Inside a notice or
another block, give the outer fence more colons than this one.
"""

from __future__ import annotations

from typing import ClassVar

from docutils import nodes
from sphinx.util.docutils import SphinxDirective

NAME = "for-readers"


def codes(argument: str) -> set[str]:
    """The reading languages a block's argument names.

    Args:
        argument: The block's argument, codes separated by spaces or commas.

    Returns:
        The codes.
    """
    return set(argument.replace(",", " ").split())


class ForReaders(SphinxDirective):
    """Text shown only in the build of a reading language the block names."""

    has_content = True
    required_arguments = 1
    final_argument_whitespace = True
    option_spec: ClassVar[dict] = {}

    def run(self) -> list[nodes.Node]:
        """Parse the content when the build's language is one the block names.

        Returns:
            The parsed content, or nothing.
        """
        if (self.config.language or "") not in codes(self.arguments[0]):
            return []
        holder = nodes.Element()
        self.state.nested_parse(self.content, self.content_offset, holder)
        return list(holder.children)


def setup(app):
    """Register the ``for-readers`` directive.

    Args:
        app: The Sphinx application.

    Returns:
        The extension's metadata.
    """
    app.add_directive(NAME, ForReaders)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
