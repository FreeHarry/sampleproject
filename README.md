# SampleProject

Template for Python applications: `src` layout, uv, a strict quality gate
and rules for agentic coding with Claude Code. Replace this paragraph with
what your project does.

- Single metadata source: `pyproject.toml`.
- Fully typed; gate enforces format, lint, docstrings, types and coverage.
- Runs on Windows, Linux and macOS.

## Requirements

- Python >= 3.13.4
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
uv tool install .
```

## Usage

```bash
sampleproject [-h] [--version] [-v]          # after installation
uv run sampleproject [-h] [--version] [-v]   # from a checkout
```

`-v` logs debug messages. Exit codes: 0 ok, 1 error, 2 usage.

## Project layout

| Path | Purpose |
|---|---|
| `src/sampleproject/` | Package; `ui/`, `locale/`, `resources/` |
| `tests/` | pytest tests |
| `docs/` | Project documentation |
| `dev/` | Style guide, spec, hooks |
| `dev/scripts/` | Gate, build and release notes scripts, own scripts of the project |
| `.claude/` | Claude settings and skills |
| `.github/` | Workflows for tests and GitHub releases |

## Development

```bash
git clone https://github.com/FreeHarry/sampleproject
cd sampleproject
uv sync
git config core.hooksPath dev/githooks   # run the gate before each commit
```

| Task | Command |
|---|---|
| Quality gate (format, lint, docstrings, types, tests) | `uv run dev/scripts/check.py` |
| Apply format and lint fixes | `uv run dev/scripts/check.py --fix` |
| Single test | `uv run pytest tests/test_x.py::test_y` |
| Bump version | `uv version --bump patch\|minor\|major` |
| Build all packages into `dist/` | `uv run dev/scripts/build_dist.py` |
| Build single packages | `uv run dev/scripts/build_dist.py --sdist --wheel`; `--help` lists all flags |
| Leave packages out | `uv run dev/scripts/build_dist.py --no-docs`, likewise for the others |

`build_dist.py` zips the documentation, builds sdist and wheel and, on Windows,
the app with cx_Freeze and its installer with Inno Setup. Missing parts are
skipped. Adapt only the settings at its top: documentation script, scripts to
run before freezing, data files. An app needs:

- `cx-freeze>=8.7 ; sys_platform == 'win32'` in the group `dev`.
- `[tool.cxfreeze]` in `pyproject.toml` with the executables and options.
- For the installer: `iscc` on `PATH` and a `setup.iss` that finds the version
  and the folders itself, so that it also compiles in Inno Setup:

```text
; Settings of this project
#define MyAppName "SampleProject"
#define MyAppExeName "sampleproject.exe"

; Derived from 'pyproject.toml' and the folders of 'dev/scripts/build_dist.py'
#define MyAppVersion StringChange(ReadIni(AddBackslash(SourcePath) + "pyproject.toml", "project", "version"), '"', '')
#define MyAppOutputDir AddBackslash(SourcePath) + "dist\" + LowerCase(MyAppName) + "-" + MyAppVersion
#define MyAppSourceDir MyAppOutputDir + "\win-app"
#if !FileExists(MyAppSourceDir + "\" + MyAppExeName)
  #error No app of this version, run dev/scripts/build_dist.py --win-app
#endif

[Setup]
AppName={#MyAppName}
AppVersion={#MyAppVersion}
OutputDir={#MyAppOutputDir}
OutputBaseFilename={#LowerCase(MyAppName)}-{#MyAppVersion}-win-installer
; Must be numeric, but MyAppVersion can be '2.9.0rc1': use the exe's file version
VersionInfoVersion={#GetVersionNumbersString(MyAppSourceDir + "\" + MyAppExeName)}
```

The gate requires test coverage >= 85 %. Project metadata, including the
version, lives only in `pyproject.toml`.
Versions follow the [Python version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/).
Code style: [dev/STYLE.md](dev/STYLE.md); architecture: [dev/SPEC.md](dev/SPEC.md).

## Agentic coding

[CLAUDE.md](CLAUDE.md) holds the rules, `dev/hooks/` the Claude hooks and
`.claude/skills/` the skills `align`, `handoff`, `release` and `spec`. Hooks
format and lint each edited Python file; the Stop hook runs the gate. `release`
completes the changelog from the git log; pushing its tag creates the GitHub
release with that changelog section as notes, if the tests pass.

## Continuous integration

`ci.yml` runs the gate on Windows, Linux and macOS: for pull requests, before
each release, nightly and by hand (`gh workflow run ci.yml`). A push to `main`
doesn't start it, as the commit hook has run the gate already. `nightly.yml`
tests a new commit up to three times, until it passes.

## Align an existing project

In the existing repo, tell Claude: "Clone the latest release of
https://github.com/FreeHarry/sampleproject and align to it using its
`.claude/skills/align/SKILL.md`". Afterwards `/align` reruns it against the
latest release, asking only about differences; `/align <ref>` uses another
path or URL.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) and the
[releases](https://github.com/FreeHarry/sampleproject/releases).

## Licence

[MIT](LICENSE.txt) © Harald Hanöfner
