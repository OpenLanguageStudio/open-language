"""The page title's subtitle, drawn under the H1 from ``target-title:``.

``target-title:`` in the front matter is the title in the other language, and
the build draws it straight under the H1. It follows the rule of a heading's
subtitle (``ol.docs.heading_subtitle``): an H1 that opens on a word in the
language taught, written in italics or with a role, such as
``# *sein* & *haben*``, gets an English subtitle. Any other H1 is English and
gets one in the language taught. The paragraph carries that language::

    <p class="ol-target-title" lang="de">Sich vorstellen</p>
    <p class="ol-target-title" lang="en">to be &amp; to have</p>

It is a subtitle, not a heading, so the sidebar and the page contents never
list it.

Under a theme that draws an eyebrow, the short line above a page's title
(sphinx-daisyui 0.5 and later, ``html_theme = "daisyui"``), the HTML build puts
the title in the other language there instead and draws no subtitle: it sets the
page's ``eyebrow`` metadata, unless the page sets ``eyebrow:`` itself. The
``ol_target_title_eyebrow`` setting in ``conf.py`` decides it: ``True``,
``False``, or ``None`` (the default) for "when the theme is daisyui". Other
builders, such as LaTeX, always draw the subtitle.
"""

from __future__ import annotations

from html import escape

from docutils import nodes

from ol.authoring.situations import front_matter
from ol.docs.roles import subtitle_language

KEY = "target-title"
CLASS = "ol-target-title"
CONFIG = "ol_target_title_eyebrow"
EYEBROW = "eyebrow"
EYEBROW_THEMES = {"daisyui"}


class target_title(nodes.paragraph):
    """The subtitle. Drawn as a paragraph by every builder but HTML and LaTeX."""


def titles_on(env) -> dict[str, str]:
    """The target-language title of each page that has one."""
    if not hasattr(env, "ol_target_titles"):
        env.ol_target_titles = {}
    return env.ol_target_titles


def read_title(app, docname, source):
    """Keep the page's ``target-title:`` when it is one line of text."""
    value = front_matter(source[0]).get(KEY)
    if isinstance(value, str) and value.strip():
        titles_on(app.env)[docname] = " ".join(value.split())
    else:
        titles_on(app.env).pop(docname, None)


def as_eyebrow(app) -> bool:
    """Whether the HTML build shows the title in the other language as the eyebrow."""
    if getattr(app.builder, "format", "") != "html":
        return False
    setting = getattr(app.config, CONFIG, None)
    if setting is None:
        return app.config.html_theme in EYEBROW_THEMES
    return bool(setting)


def draw(app, doctree):
    """Put the title in the other language above the H1 or straight under it."""
    text = titles_on(app.env).get(app.env.docname)
    if text and as_eyebrow(app):
        # A page's own eyebrow: front matter wins over its target-title.
        app.env.metadata.setdefault(app.env.docname, {}).setdefault(EYEBROW, text)
        return
    section = next(iter(doctree.findall(nodes.section)), None)
    if not text or section is None or not isinstance(section[0], nodes.title):
        return
    node = target_title(text, text, classes=[CLASS])
    lang = subtitle_language(section[0])
    if lang:
        node["lang"] = lang
    section.insert(1, node)


def purge(app, env, docname):
    """Forget a page's title before it is read again or after it is removed."""
    titles_on(env).pop(docname, None)


def merge(app, env, docnames, other):
    """Take the titles a parallel reader read."""
    for docname in docnames:
        if docname in titles_on(other):
            titles_on(env)[docname] = titles_on(other)[docname]


def visit_html(self, node: target_title) -> None:
    """Open the paragraph with the language of its text."""
    lang = f' lang="{escape(node["lang"])}"' if node.get("lang") else ""
    self.body.append(f'<p class="{CLASS}"{lang}>')


def depart_html(self, node: target_title) -> None:
    """Close the paragraph."""
    self.body.append("</p>\n")


def visit_latex(self, node: target_title) -> None:
    """Set the subtitle large and in italics, under the chapter or section title."""
    self.body.append("\n\\begingroup\\large\\itshape ")


def depart_latex(self, node: target_title) -> None:
    """End the subtitle's paragraph and its style."""
    self.body.append("\\par\\endgroup\n\n")


def setup(app):
    """Register the subtitle and the hooks that draw it.

    Returns:
        The extension's metadata.
    """
    app.add_node(
        target_title,
        html=(visit_html, depart_html),
        latex=(visit_latex, depart_latex),
    )
    app.add_config_value(CONFIG, None, "env", [bool, type(None)])
    app.connect("source-read", read_title)
    # After Sphinx's metadata collector, which fills env.metadata on doctree-read.
    app.connect("doctree-read", draw, priority=900)
    app.connect("env-purge-doc", purge)
    app.connect("env-merge-info", merge)
    return {
        "version": "1.0",
        "env_version": 3,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
