"""The for-readers block shows its text only in a build for a language it names."""

import subprocess
import sys

import pytest

PAGE = """# Page

- One for everyone.

:::{for-readers} es fr
- Solo para lectores en español.
:::
"""

CONF = """
project = "t"
extensions = ["myst_parser", "ol.docs.for_readers"]
myst_enable_extensions = ["colon_fence"]
"""


def build(tmp_path, *options):
    source = tmp_path / "src"
    source.mkdir(exist_ok=True)
    (source / "conf.py").write_text(CONF)
    (source / "index.md").write_text(PAGE, encoding="utf-8")
    output = tmp_path / ("out" + "".join(options).replace("=", ""))
    # The command is this interpreter's own Sphinx with fixed arguments.
    subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            "text",
            "-q",
            "-E",
            *options,
            str(source),
            str(output),
        ],
        check=True,
    )
    return (output / "index.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("code", ["es", "fr"])
def test_a_build_for_a_named_language_shows_it(tmp_path, code):
    text = build(tmp_path, "-D", f"language={code}")

    assert "Solo para lectores" in text


def test_the_english_build_leaves_it_out(tmp_path):
    text = build(tmp_path)

    assert "Solo para lectores" not in text
    assert "One for everyone" in text


def test_a_build_for_another_language_leaves_it_out(tmp_path):
    text = build(tmp_path, "-D", "language=de")

    assert "Solo para lectores" not in text
