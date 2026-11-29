# Repository instructions

- Read `SPEC.md` and `PLAN.md` before implementing a feature; treat the specification
  as the source of truth.
- Use only the Python standard library.
- In `src/`, do not use Python's built-in `dict` or `set` containers or the built-in
  `hash()` function. Use the project's hash-table implementation instead.
- Keep hash calculation and collision handling explicit so the `/table` page can
  explain them.
- Add or update focused `unittest` cases for behavior changes, including invalid
  input and boundary conditions. Do not weaken tests to make an implementation pass.
- Run `make test` after code changes. Run `make experiment` when changing experiment
  code, and verify server routes when changing the web server.
- Keep generated experiment results in the documented CSV/SVG formats and make the
  input sequence reproducible.
