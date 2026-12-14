"""``ol lsp`` publishes the findings of ``ol validate`` and offers to bend them."""

from __future__ import annotations

from lsprotocol import types

from ol.lsp import SOURCE, bend_actions, diagnostics
from ol.tests.test_codes import LONG_TITLE
from ol.tests.test_standard import PATHS, fixture, report


def page(tmp_path, text):
    report(tmp_path, "grammar", text)
    return tmp_path / PATHS["grammar"]


def test_a_saved_page_s_findings_are_diagnostics_on_their_lines(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", LONG_TITLE, 1)
    found = diagnostics(page(tmp_path, text))
    title = next(d for d in found if d.code == "OL-S1")
    assert title.source == SOURCE
    assert title.severity == types.DiagnosticSeverity.Error
    assert title.range.start == types.Position(line=11, character=0)
    assert title.range.end == types.Position(line=11, character=len(LONG_TITLE))
    assert title.message.startswith("title 'Definite Articles in Every")


def test_a_file_outside_a_language_repository_has_no_diagnostics(tmp_path):
    other = tmp_path / "notes.md"
    other.write_text("# Notes\n")
    assert diagnostics(other) == []


def apply(text: str, action: types.CodeAction, uri: str) -> str:
    (edit,) = action.edit.changes[uri]
    lines = text.splitlines(keepends=True)
    row = edit.range.start.line
    return "".join(lines[:row]) + edit.new_text + "".join(lines[row:])


def test_the_line_quick_fix_writes_the_bend_above_the_line(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", LONG_TITLE, 1)
    path = page(tmp_path, text)
    title = next(d for d in diagnostics(path) if d.code == "OL-S1")
    uri = path.as_uri()
    line_fix, page_fix = bend_actions(uri, text.splitlines(), title)
    assert line_fix.title == "Bend OL-S1 on this line"
    assert page_fix.title == "Bend OL-S1 on the whole page"
    bent = apply(text, line_fix, uri)
    assert "<!-- OL-S1 bent:  -->\n" + LONG_TITLE in bent
    # With a reason written in, the title passes.
    path.write_text(bent.replace("bent:  -->", "bent: the set's name -->"))
    assert not [d for d in diagnostics(path) if d.code in ("OL-S1", "OL-B4")]


def test_a_finding_in_the_front_matter_is_bent_on_the_page_only(tmp_path):
    text = fixture("grammar").replace("    description:", "    summary:", 1)
    path = page(tmp_path, text)
    found = next(d for d in diagnostics(path) if d.code == "OL-F4")
    (only,) = bend_actions(path.as_uri(), text.splitlines(), found)
    assert only.title == "Bend OL-F4 on the whole page"


def test_a_bend_s_own_finding_and_another_tool_s_are_not_bent(tmp_path):
    def diagnostic(code, source=SOURCE):
        start = types.Position(line=3, character=0)
        return types.Diagnostic(
            range=types.Range(start=start, end=start),
            message="x",
            code=code,
            source=source,
        )

    lines = ["a"] * 5
    assert bend_actions("file:///p.md", lines, diagnostic("OL-B4")) == []
    assert (
        bend_actions("file:///p.md", lines, diagnostic("MD013", "markdownlint")) == []
    )
