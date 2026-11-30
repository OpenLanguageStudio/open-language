# 5. Pages are linked by label, and Related articles is the page's own section

- **Status:** Accepted. Supersedes the related links of ADR 3.

## Context

Links between pages named a path, `[the dative](/a1/grammar/cases/dativ.md)`. Moving a page broke every link to it, and the vocabulary series renames pages as packs are split and renumbered. A wanted page was named by the path it should have, so it was tied to a folder layout that may change before it is written.

ADR 3 moved related links into `related:` in the front matter and had the build draw `## Related articles` after the page. The section was then missing from the page's own contents, an author could not see in the page where it would appear, and the front matter held a second list of links in a different syntax from the body's.

## Decision

- **Labels.** Every page has a label on the line above its title, a MyST target: `(a1-grammar-cases-dativ)=`. It is the page's path when first written, with hyphens, and a page at the top of the repository adds `-page`, so a label is never also a document name. A label never changes, even when the page moves.
- **Links by label.** A link to a page names its label: `[the dative](#a1-grammar-cases-dativ)`. A link by path fails, with the label to use in the message.
- **Wanted pages by label.** A link to a label no page has yet, in the shape of a page's path, is a wanted page. It goes live once a page with that label exists, wherever the page is.
- **Related articles in the page.** `## Related articles` is the last section, written by the author, and holds only the `related-articles` directive, one label on each line. The build draws the list in its place, grouped by kind, so the page's contents name it. `related:` in the front matter is retired and fails.
- **One migration.** `ol migrate` adds the labels, converts path links, moves `related:` and hand-written lists into the directive, and turns raw HTML heading subtitles into the `subtitle` directive. A second run changes nothing.

## Consequences

- A page can move without an edit to any page that links to it.
- An author reads the label of a page from its first line, and a link's target is visible in the source without resolving a relative path.
- A language repository moves in one pull request: after it, a path link fails `ol validate`.
