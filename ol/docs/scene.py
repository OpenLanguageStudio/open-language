"""The ``scene`` directive: one or two sentences that set a scene.

A scene says who writes to whom and why, or who is where. It opens each
``## Example: ...`` section of a writing article, and it may set the scene on a
situation article::

    :::{scene}
    Julia's heating stops on a cold morning, and she writes to her landlord.
    :::

It has no title and no options, and it is drawn apart from the prose: italic,
muted and behind a thin rule, so it reads as neither body text nor a notice.
``ol validate`` holds it to its place and its length.
"""

from __future__ import annotations

from docutils import nodes
from sphinx.util.docutils import SphinxDirective

CLASS = "ol-scene"


class SceneDirective(SphinxDirective):
    """Draw a scene: its sentences in a container of their own."""

    has_content = True
    required_arguments = 0
    optional_arguments = 0
    option_spec: dict = {}

    def run(self) -> list[nodes.Node]:
        """Draw the scene.

        Returns:
            The scene, holding its sentences.
        """
        node = nodes.container("\n".join(self.content), classes=[CLASS])
        self.set_source_info(node)
        node.extend(self.parse_content_to_nodes(allow_section_headings=False))
        return [node]


def setup(app):
    """Register the directive.

    Returns:
        The extension's metadata.
    """
    app.add_directive("scene", SceneDirective)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
