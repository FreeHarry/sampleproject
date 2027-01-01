# Changelog

All notable changes to this project will be documented in this file.

## [0.6.3] - 2027-01-01

### Changed
- Style guide: all public constants that callers use need a `#:` comment.

## [0.6.2] - 2027-01-01

### Added
- Style guide: `#:` comments for public constants, read by Sphinx autodoc.

## [0.6.1] - 2026-12-31

### Removed
- `align`: rule for moving the scripts from `dev/` to `dev/scripts/`.

## [0.6.0] - 2026-12-31

### Added
- CI on Windows, Linux and macOS: nightly, by hand and before each release.

### Changed
- Scripts moved from `dev/` to `dev/scripts/`; `align` moves them too.
- `align` keeps the target's build command and additional tables.

## [0.5.1] - 2026-12-29

### Fixed
- Edit hook reports unused imports instead of removing them.
- Post-releases like `1.0.post1` no longer count as pre-releases.

## [0.5.0] - 2026-12-29

### Added
- `align`, `handoff` and `release` show their options in the `/` menu.

### Changed
- Build backend is `uv_build`; packages never contain `.env` or `*.pem` files.
- Edit hook skips files outside the project.

### Removed
- `setup.py`, `MANIFEST.in`; build, cx-freeze, pip, setuptools, wheel (dev).
- `sys.path` change in `__main__.py`; start with `uv run sampleproject`.

## [0.4.1] - 2026-12-28

### Changed
- Release workflow uses uv; `release` reminds to approve an upload to PyPI.
- `align` offers the files for GitHub releases as an optional choice.
- Style guide: separate purposes for class and `__init__` docstrings.
- Rules, `release` and `align` no longer keep an empty `[Unreleased]` section.

## [0.4.0] - 2026-12-22

### Added
- Pushing a version tag creates a GitHub release with its changelog section.

### Changed
- `align` without argument uses the latest GitHub release as reference.

## [0.3.0] - 2026-12-22

### Added
- Gate and edit hook check docstrings with docinspector.

### Changed
- Gate checks naming, blind excepts, more docstring rules and generic types.
- Style guide: only docstring rules that no tool checks; wx rule relaxed.

### Removed
- codespell from the gate; spelling and grammar are checked by hand.

### Fixed
- Source package excludes `dev/`, `CLAUDE.md` and `TODO.md`.
- Licence file is recognisable as MIT.

## [0.2.1] - 2026-12-19

### Added
- Gate checks spelling, docstrings, type hints and pathlib; ty on all platforms.
- README: usage, project layout and a table of development tasks.

### Changed
- Dependencies upgraded; all have minimum versions.
- `align` audits all code on every run, `src/` and `tests/` included.
- Style guide: British English, Sphinx fields, wx imports only in `ui/`.

## [0.2.0] - 2026-12-12

### Added
- uv support with `uv.lock`; `uv sync` installs ruff and ty.
- Quality gate (ruff, ty, pytest, coverage ≥ 85 %) and pre-commit hook.
- Claude hooks and skills (`align`, `handoff`, `release`, `spec`); release
  supports pre-releases and annotated tags.
- Style guide, spec skeleton and project rules for agentic coding.

### Changed
- Development files moved to `dev/`; `doc/` renamed to `docs/`.
- Stricter ruff rules; text I/O always passes `encoding=`.

### Removed
- ablib and pywin32 dependencies; per-file copyright headers.

### Security
- Internal data anonymized; `.env` and `*.pem` files ignored by git.

## [0.1.0] - 2018-12-19
Initial release.

---
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow the
[Python version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/).
