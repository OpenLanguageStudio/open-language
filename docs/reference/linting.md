# Linting: codes, bends and editors

`ol validate` works like a code linter. Every check has a code, every finding marks a line,
a page can bend one finding with a comment on the line above it, and an editor can show the
findings where they are.

## Codes

Every finding starts with its code:

```text
OL-S1: title 'Verbs with sein: 11 to 20' is 6 words (maximum 5)
OL-W26: em dash on line 14: never use em dashes; restructure the sentence
```

A check that enforces a [writing rule](writing-rules.md) is cited by the rule's ID, `OL-W26`
or a language's own, such as `DE-W1`. Every other check has its own code, in one of these
families:

| Family | What it checks |
|---|---|
| `OL-A` | Audio tracks: the `audio-examples` blocks and where they stand |
| `OL-B` | The bend comments themselves |
| `OL-C` | Components: directives, roles, notices, tabs, cards and examples boxes |
| `OL-F` | Front matter |
| `OL-G` | The Glossary page and its entries |
| `OL-I` | Index pages: category and level indexes, the Introduction and the site menu |
| `OL-L` | Links, labels and Related articles |
| `OL-S` | Article structure: titles, headings, sections, tables and page hygiene |

A finding is an error, a warning or information. Only an error fails a page. A warning marks
something a reviewer should look at, such as a track sentence longer than its level allows
(`OL-A25`). Information is a measurement for the reviewer, such as the share of a page's
track words on the level's word list (`OL-A26`). Warnings and information show in the `gcc`
and `json` formats and in an editor, and in the default format on a page that fails, with
`--verbose`. Either can be bent like an error.

`ol validate --list-codes` lists every code with its severity and what it holds a page to,
then the writing rules. The codes are defined in `ol/authoring/codes.yml`. A code is never
reused for another check.

Three checks, in `ol/authoring/on_page.py`, run on every page, front pages and indexes
included, and hold it to what its front matter and boxes promise: `check_description` (the
description fits, OL-F5, and `property=og:description` repeats it, OL-F23), `check_keywords`
(every keyword is on the page, OL-W29) and `check_box_lines` (every examples box sentence is
a track line on the page said by the box's presenter, OL-W21, a warning).
`heard` is how they compare text: roles keep their words, and case, punctuation and spacing
are dropped. `box_lines` reads each box sentence with who says it, and `html_meta` and
`keywords` read the front matter.

## The line a finding marks

A finding marks the line it is about: a title finding marks the H1, a block finding the
block's first line, a front matter finding the key it names. A finding about the whole page,
such as a missing section or too many notices, marks line 1.

## Bending a check

A page may depart from a check where the check would harm it. The departure is marked with a
bend comment naming the code and the reason:

```markdown
(a1-vocabulary-verbs-with-sein-2)=
<!-- OL-S1 bent: the series names its packs by rank, and the rank needs the sixth word -->
# Verbs with *sein*: 11 to 20
```

Where the comment stands decides what it covers:

- **On a line of its own, directly above a line of text**, it covers that line only. Here it
  bends the title's word count, and the same check on any other line still fails. Bends
  stacked on consecutive lines all cover the line below them.
- **Anywhere else**, beside text or followed by a blank line, it covers the whole page. Put
  a page bend at the end of the page, after a blank line. A finding that marks line 1 or a line
  of the front matter can only be bent this way.

A bend of a global writing rule also bends the language rules that narrow it.

Every bend is held to account:

- The reason is required. A bend without one is an error (`OL-B2`).
- A bend of a code that `ol validate --list-codes` does not list is an error (`OL-B1`).
- Every bend is listed in the output (`OL-B3`), and `ol validate` ends with a list of all the
  bends it found, for review.
- A bend that covers no finding is stale and is warned about (`OL-B4`): remove it, or move it
  to the line directly above the line it bends.
- The build removes the comments, so no reader sees them.

A bend never changes a check or its limit. The limits stay in `ol/authoring/specs.yml` and
apply to every other page. The pull request that adds a bend says why.

## Which pages are read

Without files named, `ol validate` checks the standard top-level pages (`index.md`,
`how_to_use.md`, `glossary.md`, `contributing.md`), every Markdown file under the level
folders such as `a1/`, and every one under the sections `open-language.yml` declares.

The checks that look across pages, such as a label used twice or a link to a page that does
not exist, read every page of the repository: every Markdown file except `README.md` and
`AGENTS.md` at the top, and except anything in a folder, or with a name, that starts with `.`
or `_`, such as `.venv`, `_build` or `_drafts`. `ol.workspace.markdown_files()` lists those
files.

`ol validate` reads the repository once and keeps what it read until the run ends, because
pages do not change while it runs. The language server reads it again for each check, so it
sees a page as soon as the page is saved. Code that checks many pages in one go does the same
by checking them inside `ol.workspace.one_run()`, used as a `with` block or as a decorator.

## Output for editors and CI

`ol validate --format gcc` prints every finding of every page checked, one a line, in the
format compilers use:

```text
a1/vocabulary/verbs-with-sein-2.md:12:1: error: OL-S1 title 'Verbs with sein: 11 to 20' is 6 words (maximum 5)
```

The severity is `error`, `warning` or `info`. `ol validate --format json` prints the same
findings as a JSON list of objects with `path`, `line`, `column`, `severity`, `code` and
`message`. In both formats the summary goes to standard error, so standard output holds the
findings only, and the exit code is the same as in the default format: 1 when a page fails
outside the baseline.

### VS Code: a task with a problem matcher

Save this as `.vscode/tasks.json` in the language repository. Run **ol validate** from
**Terminal > Run Task** (it is the default test task), and every finding appears in the
Problems panel and as a squiggle on its line. **ol validate: this page** checks the open page
only, and is quicker.

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "ol validate",
      "type": "shell",
      "command": "uv run ol validate --format gcc",
      "group": { "kind": "test", "isDefault": true },
      "presentation": { "reveal": "silent", "clear": true },
      "problemMatcher": {
        "owner": "ol",
        "source": "ol",
        "fileLocation": ["relative", "${workspaceFolder}"],
        "pattern": {
          "regexp": "^(.+?):(\\d+):(\\d+): (error|warning|info): ([A-Z]{2,}-[A-Z]+\\d+) (.*)$",
          "file": 1,
          "line": 2,
          "column": 3,
          "severity": 4,
          "code": 5,
          "message": 6
        }
      }
    },
    {
      "label": "ol validate: this page",
      "type": "shell",
      "command": "uv run ol validate --format gcc ${relativeFile}",
      "presentation": { "reveal": "silent", "clear": true },
      "problemMatcher": {
        "owner": "ol",
        "source": "ol",
        "fileLocation": ["relative", "${workspaceFolder}"],
        "pattern": {
          "regexp": "^(.+?):(\\d+):(\\d+): (error|warning|info): ([A-Z]{2,}-[A-Z]+\\d+) (.*)$",
          "file": 1,
          "line": 2,
          "column": 3,
          "severity": 4,
          "code": 5,
          "message": 6
        }
      }
    }
  ]
}
```

### The language server

`ol lsp` is a language server. It checks a page when it is opened and each time it is saved,
and publishes every finding on its line with its code. On a finding it offers two quick fixes:
**Bend OL-S1 on this line**, which writes `<!-- OL-S1 bent:  -->` on the line above, and
**Bend OL-S1 on the whole page**, which writes it at the end of the page. Write the reason
in: until it has one the bend is an error.

The findings that need every page of the repository, a track written twice and the site menu,
are left to `ol validate`.

It needs the `lsp` extra, so the language repository depends on `open-language[lsp]`. An
editor starts it as `uv run ol lsp` in the repository, for Markdown files. For example, in
Neovim 0.11 or later:

```lua
vim.lsp.config("ol", {
  cmd = { "uv", "run", "ol", "lsp" },
  filetypes = { "markdown" },
  root_markers = { "open-language.yml" },
})
vim.lsp.enable("ol")
```

and in Helix, in `languages.toml`:

```toml
[language-server.ol]
command = "uv"
args = ["run", "ol", "lsp"]

[[language]]
name = "markdown"
language-servers = ["ol"]
```

VS Code starts a language server only through an extension, so in VS Code use the task above,
or a generic language client extension pointed at `uv run ol lsp`.
