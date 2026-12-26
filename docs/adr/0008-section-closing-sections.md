# 8. A section declares the sections its pages close with

- **Status:** Accepted, 2026-12-26.

## Context

ADR 7 made the catalogue questions under a citizenship test page a bend: each page bends `OL-S41` above its `## Questions` heading. Every page of the section has the heading, so every page carried the same bend, and the bend list stopped showing the pages that are real exceptions. The pages also teach the facts behind the catalogue rather than a skill of a level, so each one raised `OL-F16` for having no `skills:`.

## Decision

A section declared in `open-language.yml` may name the sections its pages close with:

```yaml
sections:
  citizenship:
    title: Citizenship test
    closing_sections: [Questions]
```

A word pack of the section may hold each of these headings once, after `## The words` and before Related articles, in the order given. A heading the section does not declare is still an `OL-S41` error. Nothing about the citizenship test is written into the engine: another section declares its own headings the same way.

A page of a section needs no `skills:`. The skills on a level page describe that level, and a section stands beside the levels. A section page that names skills has them checked as on a B1 page, as before.

## Consequences

- A citizenship test page with `## Questions` passes without a bend once the section declares `closing_sections: [Questions]`. The bend comments can then be removed.
- A section page without `skills:` raises nothing.
- A repository whose sections declare no closing sections is checked exactly as before. Nothing that passed under 0.42.0 fails.
