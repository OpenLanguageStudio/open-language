### Added

- OL-W42: "matters" as a verb ("three things matter", "the word that matters", "matters most") is replaced by the reason. `ol validate` reports it as an error in English prose. The noun ("a separate matter") and the negation ("it does not matter which") pass.
- OL-W43: a sentence does not announce how many sentences, phrases, questions, steps or things something takes before naming them ("takes one calm sentence", "needs three things"). `ol validate` reports "takes", "needs" or "means" followed by such a count as an error in English prose. A description of part of a model text ("His own news takes four sentences", "The apology is one sentence") passes.
- OL-W44: `ol validate` warns when a page's first sentence has the opening many pages share, "To <do something> in <language>, …" or "<Doing something> in <language> takes …". A warning never fails a page.

Content that passed before can fail now on OL-W42 and OL-W43. The writing template and a test article no longer use "matters".
