"""The ``ol`` command: coursebook build, content checks and authoring helpers."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import typer

from ol.authoring.specs_data import SPECS
from ol.blocks import BlockCollection, BlockFormatError, Refusal
from ol.workspace import ROOT_EXCLUDES, one_run

app = typer.Typer(help="Open Language authoring tools")

BASELINE_FILE = ".ol-validate-baseline"
RENDER_WIDTH = SPECS["render"]["viewport_width"]


@app.command()
def docs(
    live: bool = typer.Option(False, "--live", help="Auto-rebuild with live server."),
):
    """Build the documentation."""
    if live:
        subprocess.run(
            [
                "sphinx-autobuild",
                ".",
                "_build/html",
                "--open-browser",
                "--port",
                "5000",
                "--watch",
                ".",
            ],
            check=True,
        )
    else:
        subprocess.run(
            ["sphinx-build", "-E", "-b", "html", ".", "_build/html"], check=True
        )


@app.command()
def outline(
    level: str = typer.Option("", help="Filter by CEFR level(s), e.g. 'a2 b1'."),
    category: str = typer.Option(
        "", help="Filter by category(ies), e.g. 'grammar how-to'."
    ),
    hide_sections: bool = typer.Option(
        False,
        "--hide-sections",
        help="Show article titles only; hide section headings.",
    ),
    max_heading_level: int | None = typer.Option(
        None, help="Deepest heading level to include (1=H1, 2=H1+H2, …)."
    ),
    json: bool = typer.Option(False, "--json", help="Output as JSON."),
):
    """Print the heading structure of all CEFR-level docs."""
    sys.path.insert(0, str(Path.cwd()))
    from outline import main as outline_main

    argv = []
    if level:
        argv += ["--level", *level.split()]
    if category:
        argv += ["--category", *category.split()]
    if hide_sections:
        argv.append("--hide-sections")
    if max_heading_level is not None:
        argv += ["--max-heading-level", str(max_heading_level)]
    if json:
        argv.append("--json")

    outline_main(argv)


def main() -> None:
    app()


@app.command()
def context(
    as_json: bool = typer.Option(
        False, "--json", help="Output as JSON (for agent consumption)."
    ),
):
    """Resolve working context (level, section) from the current git branch."""
    from ol.context import get_current_branch, parse_branch

    branch = get_current_branch()
    if branch is None:
        if as_json:
            print(json.dumps({"error": "could not determine current branch"}))
        else:
            typer.echo("Error: could not determine current branch.", err=True)
        raise typer.Exit(1)

    ctx = parse_branch(branch)

    if as_json:
        print(json.dumps(ctx))
        return

    typer.echo(f"Branch:      {ctx['branch']}")
    if ctx["level"] is None:
        typer.echo("Level:       (not a content branch)")
        typer.echo("Section:     -")
        typer.echo("Sub-section: -")
        typer.echo()
        typer.echo(
            "Note: This branch does not follow the content/{level}-{section} convention."
        )
    else:
        typer.echo(f"Level:       {ctx['level']}")
        typer.echo(f"Section:     {ctx['section']}")
        typer.echo(f"Sub-section: {ctx['sub_section'] or '-'}")


def _article_files(workspace: Path) -> list[Path]:
    """Every page held to the page standard.

    The standard top-level pages, then every Markdown file under the CEFR level
    directories (<level>/...), then every one under the sections
    ``open-language.yml`` declares, in its order.
    """
    from ol.sections import declared

    files = [
        page
        for name in ("index", "how_to_use", "glossary", "contributing")
        if (page := workspace / f"{name}.md").is_file()
    ]
    for level_dir in sorted(p for p in workspace.iterdir() if p.is_dir()):
        if (
            len(level_dir.name) == 2
            and level_dir.name[0] in "abc"
            and level_dir.name[1] in "12"
        ):
            files.extend(sorted(level_dir.rglob("*.md")))
    for section in declared(workspace):
        if (workspace / section).is_dir():
            files.extend(sorted((workspace / section).rglob("*.md")))
    return files


def _read_baseline(path: Path) -> set[str]:
    if not path.exists():
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    return {
        ln.strip() for ln in lines if ln.strip() and not ln.lstrip().startswith("#")
    }


def cross_page_refusals(workspace: Path) -> dict[str, list[Refusal]]:
    """The refusals that need every page, by file relative to the workspace.

    Every page of the workspace is read, whichever files are being checked, so a
    duplicate is matched with the block that writes its track wherever it is.
    While a block on any page cannot be read there is nothing to match against,
    and that page's own report fails the run instead.

    Args:
        workspace: The language repository's root.

    Returns:
        The refusals, by file path such as ``a1/grammar/dativ.md``.
    """
    found: dict[str, list[Refusal]] = {}
    try:
        collection = BlockCollection.from_docs(workspace, exclude=ROOT_EXCLUDES)
    except BlockFormatError:
        return found
    for refusal in collection.refusals():
        if refusal.code in Refusal.CROSS_PAGE:
            found.setdefault(f"{refusal.block.page}.md", []).append(refusal)
    return found


def file_report(
    path: Path,
    workspace: Path,
    cross_page: dict[str, list[Refusal]],
    menu_errors: list[str] = (),
):
    """Validate one file with the findings across pages that fall on it.

    The refusals across pages and the menu's errors are added before the
    page's bends are applied, so a bend covers them too. A menu error fails
    its file whether or not the file is in the baseline.

    Args:
        path: The file to check.
        workspace: The language repository's root.
        cross_page: The refusals from ``cross_page_refusals``.
        menu_errors: The site menu's errors on this file.

    Returns:
        The file's report.
    """
    from ol.authoring.validate import validate_file

    rel = path.resolve().relative_to(workspace.resolve()).as_posix()

    def more(rep):
        for refusal in cross_page.get(rel, []):
            rep.error(
                f"audio-examples (line {refusal.block.line}): {refusal.code}: "
                f"{refusal.detail}",
                code="OL-A2",
            )
        for msg in menu_errors:
            rep.error(msg, code="OL-I37", baseline=False)

    return validate_file(path, workspace, more=more)


FORMATS = ("text", "gcc", "json")


def diagnostic(rel: str, finding) -> dict:
    """A finding as an editor reads it: file, line, column, severity, code, message."""
    from ol.authoring.codes import strip_line

    return {
        "path": rel,
        "line": finding.line,
        "column": finding.column,
        "severity": finding.severity,
        "code": finding.code,
        "message": strip_line(finding.message),
    }


def gcc_line(item: dict) -> str:
    """A diagnostic as ``path:line:col: severity: CODE message``."""
    return (
        f"{item['path']}:{item['line']}:{item['column']}: {item['severity']}: "
        f"{item['code']} {item['message']}"
    )


def _menu_only(rel: str, errors: list[str]):
    """The findings on a menu entry that is not a page, such as a directory."""
    from ol.authoring.codes import Finding

    return [Finding("ERROR", "OL-I37", msg, 1) for msg in errors]


@one_run()
def _run_validate(
    files: list[Path],
    workspace: Path,
    baseline_path: Path,
    verbose: bool,
    menu: bool = False,
    fmt: str = "text",
) -> tuple[list[str], list[str], int]:
    """Validate files. Returns (new failures, baseline entries now passing, checked).

    With ``menu``, the site menu is checked too. A menu error, and any error a
    check reports with ``baseline=False``, fails its file whether or not the
    file is in the baseline.

    In the ``text`` format the failures are printed by file, with the bends
    listed at the end. In ``gcc`` and ``json`` every finding of every file is
    printed, one diagnostic each, for an editor or CI to read, and nothing else
    goes to standard output.
    """
    from ol.authoring.menu import check_menu
    from ol.authoring.validate import page_bends, report_status

    text = fmt == "text"
    echo = typer.echo if text else (lambda *args, **kwargs: None)
    baseline = _read_baseline(baseline_path)
    cross_page = cross_page_refusals(workspace)
    menu_errors = check_menu(workspace) if menu else {}
    new_failures: list[str] = []
    now_passing: list[str] = []
    bent: list[str] = []
    diagnostics: list[dict] = []
    for path in files:
        rel = path.resolve().relative_to(workspace.resolve()).as_posix()
        rep = file_report(path, workspace, cross_page, menu_errors.pop(rel, []))
        diagnostics.extend(diagnostic(rel, finding) for finding in rep.findings)
        bent.extend(f"{rel}, {msg}" for msg in page_bends(rep))
        status = report_status(rep)
        if rep.unbaselined or (status == "FAIL" and rel not in baseline):
            new_failures.append(rel)
            echo(f"[FAIL] {rel}")
            for lvl, msg in rep.items:
                if lvl == "ERROR" or verbose:
                    echo(f"    {lvl}: {msg}")
        elif status != "FAIL" and rel in baseline:
            now_passing.append(rel)
        elif verbose:
            echo(f"[{status}] {rel}" + ("  (baseline)" if rel in baseline else ""))
    for rel, errors in menu_errors.items():
        new_failures.append(rel)
        echo(f"[FAIL] {rel}")
        for finding in _menu_only(rel, errors):
            diagnostics.append(diagnostic(rel, finding))
            echo(f"    ERROR: {finding.text}")
    if bent:
        echo(f"\nBends ({len(bent)}), for review:")
        for line in bent:
            echo(f"    {line}")
    if fmt == "gcc":
        for item in diagnostics:
            typer.echo(gcc_line(item))
    elif fmt == "json":
        typer.echo(json.dumps(diagnostics, indent=2, ensure_ascii=False))
    return new_failures, now_passing, len(files)


def _list_codes(workspace: Path):
    """Print every check's code, severity and summary, then the writing rules."""
    from ol.authoring import codes, rules

    for code in sorted(codes.CODES, key=codes.sort_key):
        entry = codes.CODES[code]
        typer.echo(f"{code:<8} {entry.severity:<8} {entry.summary}")
    typer.echo("\nWriting rules (the severity depends on the check that cites one):")
    for rule, text in rules.known(workspace).items():
        title = re.sub(r"\*\*", "", text.split("\n", 1)[0])
        title = re.sub(rf"^{re.escape(rule)}\.\s*", "", title)
        typer.echo(f"{rule:<8} {'':<8} {title[:100]}")


@app.command()
def validate(
    files: list[Path] = typer.Argument(
        None, help="Files to check. Default: every article under <level>/."
    ),
    workspace: Path = typer.Option(Path("."), help="Language workspace root."),
    baseline: Path = typer.Option(
        None, help=f"Known-failure list. Default: <workspace>/{BASELINE_FILE}."
    ),
    write_baseline: bool = typer.Option(
        False, "--write-baseline", help="Record every current failure as the baseline."
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show every file."),
    fmt: str = typer.Option(
        "text",
        "--format",
        help="text: failures by file. gcc: every finding as "
        "'path:line:col: severity: CODE message'. json: every finding as JSON.",
    ),
    list_codes: bool = typer.Option(
        False, "--list-codes", help="List every check's code and the writing rules."
    ),
):
    """Check articles and indexes against the authoring templates.

    Without files, the site menu is checked too: the toctrees of the top-level
    index.md and of each level index. Files listed in the baseline may fail without failing the run; any other
    failure does. A baseline entry that now passes is reported so it can be
    removed, and the baseline only ever shrinks.
    """
    from ol.authoring.validate import report_status

    if list_codes:
        _list_codes(workspace)
        return
    if fmt not in FORMATS:
        raise typer.BadParameter(f"one of {', '.join(FORMATS)}", param_hint="--format")
    baseline_path = baseline or workspace / BASELINE_FILE
    targets = list(files) if files else _article_files(workspace)

    if write_baseline:
        failing = []
        with one_run():
            cross_page = cross_page_refusals(workspace)
            for path in targets:
                if report_status(file_report(path, workspace, cross_page)) == "FAIL":
                    failing.append(
                        path.resolve().relative_to(workspace.resolve()).as_posix()
                    )
        header = (
            "# Articles that failed `ol validate` when this baseline was written.\n"
            "# Remove a line once its article passes. Never add lines by hand.\n"
        )
        baseline_path.write_text(
            header + "".join(f"{f}\n" for f in sorted(failing)), encoding="utf-8"
        )
        typer.echo(
            f"Baseline written: {len(failing)} failing file(s) -> {baseline_path}"
        )
        return

    new_failures, now_passing, checked = _run_validate(
        targets, workspace, baseline_path, verbose, menu=not files, fmt=fmt
    )
    # In the gcc and json formats standard output holds the diagnostics only.
    err = fmt != "text"
    for rel in now_passing:
        typer.echo(f"PASSING, remove from baseline: {rel}", err=err)
    if new_failures:
        typer.echo(
            f"\n{len(new_failures)} file(s) fail outside the baseline ({checked} checked).",
            err=err,
        )
        raise typer.Exit(1)
    typer.echo(
        f"OK: {checked} file(s) checked, no failures outside the baseline.", err=err
    )


@app.command()
def lsp():
    """Serve the findings of ol validate to an editor, over standard input and output.

    A language server: an editor that starts it shows each finding on its line as
    a page is opened or saved, with a quick fix that writes the bend comment.
    Needs the lsp extra, open-language[lsp].
    """
    try:
        from ol.lsp import main as serve
    except ImportError as exc:
        typer.echo(
            f"ol lsp needs the lsp extra ({exc.name} is missing): install "
            "open-language[lsp]",
            err=True,
        )
        raise typer.Exit(1) from exc
    serve()


@app.command()
def templates(
    name: str = typer.Argument(None, help="Template to print. Omit to list them."),
):
    """List the authoring templates, or print one."""
    from ol.authoring.validate import TEMPLATES_DIR

    if name is None:
        for path in sorted(TEMPLATES_DIR.iterdir()):
            typer.echo(path.name)
        return
    path = TEMPLATES_DIR / name
    if not path.exists():
        typer.echo(f"No template named {name}.", err=True)
        raise typer.Exit(1)
    typer.echo(path.read_text(encoding="utf-8"), nl=False)


def _print_wanted(workspace: Path, as_json: bool = False) -> int:
    """Print every wanted page's label with the pages that link to it.

    Returns:
        How many pages are wanted.
    """
    from ol.authoring.wanted import wanted_pages

    found = wanted_pages(workspace, _article_files(workspace))
    if as_json:
        listed = [
            {"label": label, "linked_from": names} for label, names in found.items()
        ]
        typer.echo(json.dumps(listed, indent=2, ensure_ascii=False))
        return len(found)
    for page, linking in found.items():
        typer.echo(f"{page}")
        for name in linking:
            typer.echo(f"    linked from {name}")
    if not found:
        typer.echo("No wanted pages: every link in the text goes to a page.")
    return len(found)


@app.command()
def wanted(
    workspace: Path = typer.Option(Path("."), help="Language workspace root."),
    output_format: str = typer.Option(
        "text",
        "--format",
        help="text, or json: a list of objects with 'label' and 'linked_from'.",
    ),
):
    """List the pages that are linked in the text but do not exist yet.

    Each wanted page is named by the label it will have, followed by the pages
    that link to it. A wanted page fails no check: a reviewer decides whether
    it should be written. A link close to a label that exists is a broken
    link, reported by ol validate, and is not listed.
    """
    if output_format not in ("text", "json"):
        raise typer.BadParameter("--format is text or json")
    _print_wanted(workspace, as_json=output_format == "json")


@app.command()
def migrate(
    workspace: Path = typer.Option(Path("."), help="Language workspace root."),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Report what would change and write nothing."
    ),
):
    """Move every page to labels, the Related articles directive and subtitles.

    Adds a label above each page's title, turns every link to a page by its
    path into a link by its label, moves 'related:' in the front matter and
    hand-written Related articles lists into the related-articles directive,
    and turns raw HTML heading subtitles into the subtitle directive. Running
    it again changes nothing. Anything it cannot move is listed and left as
    written.
    """
    from ol.authoring.migrate import migrate as run_migration

    result = run_migration(workspace, write=not dry_run)
    verb = "would change" if dry_run else "changed"
    for docname in result.changed:
        typer.echo(f"{verb}: {docname}")
    for note in result.notes:
        typer.echo(f"CHECK: {note}")
    typer.echo(f"{len(result.changed)} page(s) {verb}, {len(result.notes)} to check.")


def _render_check(workspace: Path) -> bool:
    """Open every built page. A baseline page may scroll sideways."""
    from ol.authoring.render import (
        RenderUnavailable,
        built_pages,
        overflowing_pages,
    )

    html_root = workspace / "_build/html"
    pages = built_pages(html_root)
    try:
        overflowing = overflowing_pages(html_root, pages)
    except RenderUnavailable as exc:
        typer.echo(f"ERROR: {exc}")
        return False
    baseline = _read_baseline(workspace / BASELINE_FILE)
    failing = [page for page in overflowing if page not in baseline]
    for page in failing:
        typer.echo(f"[FAIL] {page}\n    ERROR: the page scrolls sideways")
    if not failing:
        typer.echo(f"OK: {len(pages)} page(s), none scrolls sideways.")
    return not failing


@app.command()
def check(
    workspace: Path = typer.Option(Path("."), help="Language workspace root."),
    skip_build: bool = typer.Option(
        False, "--skip-build", help="Skip the docs build and the render check."
    ),
):
    """Run every content check: validate, a strict docs build, then the render check.

    This is the same gate CI runs. Every step runs even when an earlier one
    fails, so one pass reports everything. The wanted pages are listed after
    validate, and fail nothing.
    """
    failed: list[str] = []

    typer.echo("== ol validate")
    new_failures, now_passing, checked = _run_validate(
        _article_files(workspace),
        workspace,
        workspace / BASELINE_FILE,
        False,
        menu=True,
    )
    for rel in now_passing:
        typer.echo(f"PASSING, remove from baseline: {rel}")
    if new_failures:
        failed.append("validate")
    else:
        typer.echo(f"OK: {checked} file(s), no failures outside the baseline.")

    typer.echo("\n== wanted pages (fail nothing, for review)")
    _print_wanted(workspace)

    if not skip_build:
        typer.echo("\n== sphinx-build -W")
        cmd = [
            sys.executable,
            "-m",
            "sphinx",
            "-W",
            "--keep-going",
            "-E",
            "-q",
            "-b",
            "html",
            ".",
            "_build/html",
        ]
        if subprocess.run(cmd, cwd=workspace).returncode:
            failed.append("docs build")

        typer.echo(f"\n== render check at {RENDER_WIDTH} pixels")
        if not _render_check(workspace):
            failed.append("render check")

    if failed:
        typer.echo(f"\nFAILED: {', '.join(failed)}")
        raise typer.Exit(1)
    typer.echo("\nAll checks passed.")


def _repo(repo: str | None) -> str:
    """The repository as owner/name: given, from CI, or from the origin remote."""
    if repo:
        return repo
    if found := os.environ.get("GITHUB_REPOSITORY"):
        return found
    url = subprocess.run(
        ["git", "remote", "get-url", "origin"], capture_output=True, text=True
    ).stdout.strip()
    if m := re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url):
        return m.group(1)
    raise typer.BadParameter("pass --repo owner/name")


def _decision(repo: str, number: int):
    from ol import github, review

    pr = github.pull(repo, number)
    return pr, review.decide(pr["user"]["id"], github.changed_files(repo, pr))


def tier_comment(decision) -> str:
    """The pull request comment that says, in words, what review it needs."""
    from ol.review import FULL, SMALL, TRIVIAL

    lead = {
        TRIVIAL: "**Content review: trivial.** No review is needed. The content "
        "checks still have to pass before it merges.",
        SMALL: "**Content review: small.** A review by a fast model is needed "
        "before this merges.",
        FULL: "**Content review: full.** A review by a strong model, other than "
        "the model that wrote the change, is needed before this merges.",
    }[decision.tier]
    reasons = "\n".join(f"- {reason}" for reason in decision.reasons)
    tail = (
        ""
        if decision.tier == TRIVIAL
        else "\n\nThe reviewer posts the verdict with `ol review-status`. A new "
        "push clears it, and the tier is worked out again."
    )
    return f"{lead}\n\n{reasons}{tail}"


@app.command("review-tier")
def review_tier(
    pr: int = typer.Option(..., "--pr", help="Pull request number."),
    repo: str = typer.Option(None, help="owner/name. Default: from CI or origin."),
    post: bool = typer.Option(
        False,
        "--post",
        help="Set the content-review status on the head commit and write the "
        "tier comment.",
    ),
):
    """Work out the content review a pull request needs: trivial, small or full.

    With --post, a trivial pull request gets a success status and the others a
    pending one, which only `ol review-status` clears.
    """
    from ol import github
    from ol.review import TRIVIAL

    repo = _repo(repo)
    pull, decision = _decision(repo, pr)
    typer.echo(f"{decision.tier}: {decision.description}")
    for reason in decision.reasons:
        typer.echo(f"    {reason}")
    if post:
        state = "success" if decision.tier == TRIVIAL else "pending"
        github.post_status(repo, pull["head"]["sha"], state, decision.description)
        github.upsert_tier_comment(repo, pr, tier_comment(decision))


@app.command("review-status")
def review_status(
    pr: int = typer.Option(..., "--pr", help="Pull request number."),
    verdict: str = typer.Option(..., help="pass or fail."),
    tier: str = typer.Option(..., help="The review given: small or full."),
    report: Path = typer.Option(..., help="The review report, Markdown."),
    model: str = typer.Option(..., help="The model that reviewed."),
    writer_model: str = typer.Option(
        None, help="The model that wrote the change. A full review needs another."
    ),
    sha: str = typer.Option(
        None, help="The commit reviewed. Refused when it is no longer the head."
    ),
    repo: str = typer.Option(None, help="owner/name. Default: from CI or origin."),
):
    """Post a review's verdict: the content-review status and the report.

    The status goes on the pull request's head commit, so a push after the
    review leaves the new head without one and the pull request blocks again.
    A review lower than the tier the pull request needs is refused.
    """
    from ol import github
    from ol.review import FULL, SMALL, covers

    if verdict not in ("pass", "fail"):
        raise typer.BadParameter("--verdict is pass or fail")
    if tier not in (SMALL, FULL):
        raise typer.BadParameter("--tier is small or full")
    text = report.read_text(encoding="utf-8").strip() if report.is_file() else ""
    if not text:
        raise typer.BadParameter(f"{report} is missing or empty")
    if tier == FULL and writer_model and writer_model == model:
        typer.echo(
            f"ERROR: a full review is by a model other than the writer's ({model})"
        )
        raise typer.Exit(1)
    repo = _repo(repo)
    pull, decision = _decision(repo, pr)
    head = pull["head"]["sha"]
    if sha and not head.startswith(sha):
        typer.echo(
            f"ERROR: reviewed {sha}, but the head is now {head[:12]}: review again"
        )
        raise typer.Exit(1)
    if not covers(tier, decision.tier):
        typer.echo(
            f"ERROR: this pull request needs a {decision.tier} review, not {tier}: "
            + "; ".join(decision.reasons)
        )
        raise typer.Exit(1)
    passed = verdict == "pass"
    description = (
        f"{tier.capitalize()} review {'passed' if passed else 'failed'} ({model})"
    )
    github.post_status(repo, head, "success" if passed else "failure", description)
    github.comment(
        repo,
        pr,
        f"**Content review ({tier}): {'pass' if passed else 'fail'}.** Reviewed "
        f"by {model} at commit {head[:12]}.\n\n{text}",
    )
    typer.echo(f"{description}: posted on {head[:12]}")
