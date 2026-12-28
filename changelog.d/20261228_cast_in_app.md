### Changed

- The review rubric's cast check (`cast-consistent`) now compares examples with the cast profiles and relationships in the app (`/api/presenters/`), not with entries in a language repository's settings. The cast is kept in the app for every language. A `voices:` block in `open-language.yml` is no longer needed. The engine never read it, so removing it changes nothing in a build or in `ol validate`.
