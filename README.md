# SampleProject

SampleProject is a ...

## Changelog

## Installing

## Documentation

Project documentation belongs in `docs/`, development files in `dev/`.

## Development

### Requirements

[uv](https://docs.astral.sh/uv/); `uv sync` installs the dev tools.

```shell
uv sync
git config core.hooksPath dev/githooks   # gate before each commit
```

### Project metadata and versioning

`pyproject.toml` is the only source. Bump with
`uv version --bump patch|minor|major`.

### Quality gate

`uv run dev/check.py` runs ruff format, ruff check, codespell, ty and pytest
with coverage (≥ 85 %). `--fix` applies fixes.

### Code Styling

See [dev/STYLE.md](dev/STYLE.md). Spec: [dev/SPEC.md](dev/SPEC.md).

### Agentic coding

`CLAUDE.md` holds the rules, `dev/hooks/` the Claude hooks, and
`.claude/skills/` the skills `align`, `handoff`, `release` and `spec`. The
Stop hook runs the gate; `release` completes the changelog from the git
log.

### Align an existing project

In the existing repo, tell Claude: "Align to `<ref>` using
`<ref>/.claude/skills/align/SKILL.md`", where `<ref>` is this repo's path or
URL. Afterwards `/align <ref>` reruns it; it compares the current state and
asks only about differences.

### Build
