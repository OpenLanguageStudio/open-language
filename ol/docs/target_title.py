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
page's ``eyebrow`` metadata, and gives the eyebrow the title's language when the
page is written::

    <p class="daisy-sphinx-eyebrow" lang="de">Sich vorstellen</p>

A page that sets ``eyebrow:`` itself keeps it, and its title in the other language
stays a subtitle. The ``ol_target_title_eyebrow`` setting in ``conf.py`` decides it:
``True``, ``False``, or ``None`` (the default) for "when the theme is daisyui".
LaTeX and every other builder draw the subtitle, from the same doctree, so one
doctree directory serves both builds.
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
TITLE_GROUP = '<hgroup class="daisy-sphinx-title-group">'
EYEBROW_OPEN = f'{TITLE_GROUP}<p class="daisy-sphinx-eyebrow">'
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


def eyebrow_languages_on(env) -> dict[str, str]:
    """The language of each page's eyebrow that this extension set."""
    if not hasattr(env, "ol_eyebrow_languages"):
        env.ol_eyebrow_languages = {}
    return env.ol_eyebrow_languages


def eyebrow_wanted(config) -> bool:
    """Whether the site asks for the title in the other language as the eyebrow."""
    setting = getattr(config, CONFIG, None)
    if setting is None:
        return config.html_theme in EYEBROW_THEMES
    return bool(setting)


def draw(app, doctree):
    """Put the subtitle straight under the H1, and offer it as the eyebrow.

    The subtitle node is always added, so every builder can draw it. When the
    title in the other language becomes the eyebrow, the node is marked and the
    HTML writer leaves it out.
    """
    text = titles_on(app.env).get(app.env.docname)
    section = next(iter(doctree.findall(nodes.section)), None)
    if not text or section is None or not isinstance(section[0], nodes.title):
        return
    node = target_title(text, text, classes=[CLASS])
    lang = subtitle_language(section[0])
    if lang:
        node["lang"] = lang
    metadata = app.env.metadata.setdefault(app.env.docname, {})
    if eyebrow_wanted(app.config) and EYEBROW not in metadata:
        metadata[EYEBROW] = text
        if lang:
            eyebrow_languages_on(app.env)[app.env.docname] = lang
        node[EYEBROW] = True
    section.insert(1, node)


def drawn_as_eyebrow(translator, node: target_title) -> bool:
    """Whether this HTML page shows the node as its eyebrow, not as a subtitle.

    The setting ``True`` leaves the subtitle out on any HTML theme; by default it
    is left out only where the writer draws eyebrows, as sphinx-daisyui's does.
    """
    if not node.get(EYEBROW):
        return False
    if getattr(translator.config, CONFIG, None) is True:
        return True
    return hasattr(translator, "open_eyebrow")


def mark_language(body: str, lang: str) -> str:
    """Give the page's eyebrow its language. The theme writes it without one."""
    marked = f'{TITLE_GROUP}<p class="daisy-sphinx-eyebrow" lang="{escape(lang)}">'
    return body.replace(EYEBROW_OPEN, marked, 1)


def write_language(app, pagename, templatename, context, doctree):
    """Mark the eyebrow's language in the page's body before it is written."""
    lang = eyebrow_languages_on(app.env).get(pagename)
    if lang and isinstance(context.get("body"), str):
        context["body"] = mark_language(context["body"], lang)


def purge(app, env, docname):
    """Forget a page's title before it is read again or after it is removed."""
    titles_on(env).pop(docname, None)
    eyebrow_languages_on(env).pop(docname, None)


def merge(app, env, docnames, other):
    """Take the titles a parallel reader read."""
    for docname in docnames:
        if docname in titles_on(other):
            titles_on(env)[docname] = titles_on(other)[docname]
        if docname in eyebrow_languages_on(other):
            eyebrow_languages_on(env)[docname] = eyebrow_languages_on(other)[docname]


def visit_html(self, node: target_title) -> None:
    """Open the paragraph with the language of its text, unless it is the eyebrow."""
    if drawn_as_eyebrow(self, node):
        raise nodes.SkipNode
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
    app.connect("html-page-context", write_language)
    return {
        "version": "1.0",
        "env_version": 4,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
