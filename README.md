# SampleProject

SampleProject is a ...

## Changelog

## Installing

## Documentation

Project documentation belongs in `docs/`, development files in `dev/`.

## Development

### Requirements

[uv](https://docs.astral.sh/uv/), plus `ruff` and `ty` on the `PATH`.

```shell
uv sync
git config core.hooksPath dev/githooks   # gate before each commit
```

### Project metadata and versioning

`pyproject.toml` is the only source. Bump with
`uv version --bump patch|minor|major`.

### Quality gate

`uv run dev/check.py` runs ruff format, ruff check, ty and pytest with
coverage (≥ 85 %). `--fix` applies fixes.

### Code Styling

See [dev/STYLE.md](dev/STYLE.md). Spec: [dev/SPEC.md](dev/SPEC.md).

### Agentic coding

`CLAUDE.md` holds the rules, `dev/hooks/` the Claude hooks, and
`.claude/skills/` the skills `handoff`, `release` and `spec`.

### Build
