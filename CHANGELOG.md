# Changelog

All notable changes to this repository are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow the
rules in the README's Versioning section: they cover this repository's
listing material, not the servers themselves.

## Unreleased

### Changed

- Refreshed the `server.json/` copies from the MCP Registry: Neumann to
  0.2.140 (only `version` changed) and Krobot to 2.3 (`version`, and the
  `list_resources` description, which no longer mentions Fermi). Both were
  published on 2026-12-22. The weekly registry drift check was red on both.

## 2.0.0 - 2026-12-22

### Removed

- Fermi. Kromatic no longer runs Fermi as a hosted MCP server, so it is gone
  from `gemini-extension.json`, the README, `SECURITY.md`, `server.json/`,
  `logos/`, `cline/` and `scripts/check.py`. Its MCP URL,
  `https://fermi.kromatic.com/mcp`, now redirects to
  https://kromatic.com/mcp, and its MCP Registry entry is withdrawn. This is
  a MAJOR version because a server was removed. If you installed the Gemini
  extension, update it to drop the Fermi entry.

### Added

- A `release` workflow that creates a GitHub Release for every `vX.Y.Z` tag,
  with that version's CHANGELOG section as the notes, and
  `scripts/release_notes.py`, which extracts the section. The workflow fails
  when the version has no CHANGELOG section, so a release is never created
  without notes.
- The `check` workflow also runs on merge-queue batches (`merge_group`), so
  `CI Required` reports for queued PRs once `develop` requires a merge queue.
  `scripts/check.py` checks that the trigger is present and that the workflow
  reads no pull-request-only context.
- A `promote-main` workflow (`workflow_dispatch` only) that fast-forwards
  `main` to `develop` once `CI Required` is green on the promoted commit. It is
  a byte copy of the organisation template used by
  Kromatic-Innovation/athenaeum-witness; `main`'s ruleset refuses a direct ref
  update, so promotion needs it.

### Changed

- The CI job now reports as `CI Required`, the status check name the
  organisation requires on `main`.
- Refreshed the `server.json/` copies of Neumann (0.2.135) and Fermi (1.2.31)
  from the MCP Registry, and reworded the README's Neumann free-tier and
  credit figures to match what the server now says (the limits are
  unchanged; the starting 5 credits apply to an account created with an API
  key, which has no free daily runs). The weekly registry drift check was
  red on both.
- Refreshed the `server.json/` copy of Neumann to registry version 0.2.137
  (published 2026-12-07; only `version` changed). The weekly registry drift
  check was red on it.

## 1.0.0 - 2026-11-12

### Added

- README with a quick start and one install block per server for Neumann
  (`https://neumann.kromatic.com/mcp`), Fermi
  (`https://fermi.kromatic.com/mcp`) and Krobot
  (`https://api.kromatic.com/mcp/krobot`).
- `gemini-extension.json`, which adds all three servers to Gemini CLI.
- Copies of each server's MCP Registry entry in `server.json/`, taken
  2026-11-12 (Neumann 0.2.48, Fermi 1.1.0, Krobot 2.2).
- Logos (256 and 512 px) and 400x400 Cline marketplace icons.
- `scripts/check.py` and a CI workflow that validates the manifests, and
  weekly checks the `server.json/` copies and the README's prices and
  free-tier figures against the live registry and servers.
- LICENSE (MIT, excluding the names and logos), SECURITY.md and
  CONTRIBUTING.md.
