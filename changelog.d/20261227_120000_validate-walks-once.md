### Fixed

- `ol validate` lists a language repository's pages once per run instead of once or more for every page it checks, and never looks inside `.git`, `.venv`, `_build` or any other folder whose name starts with `.` or `_`. On a repository of several hundred pages the run takes seconds instead of many minutes.
