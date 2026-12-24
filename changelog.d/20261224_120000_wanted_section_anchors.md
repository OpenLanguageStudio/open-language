### Fixed

- `ol wanted`, and the wanted pages `ol check` reports, no longer list a link to a section of another page as a wanted page. Every `(label)=` target in the tree counts as existing, the ones above a section heading as well as the one above a page's title, as the build already treats them. A missing label close to a section's label is now reported as a typo for it. A target inside a code block is not counted.
