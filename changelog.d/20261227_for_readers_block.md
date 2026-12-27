### Added

- `for-readers`, a block for text written for readers of one reading language, such as a note that German *sein* is both Spanish *ser* and *estar*. A build with `-D language=<code>` for a language the block names shows its content in its place; every other build, the English one included, leaves it out. `ol validate` accepts it on every page. A language repository loads it with `"ol.docs.for_readers"` in its `extensions`. See "For readers of one language" in `docs/reference/components.md`.
