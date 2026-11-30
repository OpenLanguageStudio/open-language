"""Pages the tests write, with the label every page carries."""

from __future__ import annotations

from ol.authoring.labels import label_of


def labelled(rel: str, text: str = "# Page\n") -> str:
    """A page with its label on the line above its title.

    Args:
        rel: The page's file, relative to the repository, such as ``a1/x.md``.
        text: The page's Markdown.

    Returns:
        The Markdown with ``(label)=`` above the first ``# `` title.
    """
    label = label_of(rel.removesuffix(".md"))
    head, sep, rest = text.partition("# ")
    return f"{head}({label})=\n{sep}{rest}" if sep else text
