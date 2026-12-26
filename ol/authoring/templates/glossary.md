<!-- TEMPLATE: glossary.md at the top level (the Glossary page).
     Replace {{PLACEHOLDERS}}; DELETE every template comment.
     The H1 is exactly "Glossary"; the file name is glossary.md. The
     toctree of index.md lists it below the levels. Every term on the term
     lists has exactly one entry here: the shared list
     (ol/authoring/glossary-terms.yml) and this repository's own
     glossary-terms.yml.
     An entry is the term, its name in the language taught after " : " when the
     language needs it, then indented, one sentence of 30 words or fewer and one
     example. An article links an entry with {term}`noun`, or
     {term}`nouns <noun>` when it writes another form. -->
---
myst:
  html_meta:
    description: "The grammar terms this coursebook uses, with their {{language}} names."
    keywords: "{{language}}, grammar terms, terminology"
---

# Glossary

{{1 paragraph: where the terms are used on the pages and that each comes with its name in
{{language}}.}}

## Parts of speech

```{glossary}
{{Term}} : {{name in the language taught}}
  {{One sentence of 30 words or fewer.}} *Example: {{one example}}*
```

## {{Next group of terms, e.g. Sentence structure}}

```{glossary}
{{Term}} : {{name in the language taught}}
  {{One sentence of 30 words or fewer.}} *Example: {{one example}}*
```
