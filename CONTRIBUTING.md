# Contributing

Issues and pull requests are welcome: bug reports, reproduction problems on other hardware, fixes to
the analysis code and corrections to the documentation.

## Set up

```bash
uv sync --locked --group dev
uv run --locked ruff check .
uv run --locked pytest -q
```

CI runs the same lint and tests on every push and pull request.

## Before opening a pull request

- **Run the checks above.** Add a test in `tests/` for a change to `src/vlm_probe/`.
- **Rerun the paper stage if you touch the analysis, a protocol file or a committed result.**
  `bash scripts/run_all.sh paper` recomputes every number, table and figure of the E1 paper from the
  released runs on a CPU (about 8 minutes) and must end with all files the same. A difference is
  either a bug or an intended change; for an intended change, commit the regenerated files and say
  why in the pull request.
- **Keep the released results reproducible.** The files under `protocol/` are pinned: released runs
  record their SHA-256. Record any change in [`protocol/CHANGELOG.md`](protocol/CHANGELOG.md). A
  text-only edit to `class_map.csv` also needs an entry in `class_map_revisions` of `protocol.json`
  ([details](protocol/README.md#hashes-and-revisions-of-the-class-map)); a change to a decision
  column (`topic`, `class_id`, `en`, `vi`, `keep`) is a new protocol version and needs new runs.
- **Results.** A new analysis goes in its own `reports/<YYYY-MM-DD>__<tag>__<description>/` folder
  ([conventions](reports/README.md)). Commit tables (CSV, JSON) and small figures; keep images,
  embeddings, weights and caches out of git and link to where they are stored.
- **Do not download data in tests.** Tests run offline on the fixtures in `tests/`.
- **No private data.** Leave out tokens, e-mail addresses and absolute paths of your machine.

## Style

- English for code, comments, documents and reports. Vietnamese stays only where it is data: the `vi`
  class names and the Vietnamese prompt templates.
- Python 3.11–3.12, formatted and linted with `ruff` (settings in `pyproject.toml`).
- Report numbers with their confidence intervals and the variant (`all` or a filtered one) they
  come from; write exploratory results as exploratory.
- Commit messages: a short imperative subject line, then what changed and why.

## Licence

By contributing you agree that your contribution is released under the [MIT licence](LICENSE) of
this repository. Dollar Street images, and the embeddings and figures derived from them, keep the
dataset's licence (see the Licence section of the [README](README.md#licence)).
