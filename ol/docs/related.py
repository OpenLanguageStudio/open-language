"""The Related articles section, drawn by the ``related-articles`` directive.

A page lists the pages a reader may want next by their labels, in the
directive under its own ``## Related articles`` heading::

    ## Related articles

    :::{related-articles}
    a1-grammar-verbs-sein-und-haben
    a1-how-to-choose-between-du-and-sie
    :::

The heading is the page's own, so "On this page" names it like any other
section. Once every page is read, the build draws the list in the directive's
place, one group for each kind of page: the categories in menu order, with
situation pages in a group of their own after How to. The links the two
retired boxes drew are folded in: on a how-to article every situation naming
it, and on a situation article the how-to articles it names.

A page with no Related articles section whose folded links are not empty gets
the section drawn as its last. ``related:`` in the front matter is retired,
and a page still holding it stops the build.
"""

from __future__ import annotations

import re
from pathlib import Path

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

from ol import sections
from ol.authoring.menu import CATEGORY_NAMES
from ol.authoring.related import DIRECTIVE, KEY
from ol.authoring.situations import front_matter
from ol.docs.situations import (
    generated_on,
    how_to_links_on,
    is_situation_page,
    link_item,
    related_on,
    situations_naming,
)
from ol.levels import LEVELS

logger = logging.getLogger(__name__)

TITLE = "Related articles"
SITUATIONS = "situations"
"""The kind of a situation page."""
KIND_NAMES = {
    "how-to": CATEGORY_NAMES["how-to"],
    SITUATIONS: "Situations",
    **{name: label for name, label in CATEGORY_NAMES.items() if name != "how-to"},
}
"""The label of each group of Related articles, in the order they are drawn.

Situations follow the how-to articles they put to use.
"""
OTHER = "More"
"""The label of the group of pages that belong to no category."""
HOW_TO_PAGE = re.compile(
    rf"(?P<level>{'|'.join(LEVELS)})/how-to/(?P<name>(?!index$)[^/]+)"
)
"""The page name of a how-to article, such as ``a1/how-to/introduce-yourself``."""


class RelatedMarker(nodes.General, nodes.Element):
    """Where a drawn section goes, on a page with no section of its own.

    It keeps its page as ``docname``, because a builder that joins every page
    into one document draws them all as the root page.
    """


class RelatedList(nodes.General, nodes.Element):
    """Where the directive's list goes, until every page is read."""


class RelatedArticlesDirective(SphinxDirective):
    """Keep the labels a page lists, and mark where their list is drawn."""

    has_content = True
    required_arguments = 0
    optional_arguments = 0
    option_spec: dict = {}

    def run(self) -> list[nodes.Node]:
        """Record the labels and leave a placeholder for the list.

        Returns:
            The placeholder.
        """
        labels = [line.strip() for line in self.content if line.strip()]
        related_on(self.env)[self.env.docname] = labels
        node = RelatedList(docname=self.env.docname)
        self.set_source_info(node)
        return [node]


def written_on(env) -> dict[str, bool]:
    """The pages that hold a Related articles section of their own."""
    if not hasattr(env, "ol_related_written"):
        env.ol_related_written = {}
    return env.ol_related_written


def retired_on(env) -> dict[str, bool]:
    """The pages that still list related pages in their front matter."""
    if not hasattr(env, "ol_related_retired"):
        env.ol_related_retired = {}
    return env.ol_related_retired


def read_front_matter(app, docname, source):
    """Note a page that still holds the retired ``related:`` key."""
    if KEY in front_matter(source[0]):
        retired_on(app.env)[docname] = True


def mark(app, doctree):
    """Note a section of the page's own, or mark where a drawn one would go."""
    env = app.env
    for section in doctree.findall(nodes.section):
        depth = 0
        parent = section.parent
        while parent is not None and not isinstance(parent, nodes.document):
            depth += 1
            parent = parent.parent
        title = section.next_node(nodes.title)
        if depth <= 1 and title is not None and title.astext() == TITLE:
            written_on(env)[env.docname] = True
    if env.docname in written_on(env):
        return
    holder = next(
        (child for child in doctree.children if isinstance(child, nodes.section)),
        doctree,
    )
    holder += RelatedMarker(docname=env.docname)


def purge(app, env, docname):
    """Forget what a page recorded before it is read again or after it is removed."""
    for store in (related_on, written_on, generated_on, retired_on):
        store(env).pop(docname, None)


def merge(app, env, docnames, other):
    """Take what the pages a parallel reader read recorded."""
    for store in (related_on, written_on, retired_on):
        for docname in docnames:
            if docname in store(other):
                store(env)[docname] = store(other)[docname]


def page_of(env, label: str) -> str | None:
    """The page a label stands in, or None when no page has it."""
    found = env.get_domain("std").labels.get(label.lower())
    return found[0] if found else None


def listed_pages(env, docname: str) -> tuple[str, ...]:
    """The pages a page lists in its directive, as far as their labels resolve.

    Args:
        env: The Sphinx build environment.
        docname: The page's name.

    Returns:
        Their page names, in the author's order, never the page's own.
    """
    found: list[str] = []
    for label in related_on(env).get(docname) or []:
        page = page_of(env, label)
        if page and page != docname and page not in found:
            found.append(page)
    return tuple(found)


def links_of(env, docname: str) -> tuple[str, ...]:
    """Every page a page links under Related articles, without repeats.

    Args:
        env: The Sphinx build environment.
        docname: The page's name.

    Returns:
        Its own entries in the author's order, then the links its retired box
        drew.
    """
    if HOW_TO_PAGE.fullmatch(docname):
        folded = situations_naming(env, docname)
    elif is_situation_page(env, docname):
        folded = tuple(how_to_links_on(env).get(docname, []))
    else:
        folded = ()
    found = dict.fromkeys([*listed_pages(env, docname), *folded])
    found.pop(docname, None)
    return tuple(found)


def pages_to_redraw(app, env):
    """Decide what each page's Related articles draws, and name those that changed.

    A page with the directive draws its links there. A page with no section of
    its own gets one drawn when it has links to show.

    Returns:
        The page names whose list is now drawn with other links, to be
        written again.
    """
    changed = []
    for docname in sorted(env.found_docs):
        links = links_of(env, docname)
        if docname in related_on(env) or (links and docname not in written_on(env)):
            drawn = links
        else:
            drawn = None
        if generated_on(env).get(docname) != drawn:
            if drawn is None:
                generated_on(env).pop(docname)
            else:
                generated_on(env)[docname] = drawn
            changed.append(docname)
    return changed


def check_entries(app, env):
    """Stop the build on a label no page has, or on front matter ``related:``."""
    failed = 0
    for docname in sorted(retired_on(env)):
        logger.error(
            "'related:' in the front matter is retired: list the pages by label "
            "in ':::{related-articles}' under '## Related articles' "
            "('ol migrate' moves them)",
            location=docname,
        )
        failed += 1
    for docname, labels in sorted(related_on(env).items()):
        for label in labels:
            page = page_of(env, label)
            if page is None:
                logger.error(
                    "Related articles lists '%s', which is the label of no page",
                    label,
                    location=docname,
                )
                failed += 1
            elif page == docname:
                logger.error(
                    "Related articles lists '%s', the page's own label",
                    label,
                    location=docname,
                )
                failed += 1
    if failed:
        raise ExtensionError(
            f"{failed} Related articles entries are not pages: see the errors above"
        )


def draw_groups(transform, links, docname: str) -> list[nodes.Node]:
    """The links, one labelled list for each kind of page, in category order.

    Args:
        transform: The post-transform drawing them.
        links: The pages to link.
        docname: The page they go on.

    Returns:
        A label and a list for each kind of page.
    """
    groups: dict[str, list[str]] = {}
    for link in links:
        groups.setdefault(kind_of(transform.env, link), []).append(link)
    drawn: list[nodes.Node] = []
    for kind in sorted(groups, key=order):
        label = KIND_NAMES.get(kind, OTHER)
        heading = nodes.paragraph(classes=["ol-related-kind"])
        heading += nodes.strong(label, label)
        items = nodes.bullet_list(classes=["ol-related-list"])
        for link in groups[kind]:
            items += link_item(transform, link, docname)
        drawn += [heading, items]
    return drawn


class DrawRelated(SphinxPostTransform):
    """Draw each page's Related articles, before references are resolved."""

    default_priority = 5

    def run(self, **kwargs) -> None:
        """Draw each directive's list, and each drawn section where a page has none."""
        for node in list(self.document.findall(RelatedList)):
            links = generated_on(self.env).get(node["docname"]) or ()
            drawn = draw_groups(self, links, node["docname"])
            if drawn:
                node.replace_self(drawn)
            else:
                node.parent.remove(node)
        for marker in list(self.document.findall(RelatedMarker)):
            links = generated_on(self.env).get(marker["docname"])
            if links:
                marker.replace_self(self.section(links, marker["docname"]))
            else:
                marker.parent.remove(marker)

    def section(self, links, docname: str) -> nodes.section:
        """Draw a whole section, for a page with none of its own.

        Args:
            links: The pages to link.
            docname: The page it goes on.

        Returns:
            A section with a group of links for each kind of page.
        """
        section = nodes.section(ids=["related-articles"], names=["related articles"])
        section += nodes.title(TITLE, TITLE)
        section += draw_groups(self, links, docname)
        return section


def kind_of(env, docname: str) -> str:
    """The kind of page a page is, or an empty string for a page of none.

    That is its category, or ``situations`` for a situation page, which sits
    in topics but is grouped on its own.
    """
    if is_situation_page(env, docname):
        return SITUATIONS
    parts = sections.as_level_path(docname.split("/"), Path(env.srcdir))
    if len(parts) >= 3 and parts[0] in LEVELS and parts[1] in CATEGORY_NAMES:
        return parts[1]
    return ""


def order(kind: str) -> int:
    """Where a kind's group stands: the kinds in ``KIND_NAMES`` order, the rest last."""
    names = list(KIND_NAMES)
    return names.index(kind) if kind in names else len(names)


def setup(app):
    """Register the directive, the section and the hooks that draw them.

    Returns:
        The extension's metadata.
    """
    app.setup_extension("ol.docs.situations")
    app.add_node(RelatedMarker)
    app.add_node(RelatedList)
    app.add_directive(DIRECTIVE, RelatedArticlesDirective)
    app.add_post_transform(DrawRelated)
    app.connect("source-read", read_front_matter)
    app.connect("doctree-read", mark)
    app.connect("env-purge-doc", purge)
    app.connect("env-merge-info", merge)
    app.connect("env-get-updated", pages_to_redraw)
    app.connect("env-check-consistency", check_entries)
    return {
        "version": "1.0",
        "env_version": 2,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
