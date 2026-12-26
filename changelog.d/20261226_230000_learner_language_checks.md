### Added

- `ol validate` warns about a track or `ol-examples` box with a sentence longer than its level allows (`OL-A25`): 13 words at A1, 16 at A2 and 20 at B1, set under `track_sentence_max_words` in `specs.yml`. B2 has no ceiling. Dialogue presenter slugs and translations are not counted. It is a warning, so no page fails on it.
- `ol validate` reports, as information, a page whose track words are less than 95% on the word list for its level, the lists below it, or the page's own stacked phrases (`OL-A26`). A language repository opts in by adding `wordlists/<level>.txt`, one word and its forms a line; without a list for the page's level nothing is reported. See "The language the learner hears" in `docs/reference/page-standard.md`.
