"""Every finding carries a code and a line, and a bend covers a line or the page.

The codes live in ol/authoring/codes.yml. A check names its code, and code
that names one the file does not define, or a check that names none, fails
here. A bend on the line directly above a finding bends that line only; a bend
anywhere else bends the whole page.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from ol.authoring import codes, rules
from ol.authoring.specs_data import SPECS
from ol.authoring.validate import Report
from ol.cli import app
from ol.tests.test_standard import PATHS, fixture, report

PACKAGE = Path(__file__).resolve().parents[1]
METHODS = {"error": "error", "warn": "warning", "info": "info"}
LONG_TITLE = "# Definite Articles in Every German Sentence"
TITLE_BEND = "<!-- OL-S1 bent: the title names the whole set -->\n"


def calls():
    """Every ``rep.error``, ``rep.warn`` and ``rep.info`` in the package's code."""
    for path in PACKAGE.rglob("*.py"):
        if "tests" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in METHODS
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in ("rep", "report")
            ):
                keywords = {k.arg: k.value for k in node.keywords}
                yield path.name, node.lineno, node.func.attr, keywords


def named_codes():
    for name, line, method, keywords in calls():
        if isinstance(keywords.get("code"), ast.Constant):
            yield name, line, method, keywords["code"].value


def keys(data) -> set[str]:
    found = set()
    if isinstance(data, dict):
        for key, value in data.items():
            found.add(str(key))
            found |= keys(value)
    return found


def test_every_finding_names_its_check():
    unnamed = [
        f"{name}:{line}"
        for name, line, _method, keywords in calls()
        if "code" not in keywords and "rule" not in keywords
    ]
    assert unnamed == []


def test_every_code_the_checks_name_is_defined():
    assert {code for *_, code in named_codes()} - set(codes.CODES) == set()


def test_every_defined_code_is_used():
    used = {code for *_, code in named_codes()}
    assert set(codes.CODES) - used == set()


def test_a_check_reports_its_code_at_the_code_s_severity():
    wrong = [
        f"{name}:{line} {code} is {codes.CODES[code].severity}, reported as {method}"
        for name, line, method, code in named_codes()
        if METHODS[method] != codes.CODES[code].severity
    ]
    assert wrong == []


def test_the_codes_are_well_formed():
    raw = yaml.safe_load(codes.CODES_PATH.read_text(encoding="utf-8"))
    for code, entry in raw.items():
        assert re.fullmatch(r"OL-[A-VX-Z]\d+", code), code
        assert set(entry) <= {"severity", "summary", "anchor"}, code
        assert entry["severity"] in codes.SEVERITIES, code
        assert "—" not in entry["summary"], code


def test_the_codes_of_each_family_run_from_one_with_no_gaps():
    families: dict[str, list[int]] = {}
    for code in codes.CODES:
        prefix, number = codes.sort_key(code)
        families.setdefault(prefix, []).append(number)
    for prefix, numbers in families.items():
        assert sorted(numbers) == list(range(1, len(numbers) + 1)), prefix


def test_every_limit_a_summary_names_is_in_specs():
    names = keys(SPECS)
    for code in codes.CODES.values():
        for name in re.findall(r"`([a-z_]+)`", code.summary):
            assert name in names, (code.code, name)


def test_a_code_no_one_defined_raises(tmp_path):
    with pytest.raises(codes.UnknownCode):
        Report(tmp_path / "page.md").error("nothing", code="OL-S999")


def test_a_finding_without_a_code_raises(tmp_path):
    with pytest.raises(TypeError):
        Report(tmp_path / "page.md").error("nothing")


def findings(root: Path, category: str, text: str):
    return report(root, category, text).findings


def first(found, code):
    return next(f for f in found if f.code == code)


def test_the_title_finding_points_at_the_h1(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", LONG_TITLE, 1)
    found = first(findings(tmp_path, "grammar", text), "OL-S1")
    assert text.splitlines()[found.line - 1] == LONG_TITLE


def test_a_front_matter_finding_points_at_its_key(tmp_path):
    text = fixture("grammar").replace("    description:", "    summary:", 1)
    found = first(findings(tmp_path, "grammar", text), "OL-F4")
    assert text.splitlines()[found.line - 1] == "myst:"


def test_a_finding_in_the_body_points_at_its_line_in_the_file(tmp_path):
    text = fixture("grammar").replace("Always learn a noun", "Always — learn a noun", 1)
    found = first(findings(tmp_path, "grammar", text), "OL-W26")
    assert "—" in text.splitlines()[found.line - 1]


def test_a_bend_above_the_title_bends_the_title(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", TITLE_BEND + LONG_TITLE, 1)
    found = findings(tmp_path, "grammar", text)
    assert [f.code for f in found if f.level == "ERROR"] == []
    assert first(found, "OL-B3").message == (
        "line 12: OL-S1 bent on line 13: the title names the whole set"
    )


def test_a_line_bend_bends_only_its_line(tmp_path):
    text = (
        fixture("grammar")
        .replace("# Definite Articles", TITLE_BEND + LONG_TITLE, 1)
        .replace("\n## ", "\n## Nine words in this heading runs far too long\n\n## ", 1)
    )
    found = findings(tmp_path, "grammar", text)
    assert not [f for f in found if f.code == "OL-S1"]
    long_heading = [
        f for f in found if f.code == "OL-S16" and "Nine words" in f.message
    ]
    assert long_heading


def test_a_line_bend_does_not_bend_the_same_check_on_another_line(tmp_path):
    text = (
        fixture("grammar")
        .replace("# Definite Articles", LONG_TITLE, 1)
        .replace("Every noun has a fixed gender", TITLE_BEND + "Every noun has", 1)
    )
    found = findings(tmp_path, "grammar", text)
    assert [f.code for f in found if f.level == "ERROR"] == ["OL-S1"]
    assert first(found, "OL-B4").level == "WARN"


def test_a_bend_after_a_blank_line_bends_the_whole_page(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", LONG_TITLE, 1)
    text = text.rstrip("\n") + "\n\n" + TITLE_BEND
    found = findings(tmp_path, "grammar", text)
    assert [f.code for f in found if f.level == "ERROR"] == []
    assert first(found, "OL-B3").message.endswith(
        "OL-S1 bent: the title names the whole set"
    )


def test_stacked_bends_all_bend_the_line_below(tmp_path):
    text = fixture("grammar").replace(
        "# Definite Articles",
        TITLE_BEND
        + "<!-- OL-S3 bent: the number is part of the name -->\n"
        + "# Definite Articles in 1 German Sentence Today",
        1,
    )
    found = findings(tmp_path, "grammar", text)
    assert [f.code for f in found if f.level == "ERROR"] == []
    assert not [f for f in found if f.code == "OL-B4"]


def test_a_bend_that_bends_nothing_is_stale(tmp_path):
    text = fixture("grammar").replace(
        "# Definite Articles", TITLE_BEND + "# Definite Articles", 1
    )
    found = findings(tmp_path, "grammar", text)
    stale = first(found, "OL-B4")
    assert stale.level == "WARN"
    assert stale.line == 12
    assert not report(tmp_path, "grammar", text).failed


def test_a_bend_of_an_unknown_code_is_an_error(tmp_path):
    text = fixture("grammar").replace(
        "# Definite Articles", "<!-- OL-S999 bent: why -->\n# Definite Articles", 1
    )
    assert first(findings(tmp_path, "grammar", text), "OL-B1").level == "ERROR"


def test_a_bend_keeps_the_label_above_the_title(tmp_path):
    text = fixture("grammar").replace("# Definite Articles", TITLE_BEND + LONG_TITLE, 1)
    assert not [f for f in findings(tmp_path, "grammar", text) if f.code == "OL-L1"]


def test_bends_are_stripped_from_the_checked_text(tmp_path):
    rules_text = "<!-- OL-S1 bent: why -->\n# Title\n"
    assert rules.strip_bends(rules_text) == "\n# Title\n"
    assert [b.target for b in rules.bends(rules_text)] == [2]


runner = CliRunner()


def validate(tmp_path: Path, *args: str):
    text = fixture("grammar").replace("# Definite Articles", LONG_TITLE, 1)
    report(tmp_path, "grammar", text)
    page = PATHS["grammar"]
    return runner.invoke(
        app, ["validate", "--workspace", str(tmp_path), *args, str(tmp_path / page)]
    )


def test_gcc_format_prints_one_diagnostic_a_line(tmp_path):
    result = validate(tmp_path, "--format", "gcc")
    assert result.exit_code == 1
    line = next(ln for ln in result.stdout.splitlines() if " OL-S1 " in ln)
    assert line == (
        f"{PATHS['grammar']}:12:1: error: OL-S1 title "
        "'Definite Articles in Every German Sentence' is 6 words (maximum 5)"
    )
    pattern = re.compile(r"^[^:]+:\d+:\d+: (error|warning|info): [A-Z]{2,}-[A-Z]+\d+ ")
    assert all(pattern.match(ln) for ln in result.stdout.splitlines())


def test_json_format_prints_every_finding(tmp_path):
    result = validate(tmp_path, "--format", "json")
    found = json.loads(result.stdout)
    title = next(item for item in found if item["code"] == "OL-S1")
    assert title == {
        "path": PATHS["grammar"],
        "line": 12,
        "column": 1,
        "severity": "error",
        "code": "OL-S1",
        "message": "title 'Definite Articles in Every German Sentence' is 6 words "
        "(maximum 5)",
    }


def test_gcc_format_drops_the_line_the_editor_shows(tmp_path):
    text = fixture("grammar").replace("Always learn a noun", "Always — learn a noun", 1)
    report(tmp_path, "grammar", text)
    result = runner.invoke(
        app,
        [
            "validate",
            "--workspace",
            str(tmp_path),
            "--format",
            "gcc",
            str(tmp_path / PATHS["grammar"]),
        ],
    )
    dash = next(ln for ln in result.stdout.splitlines() if "OL-W26" in ln)
    assert ": error: OL-W26 em dash on line" in dash


def test_list_codes_lists_the_checks_and_the_writing_rules(tmp_path):
    result = runner.invoke(
        app, ["validate", "--workspace", str(tmp_path), "--list-codes"]
    )
    assert result.exit_code == 0
    assert re.search(r"^OL-S1 +error +A title is at most", result.stdout, re.M)
    assert re.search(r"^OL-W26 ", result.stdout, re.M)
