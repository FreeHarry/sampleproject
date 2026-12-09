---
name: release
description: Release a new version - bump, changelog, gate, audit, commit, tag. Use when the user asks to release, bump the version or tag.
---

# Release

Argument: `patch`, `minor` or `major`. Missing → ask.

1. Tree must be clean except for the release; otherwise stop and ask.
2. `uv version --bump <part>`; note the new version `X.Y.Z`.
3. `CHANGELOG.md`: complete `[Unreleased]` with the user-visible changes in
   `git log --oneline <last vX tag, else last "Release" commit>..`; condense
   (merge similar entries, one line each); rename `## [Unreleased]` to
   `## [X.Y.Z] - YYYY-MM-DD` (today); add a new empty `## [Unreleased]`
   above. Empty sections: delete.
4. `uv run dev/check.py` must pass.
5. `uvx pip-audit` (ask before the first run). Findings → stop and report.
6. Show the diff, wait for OK.
7. `git commit -am "Release vX.Y.Z"` and `git tag vX.Y.Z`.
8. Never push. Say: "Push with `git push && git push --tags`."
