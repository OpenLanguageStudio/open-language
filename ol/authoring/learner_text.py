"""The language a learner hears: how long its sentences are and which words they use.

Two checks read the sentences in the language taught that a page gives the
learner, never its English:

- **Track-line length** (``OL-A25``, a warning). Every sentence of a block that
  writes a track, and of every ``ol-examples`` box, is held to the ceiling for
  the page's level in ``track_sentence_max_words`` in ``specs.yml``. A level
  without a ceiling is not checked. A dialogue line's presenter slug and every
  translation are left out.
- **Word-list coverage** (``OL-A26``, information). When the language
  repository holds a word list for the page's level, the words of the page's
  tracks are counted against it, the lists of the levels below it and the
  words the page teaches in its stacked phrases. A share known below
  ``wordlist_min_coverage`` is reported. A repository without a list for the
  level gets no finding. The engine ships no list.

A word list is a text file, ``wordlists/<level>.txt`` in the language
repository, such as ``wordlists/a1.txt``. Each line gives a word, or a word with
its forms (``gehen, geht, ging, gegangen``): every word on the line is listed.
Blank lines and lines starting with ``#`` are skipped. Words compare in lower
case, so ``Haus`` on the list covers ``Haus`` and ``haus``. Nothing is reduced
to a dictionary form: an inflected form counts only when the list gives it.

A word is a run of letters, which may join more letters with an apostrophe or a
hyphen (``geht's``, ``E-Mail``, ``don't``). Numbers are not words here. A
sentence ends at a line break, and at ``.``, ``!``, ``?`` or ``…`` followed by a
space and a capital letter, a digit or an opening mark (``¿``, ``¡``, a quotation
mark), except after an abbreviation in ``sentence_abbreviations``. French
typography is read as written: the no-break space before ``?`` or ``!`` and
inside ``« »`` stays with its sentence (``Il dit : « Oui. » Puis il part.`` is
two sentences, the first ending at ``»``).
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ol.authoring.page import guard_abbreviations, unguard_abbreviations, word_count
from ol.authoring.specs_data import SPECS
from ol.blocks import Block, BlockReader, Box
from ol.levels import LEVELS

WORDLIST_DIR = "wordlists"
"""The directory of a language repository that holds its word lists."""


class LearnerText:
    """The sentences in the language taught a page gives the learner, and their checks.

    The prose checks split sentences with ``ol.authoring.page.sentences``; these
    sentences also end before ``¿`` and ``¡``, at a German closing quote and at a
    French ``»`` after its no-break space.
    """

    WORD: re.Pattern = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
    """A word: letters, perhaps joined to more letters by an apostrophe or hyphen."""
    BREAK: re.Pattern = re.compile(r"(?<=[.!?…])(?:[\u00a0\u202f]?[\"'”’“»)\]])*\s+")
    """Where a sentence may end: closing punctuation, then a space.

    A French closing guillemet follows a no-break space (``« Oui. »``)."""
    OPENING: str = "\"'“„«¿¡([\u00a0\u202f"
    """Marks that may stand before the first letter of a sentence, and the
    no-break spaces French sets after ``«``."""
    STACK: re.Pattern = re.compile(r"\{stack\}`([^`]*)`")
    """A stacked phrase: the phrase taught, then ``|`` and its translation."""

    @classmethod
    def sentences(cls, text: str) -> list[str]:
        """Split text in the language taught into sentences.

        Args:
            text: One example, or one line of a box, as the learner hears it.

        Returns:
            The sentences, each with at least one word.
        """
        guarded = guard_abbreviations(text)
        found, start = [], 0
        for m in cls.BREAK.finditer(guarded):
            following = guarded[m.end() :].lstrip(cls.OPENING)[:1]
            if following.isupper() or following.isdigit():
                found.append(guarded[start : m.end()])
                start = m.end()
        found.append(guarded[start:])
        # Runs of ordinary spacing become one space; a no-break space stays.
        restored = (
            re.sub(r"[ \t\r\n]+", " ", unguard_abbreviations(part)).strip(" \t\r\n")
            for part in found
        )
        return [part for part in restored if word_count(part)]

    @classmethod
    def words(cls, text: str) -> list[str]:
        """The words of a text, in lower case, in the order it gives them."""
        text = unicodedata.normalize("NFC", text).replace("’", "'")
        return [word.casefold() for word in cls.WORD.findall(text)]

    @classmethod
    def track_sentences(cls, block: Block) -> list[str]:
        """The sentences a block's track says, or none when the block writes no track.

        A line break ends a sentence, so the subject line and the greeting of a
        letter are each a sentence of their own.

        Args:
            block: The audio-examples block.

        Returns:
            The sentences, in order.
        """
        if not block.writes:
            return []
        return [
            sentence
            for example in block.examples
            for line in example.sentence.splitlines()
            for sentence in cls.sentences(BlockReader.sentence_key(line))
        ]

    @classmethod
    def box_sentences(cls, lines: Sequence[str]) -> list[str]:
        """The sentences of an ``ol-examples`` box, without slugs, roles or translation.

        Args:
            lines: The lines between the box's fences.

        Returns:
            The sentences, in order.
        """
        options, start = BlockReader().options(lines)
        dialogue = Box.read(options, lines[start:]).mode == "dialogue"
        found = []
        for raw in lines[start:]:
            line = raw.strip()
            if not line or line.startswith(":"):
                continue
            named = BlockReader.NAMED_LINE.fullmatch(line) if dialogue else None
            said = named.group(2) if named and named.group(2) else line
            found += cls.sentences(BlockReader.spoken(said))
        return found

    @classmethod
    def taught_words(cls, body: str) -> set[str]:
        """The words of every phrase the page writes with the ``stack`` role.

        Args:
            body: The page's Markdown.

        Returns:
            The words on the phrase's side of each stacked pair.
        """
        found: set[str] = set()
        for m in cls.STACK.finditer(body):
            phrase = re.split(r"\s+\\?\|\s+", m[1], maxsplit=1)[0]
            found.update(cls.words(phrase))
        return found

    @staticmethod
    def opening(sentence: str, words: int = 6) -> str:
        """The start of a sentence, for a message.

        Args:
            sentence: The sentence.
            words: How many of its words to show.

        Returns:
            Its first words, with `` ...`` when some are left out.
        """
        parts = sentence.split()
        return " ".join(parts[:words]) + (" ..." if len(parts) > words else "")

    @classmethod
    def check_line_length(
        cls,
        rep,
        level: str | None,
        blocks: Iterable[Block],
        boxes: Iterable[tuple[int, Sequence[str]]],
    ):
        """Warn about each track and box with a sentence over the level's ceiling.

        Args:
            rep: The page's report.
            level: The page's level, from its path.
            blocks: The page's audio-examples blocks.
            boxes: Each ``ol-examples`` box, as its first line and the lines inside it.
        """
        ceiling = (SPECS["common"]["track_sentence_max_words"] or {}).get(level or "")
        if not ceiling:
            return
        held = [
            (f"audio-examples (line {block.line})", cls.track_sentences(block))
            for block in blocks
        ]
        held += [
            (f"examples block (line {line})", cls.box_sentences(lines))
            for line, lines in boxes
        ]
        for where, sentences in held:
            over = [(n, s) for s in sentences if (n := word_count(s)) > ceiling]
            if not over:
                continue
            longest, sentence = max(over, key=lambda item: item[0])
            many = f"{len(over)} sentences" if len(over) > 1 else "a sentence"
            rep.warn(
                f"{where}: {many} over {ceiling} words, the {level.upper()} "
                "ceiling for a line the learner hears "
                f"(longest {longest}: '{cls.opening(sentence)}'): "
                "split it or say it more simply",
                code="OL-A25",
            )

    @classmethod
    def check_coverage(cls, rep, level: str | None, blocks: Iterable[Block], body: str):
        """Report a page whose tracks use too many words off the level's word list.

        Args:
            rep: The page's report.
            level: The page's level, from its path.
            blocks: The page's audio-examples blocks.
            body: The page's Markdown, for the words it teaches.
        """
        listed = WordList.load(rep.workspace, level)
        if listed is None:
            return
        words = [
            word
            for block in blocks
            for sentence in cls.track_sentences(block)
            for word in cls.words(sentence)
        ]
        if not words:
            return
        known = listed.words | cls.taught_words(body)
        unknown = Counter(word for word in words if word not in known)
        share = 100 * (len(words) - sum(unknown.values())) / len(words)
        minimum = SPECS["common"]["wordlist_min_coverage"]
        if share >= minimum:
            return
        shown = ", ".join(word for word, _ in unknown.most_common(5))
        more = f" and {len(unknown) - 5} more" if len(unknown) > 5 else ""
        rep.info(
            f"{int(share)}% of the words in the page's tracks are on the "
            f"{level.upper()} word list or taught on the page (aim for {minimum}% or "
            f"more): {sum(unknown.values())} of {len(words)} are not, such as "
            f"{shown}{more}",
            code="OL-A26",
        )


@dataclass(frozen=True)
class WordList:
    """The words a language repository lists for one level and those below it.

    Attributes:
        level: The level the list is for.
        words: Every word listed for the level or a level below it.
    """

    level: str
    words: frozenset[str]

    @classmethod
    def path(cls, workspace: Path, level: str) -> Path:
        """Where a repository keeps its list for ``level``."""
        return workspace / WORDLIST_DIR / f"{level}.txt"

    @classmethod
    def load(cls, workspace: Path | None, level: str | None) -> WordList | None:
        """The list for ``level`` with the lists below it, or None without one.

        Args:
            workspace: The language repository's root.
            level: The page's level.

        Returns:
            The words, or None when the repository has no list for the level.
        """
        if workspace is None or level not in LEVELS:
            return None
        if not cls.path(workspace, level).is_file():
            return None
        words: set[str] = set()
        for below in LEVELS[: LEVELS.index(level) + 1]:
            path = cls.path(workspace, below)
            if path.is_file():
                words |= cls.read(path, path.stat().st_mtime_ns)
        return cls(level, frozenset(words))

    @staticmethod
    @lru_cache(maxsize=32)
    def read(path: Path, stamp: int) -> frozenset[str]:
        """The words in one list file, read again when its modification time changes.

        Args:
            path: The list file.
            stamp: Its modification time, so a changed file is read again.

        Returns:
            Every word on a line that is not blank or a comment.
        """
        words: set[str] = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                words.update(LearnerText.words(line))
        return frozenset(words)
