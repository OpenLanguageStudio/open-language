<!-- TEMPLATE: index.md for <section>/ (a section beside the levels, declared
     under 'sections:' in open-language.yml).
     Replace {{PLACEHOLDERS}}; DELETE every template comment.
     The H1 is the section's title exactly as open-language.yml gives it.
     The opening introduces the whole section, so it may run longer than a
     category index's three sentences.
     'menu_style: group' draws the section in the sidebar as a top-level group,
     as the levels are. Without it the section is a plain collapsible entry.
     The toctree lists only the index of each group, <group>/index, and is
     hidden: the cards show it, linking the same pages in the same order.
     NO :numbered: on a toctree: the sidebar shows no section numbers.
     Nothing agent-facing, ever. -->
---
menu_style: group
html_theme.sidebar_secondary.remove:
myst:
  html_meta:
    description: "{{ONE_SENTENCE: what this section covers}}"
    keywords: "{{language}}, {{section}}, {{keywords}}"
---

({{section}}-index)=
# {{TITLE: the section's title in open-language.yml}}

{{Plain sentences: who the section is for and what its pages teach.}}

```{toctree}
:maxdepth: 1
:hidden:

{{group}}/index
{{next-group}}/index
```

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} {{Group title, as its index page's H1}}
:link: {{group}}/index
:link-type: doc

{{One sentence of 15 words or fewer.}}
:::
::::
