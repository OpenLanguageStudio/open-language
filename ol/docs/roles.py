import re
from html import escape

from docutils import nodes
from docutils.parsers.rst import roles
from sphinx import addnodes
from sphinx.util import logging

from ol.language import Language
from ol.levels import LEVEL_COLOURS

logger = logging.getLogger(__name__)

SEPARATOR = " | "
NOTE = re.compile(r"^(.*?)\s*<([^<>]+)>$", re.S)
"""A marked word with its note: ``möchte <conjugated, second place>``."""
NOTE_CLASS = "ol-mark-note"
GLUED_CLASS = "ol-mark--glued"
"""A mark written against letters, as part of a word: ``ein{akk}`en```."""
_WORD_CHAR = re.compile(r"\w")
TAUGHT_CLASS = "ol-taught"
"""Words in the language taught, inside English prose."""


class marked(nodes.inline):
    """A word a marking role colours, with the note that says why, if it has one.

    The note is kept as the ``note`` attribute, not as text, so a sentence read
    from the page holds the word alone.
    """


def visit_marked_html(self, node: marked) -> None:
    """Open the mark: a span, or a button that shows its note in a popover."""
    classes = " ".join(node["classes"])
    note = node.get("note")
    if not note:
        self.body.append(f'<span class="{classes}">')
        return
    count = getattr(self, "_ol_note_count", 0) + 1
    self._ol_note_count = count
    node["note_id"] = f"ol-note-{count}"
    self.body.append(
        f'<button type="button" class="{classes} ol-mark--noted" '
        f'popovertarget="{node["note_id"]}">'
    )


def depart_marked_html(self, node: marked) -> None:
    """Close the mark, and put its note after it as a popover."""
    note = node.get("note")
    if not note:
        self.body.append("</span>")
        return
    self.body.append(
        f'</button><span id="{node["note_id"]}" class="{NOTE_CLASS}" popover>'
        f"{escape(note)}</span>"
    )


def visit_marked_latex(self, node: marked) -> None:
    """Open the role's LaTeX command."""
    self.body.append(rf"\{node['latex_command']}{{")


def depart_marked_latex(self, node: marked) -> None:
    """Close the command, and give the note as a footnote."""
    note = node.get("note")
    self.body.append("}")
    if note:
        self.body.append(rf"\footnote{{{self.encode(note)}}}")


def visit_marked_text(self, node: marked) -> None:
    """Every other builder draws the word alone."""


def depart_marked_text(self, node: marked) -> None:
    """Every other builder draws the word alone."""


def make_colored_role(color, latex_command):
    """Make a marking role, which colours a word and may give a note on it.

    ``{verb}`möchte``` colours the word. ``{verb}`möchte <conjugated, second
    place>``` also gives a note: clicking or tapping the word shows it in a
    popover, and the word is a button, so a keyboard reaches it.

    Args:
        color: The role's name, which is also its colour's class.
        latex_command: The LaTeX command that colours the word.

    Returns:
        The role function.
    """

    # Signature and mutable defaults are fixed by the docutils role API.
    def role(name, rawtext, text, lineno, inliner, options={}, content=[]):  # noqa: B006
        found = NOTE.match(text)
        word, note = (found[1], " ".join(found[2].split())) if found else (text, "")
        # Namespaced, plus the bare role name for backwards compatibility.
        # Role names like `mo`, `te` and `article` are short enough to
        # collide with a theme or a utility class in a shared namespace.
        node = marked(
            word,
            word,
            classes=["ol-mark", f"ol-mark--{color}", color],
            latex_command=latex_command,
        )
        if note:
            node["note"] = note
        return [node], []

    return role


def make_taught_role(code):
    """Make the role for words in the language taught inside English prose.

    The role is named by the language's code, ``{de}`Soll ich …?```, and draws
    the words in italics, with the language as ``lang``::

        <span class="ol-taught" lang="de">Soll ich …?</span>

    A translator of the English prose leaves these words as they are.

    Args:
        code: The language code.

    Returns:
        The role function.
    """

    # Signature and mutable defaults are fixed by the docutils role API.
    def role(name, rawtext, text, lineno, inliner, options={}, content=[]):  # noqa: B006
        # docutils writes a "language-" class as the element's lang.
        node = nodes.inline(text, text, classes=[TAUGHT_CLASS, f"language-{code}"])
        return [node], []

    return role


def language_code():
    """Read the language repository's ``language_code``.

    Returns:
        The code, or ``None`` when the repository sets none.
    """
    try:
        return Language().code
    except (FileNotFoundError, KeyError):
        return None


INSTRUCTION_LANGUAGE = "en"
"""The language every heading and translation is written in besides the one taught."""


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


def subtitle_language(title: nodes.title):
    """The language of a heading's subtitle: the other one from the heading's.

    A heading that opens on a word in the language taught gets an English
    subtitle. Any other heading gets one in the language taught.

    Args:
        title: The heading the subtitle stands under.

    Returns:
        The subtitle's language code, or ``None`` when the language repository
        sets none.
    """
    if opens_in_language_taught(title):
        return INSTRUCTION_LANGUAGE
    return language_code()


def make_stack_role(code):
    """Make the ``stack`` role, which shows a phrase with its translation beneath.

    Args:
        code: The language code of the phrase, or ``None`` to omit ``lang``.

    Returns:
        The role function.
    """
    lang = f' lang="{escape(code)}"' if code else ""

    # Signature and mutable defaults are fixed by the docutils role API.
    def role(name, rawtext, text, lineno, inliner, options={}, content=[]):  # noqa: B006
        target, separator, translation = text.partition(SEPARATOR)
        if not separator:
            env = inliner.document.settings.env
            logger.warning(
                "stack: expected 'phrase | translation', got %r",
                text,
                location=(env.docname, lineno),
            )
            return [nodes.Text(text)], []
        html = (
            f'<span class="ol-stack"><span class="ol-stack-target"{lang}>'
            f"{escape(target.strip())}</span>"
            f'<span class="ol-stack-translation">{escape(translation.strip())}'
            "</span></span>"
        )
        return [nodes.raw("", html, format="html")], []

    return role


# Signature and mutable defaults are fixed by the docutils role API.
def level_role(name, rawtext, text, lineno, inliner, options={}, content=[]):  # noqa: B006
    """Draw a level, written ``{level}`B1```, as a badge in the level's colour.

    The colour is written on the badge itself, so the badge looks the same
    wherever the page's HTML is drawn, with or without this package's
    stylesheet. The stylesheet gives it its shape.
    """
    code = text.strip().lower()
    colour = LEVEL_COLOURS.get(code)
    if colour is None:
        env = inliner.document.settings.env
        logger.warning(
            "level: %r is not a level, write one of %s",
            text,
            ", ".join(level.upper() for level in LEVEL_COLOURS),
            location=(env.docname, lineno),
        )
        return [nodes.Text(text)], []
    return [nodes.raw("", level_badge_html(code), format="html")], []


def level_badge_html(code: str) -> str:
    """The HTML of a level's badge, in the level's colour.

    Args:
        code: The level, in lower case, such as ``b1``.

    Returns:
        The badge as a ``span``.
    """
    colour = LEVEL_COLOURS[code]
    return (
        f'<span class="ol-level ol-level--{code}" style="background-color: '
        f'{colour.background}; color: {colour.text}">{code.upper()}</span>'
    )


def show_term_names(app, doctree):
    """Show a glossary entry's name in the language taught, in brackets after it.

    Sphinx keeps the classifier of ``Noun : Nomen`` for its index and shows
    nothing of it on the page.
    """
    for term in doctree.findall(nodes.term):
        for index in term.findall(addnodes.index):
            name = index["entries"][0][4]
            if name:
                term += nodes.inline(
                    f" ({name})", f" ({name})", classes=["ol-term-name"]
                )


def _glued(neighbour: nodes.Node | None, at: int) -> bool:
    """Whether a neighbouring node's text meets the mark with a word character."""
    if neighbour is None:
        return False
    text = neighbour.astext()
    return bool(text) and bool(_WORD_CHAR.match(text[at]))


def glue_marks(app, doctree) -> None:
    """Class each mark written inside a word, with no space on one side.

    ``ein{akk}`en``` marks the ending of one word. Its padding would open a
    gap and show two words, so the stylesheet draws a glued mark without it.
    A mark set off by spaces or punctuation keeps its padding.
    """
    for node in doctree.findall(marked):
        parent = node.parent
        if parent is None:
            continue
        at = parent.index(node)
        before = parent[at - 1] if at > 0 else None
        after = parent[at + 1] if at + 1 < len(parent) else None
        if _glued(before, -1) or _glued(after, 0):
            node["classes"].append(GLUED_CLASS)


def setup(app):

    # Load roles from conf.py
    app.add_config_value("custom_roles", [], "env")

    def register_custom_roles(app):
        for class_name in app.config.custom_roles:
            roles.register_local_role(
                class_name, make_colored_role(class_name, f"{class_name}def")
            )

    app.connect("builder-inited", register_custom_roles)
    app.add_node(
        marked,
        html=(visit_marked_html, depart_marked_html),
        latex=(visit_marked_latex, depart_marked_latex),
        text=(visit_marked_text, depart_marked_text),
        man=(visit_marked_text, depart_marked_text),
        texinfo=(visit_marked_text, depart_marked_text),
    )

    def register_taught_role(app):
        code = language_code()
        if code:
            roles.register_local_role(code, make_taught_role(code))

    app.connect("builder-inited", register_taught_role)
    app.connect(
        "builder-inited",
        lambda app: app.add_role("stack", make_stack_role(language_code())),
    )
    app.add_role("level", level_role)

    # app.add_css_file("custom.css")  # optional: for HTML
    # roles.register_local_role('noun', make_colored_role('noun', 'noundef'))
    # roles.register_local_role('verb', make_colored_role('verb', 'verbdef'))

    # app.add_config_value('latex_elements', {}, 'env')
    app.add_config_value("custom_roles_loaded", True, "env")
    app.connect("doctree-read", show_term_names)
    app.connect("doctree-read", glue_marks)
