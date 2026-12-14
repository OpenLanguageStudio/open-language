"""``ol lsp``: the findings of ``ol validate`` in an editor, as you save.

A small language server over standard input and output. When a Markdown page
of a language repository is opened or saved, it runs the same checks as
``ol validate`` on the saved file and publishes every finding as a diagnostic,
with its code (``OL-S1``, ``OL-W26``) and on its line. For each finding it offers
two quick fixes: bend the finding on its line, which puts
``<!-- OL-S1 bent:  -->`` on the line above, or bend it on the whole page, which
puts the comment at the end of the page. The reason is left for the author to
write, and ``ol validate`` reports a bend without one.

The findings that need every page of the repository, a track written twice and
the site menu, are left to ``ol validate``.

Needs the ``lsp`` extra: ``pip install open-language[lsp]``.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote, urlparse

from lsprotocol import types

from ol.authoring.codes import Finding, strip_line
from ol.authoring.validate import validate_file
from ol.workspace import find_workspace

SOURCE = "ol"
SEVERITY = {
    "error": types.DiagnosticSeverity.Error,
    "warning": types.DiagnosticSeverity.Warning,
    "info": types.DiagnosticSeverity.Information,
}
# The bends' own findings are never bent.
UNBENDABLE = "OL-B"


def path_of(uri: str) -> Path:
    """The file a ``file://`` URI names."""
    return Path(unquote(urlparse(uri).path))


def diagnostic(finding: Finding, lines: list[str]) -> types.Diagnostic:
    """A finding as a diagnostic that marks the whole of its line.

    Args:
        finding: The finding.
        lines: The page's lines, to find where the line ends.
    """
    row = max(finding.line - 1, 0)
    end = len(lines[row]) if row < len(lines) else 0
    return types.Diagnostic(
        range=types.Range(
            start=types.Position(line=row, character=0),
            end=types.Position(line=row, character=end),
        ),
        message=strip_line(finding.message),
        severity=SEVERITY[finding.severity],
        code=finding.code,
        source=SOURCE,
    )


def diagnostics(path: Path) -> list[types.Diagnostic]:
    """Every finding on the saved page at ``path``, as diagnostics."""
    if path.suffix != ".md" or not path.is_file():
        return []
    workspace = find_workspace(path)
    if workspace is None:
        return []
    report = validate_file(path, workspace)
    lines = report.source.splitlines()
    return [diagnostic(finding, lines) for finding in report.findings]


def _in_front_matter(lines: list[str], row: int) -> bool:
    """Whether line ``row`` (from 0) is part of the page's front matter."""
    if not lines or lines[0].strip() != "---":
        return False
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return row <= i
    return False


def bend_actions(
    uri: str, lines: list[str], found: types.Diagnostic
) -> list[types.CodeAction]:
    """The quick fixes that bend one diagnostic: on its line, and on the page.

    A finding in the front matter, or on the first line, has no line above it a
    comment can take, so it is bent on the page only.

    Args:
        uri: The page's URI.
        lines: The page's lines.
        found: The diagnostic.

    Returns:
        The actions, none for a diagnostic of another tool or of a bend.
    """
    code = found.code
    if (
        found.source != SOURCE
        or not isinstance(code, str)
        or code.startswith(UNBENDABLE)
    ):
        return []
    row = found.range.start.line
    actions = []
    if row > 0 and not _in_front_matter(lines, row):
        line = lines[row] if row < len(lines) else ""
        indent = line[: len(line) - len(line.lstrip())]
        at = types.Position(line=row, character=0)
        actions.append(
            _action(
                f"Bend {code} on this line",
                uri,
                types.Range(start=at, end=at),
                f"{indent}<!-- {code} bent:  -->\n",
                found,
            )
        )
    # After a blank line at the end of the page, so the bend covers the page.
    end = types.Position(line=len(lines), character=0)
    actions.append(
        _action(
            f"Bend {code} on the whole page",
            uri,
            types.Range(start=end, end=end),
            f"\n<!-- {code} bent:  -->\n",
            found,
        )
    )
    return actions


def _action(title, uri, where, text, found) -> types.CodeAction:
    return types.CodeAction(
        title=title,
        kind=types.CodeActionKind.QuickFix,
        diagnostics=[found],
        edit=types.WorkspaceEdit(
            changes={uri: [types.TextEdit(range=where, new_text=text)]}
        ),
    )


def server():
    """The language server, with its handlers."""
    from pygls.lsp.server import LanguageServer

    from ol import __version__

    ls = LanguageServer("ol", __version__)

    def publish(uri: str):
        ls.text_document_publish_diagnostics(
            types.PublishDiagnosticsParams(
                uri=uri, diagnostics=diagnostics(path_of(uri))
            )
        )

    @ls.feature(types.TEXT_DOCUMENT_DID_OPEN)
    def did_open(params: types.DidOpenTextDocumentParams):
        publish(params.text_document.uri)

    @ls.feature(types.TEXT_DOCUMENT_DID_SAVE)
    def did_save(params: types.DidSaveTextDocumentParams):
        publish(params.text_document.uri)

    @ls.feature(
        types.TEXT_DOCUMENT_CODE_ACTION,
        types.CodeActionOptions(code_action_kinds=[types.CodeActionKind.QuickFix]),
    )
    def code_action(params: types.CodeActionParams):
        uri = params.text_document.uri
        lines = ls.workspace.get_text_document(uri).source.splitlines()
        return [
            action
            for found in params.context.diagnostics
            for action in bend_actions(uri, lines, found)
        ]

    return ls


def main():
    """Serve over standard input and output."""
    server().start_io()
