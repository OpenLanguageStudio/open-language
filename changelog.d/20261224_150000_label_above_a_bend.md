### Fixed

- A page's label is found when a bend comment, such as `<!-- OL-S1 bent: reason -->`, stands between the label and the title. Related articles (OL-L8) no longer reports such a page's label as the label of no page, and OL-L1 no longer reports the page as having no label. A comment over several lines counts as well. Text between the label and the title, on a line of its own or after a comment, still leaves the title without one.
