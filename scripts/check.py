#!/usr/bin/env python3
"""Consistency checks for the kromatic-mcp listing repository.

Offline (default):
  - every JSON file parses;
  - gemini-extension.json has a name, a semver version and one httpUrl per
    server;
  - each server.json/<server>.json has a matching name and a streamable-http
    remote whose URL equals the gemini-extension.json URL;
  - the README mentions every MCP URL;
  - the CHANGELOG has an entry for the manifest's version, and
    scripts/release_notes.py extracts a non-empty section for it (and refuses
    a missing or empty section), as the release workflow needs;
  - every icon is a PNG of the documented size;
  - .github/workflows/check.yml, which produces the required `CI Required`
    check, also runs on merge-queue batches (`merge_group`, type
    `checks_requested`), has no trigger-level path filter, and reads no
    pull-request-only context, so the check reports on every queued batch.

With --live, also compares each server.json/<server>.json with the MCP
Registry's latest entry (ignoring fields the README says were dropped), and
checks that every price and free-tier figure quoted in the README still
appears in the instructions each server sends when a client connects.

Exit status 0 when every check passes, 1 otherwise.
"""

from __future__ import annotations

import json
import re
import struct
import sys
import urllib.request
from pathlib import Path

import release_notes

ROOT = Path(__file__).resolve().parent.parent
SERVERS = ("neumann", "fermi", "krobot")
REGISTRY = "https://registry.modelcontextprotocol.io/v0/servers/{name}/versions/latest"
# Fields deliberately left out of a copy (see server.json/README.md).
DROPPED = {"fermi": {"repository"}}

# Each README pricing claim, paired with the wording the server itself uses
# in its MCP `initialize` instructions. Both sides are compared with
# whitespace collapsed.
PRICE_FACTS = {
    "neumann": [
        ("3 free runs per UTC day, each model up to 1,000 trials and 20 nodes",
         "3 free runs per UTC day, each model up to 1,000 trials and 20 nodes"),
        ("10 free runs per UTC day of your own",
         "10 free runs per UTC day of your own"),
        ("at most 10,000 trials, and at most 50 nodes",
         "at most 10,000 trials, and at most 50 nodes"),
        ("a run costs 1 credit (small) or 5 (large), currently $0.50 per credit",
         "a run costs 1 credit (small) or 5 (large), currently $0.50 per credit"),
        ("starts with 5 free credits, but it has no free daily runs",
         "starts with 5 free credits, but it has no free daily runs"),
    ],
    "fermi": [
        ("3 free tier-1 estimates per UTC day", "3 free tier-1 estimates per UTC day"),
        ("tier 1, 2 and 3 estimates cost 1, 3 and 10 credits at $0.50 per credit",
         "tier 1/2/3 costs 1/3/10 credits at $0.50 per credit"),
        ("a new account starts with 3 credits", "a new account starts with 3 credits"),
    ],
    "krobot": [
        ("browsing, searching and reading need no sign-in",
         "browsing, searching and reading need no sign-in"),
        ("No Krobot tool charges money", "no tool charges money"),
    ],
}

failures: list[str] = []


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def server_instructions(url: str) -> str:
    """Return the `instructions` string from an MCP initialize call."""
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "kromatic-mcp-check", "version": "1"}},
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8")
    for line in text.splitlines():
        if line.startswith("data:"):
            text = line[5:]
    return json.loads(text)["result"].get("instructions", "")


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL {msg}")


def ok(msg: str) -> None:
    print(f"ok   {msg}")


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)} does not parse: {exc}")
        return None


def png_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()[:24]
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


# Context a merge_group event does not carry. A step that needs one of these
# must be guarded with `github.event_name != 'merge_group'`.
PR_ONLY_CONTEXT = ("github.head_ref", "github.base_ref", "github.event.pull_request",
                   "github.event.number")


def check_ci_workflow(text: str) -> list[str]:
    """Return the problems that would stop `CI Required` reporting in a merge queue."""
    problems = []
    on_block = re.search(r"^on:\n((?:[ #].*\n|\n)*)", text, re.M)
    on_text = on_block.group(1) if on_block else ""
    trigger = re.search(r"^  merge_group:\n((?:    .*\n)*)", on_text, re.M)
    if not trigger:
        problems.append("has no merge_group trigger")
    elif not re.search(r"types:\s*\[\s*checks_requested\s*\]", trigger.group(1)):
        problems.append("merge_group trigger does not declare types: [checks_requested]")
    if re.search(r"^\s+paths(-ignore)?:", on_text, re.M):
        problems.append("on: block has a paths filter, so CI Required would not always report")
    if not re.search(r"^\s+name: CI Required\s*$", text, re.M):
        problems.append("has no job named CI Required")
    for ref in PR_ONLY_CONTEXT:
        if ref in text and "github.event_name != 'merge_group'" not in text:
            problems.append(f"reads {ref} with no merge_group guard")
    if re.search(r"^\s+group:.*(head_ref|pull_request\.number|event\.number)", text, re.M):
        problems.append("concurrency group is keyed on PR-only context")
    return problems


def main(argv: list[str]) -> int:
    live = "--live" in argv

    ext = load(ROOT / "gemini-extension.json")
    if ext is not None:
        if not ext.get("name"):
            fail("gemini-extension.json has no name")
        version = ext.get("version", "")
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            fail(f"gemini-extension.json version {version!r} is not X.Y.Z")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        if not re.search(rf"^## \[?{re.escape(version)}\]?( |$)", changelog, re.M):
            fail(f"CHANGELOG.md has no entry for {version}")
        else:
            ok(f"CHANGELOG.md has an entry for {version}")
        try:
            release_notes.section(changelog, f"v{version}")
            ok(f"release notes extract for v{version}")
        except release_notes.NoSection as exc:
            fail(f"release notes for v{version}: {exc}")
        refused = len(failures)
        for sample, what in (("## 9.9.9\n\n- x\n", "a missing section"),
                             ("## 9.9.8\n\n## 9.9.7\n- x\n", "an empty section")):
            try:
                release_notes.section(sample, "9.9.8")
                fail(f"release_notes.py accepted {what}")
            except release_notes.NoSection:
                pass
        if len(failures) == refused:
            ok("release_notes.py refuses missing and empty sections")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    servers = (ext or {}).get("mcpServers", {})

    for server in SERVERS:
        before = len(failures)
        url = servers.get(server, {}).get("httpUrl")
        if not url:
            fail(f"gemini-extension.json has no httpUrl for {server}")
            continue
        manifest = load(ROOT / "server.json" / f"{server}.json")
        if manifest is None:
            continue
        expected_name = manifest.get("name", "")
        if not (expected_name.startswith("io.github.") and expected_name.endswith(f"/{server}")):
            fail(f"server.json/{server}.json name is {expected_name!r}")
            continue
        remotes = [r.get("url") for r in manifest.get("remotes", [])
                   if r.get("type") == "streamable-http"]
        if url not in remotes:
            fail(f"{server}: gemini-extension.json URL {url} not in server.json remotes {remotes}")
        if url not in readme:
            fail(f"{server}: README.md does not mention {url}")
        if len(failures) == before:
            ok(f"{server}: {url} agrees across manifests and README")

        if live:
            reg_url = REGISTRY.format(name=expected_name.replace("/", "%2F"))
            try:
                with urllib.request.urlopen(reg_url, timeout=30) as resp:
                    entry = json.load(resp)["server"]
            except Exception as exc:  # network errors are reported, not hidden
                fail(f"{server}: could not read the registry entry: {exc}")
                continue
            for field in DROPPED.get(server, ()):
                entry.pop(field, None)
            if entry != manifest:
                fail(f"{server}: server.json/{server}.json differs from the registry "
                     f"(registry version {entry.get('version')}, copy {manifest.get('version')})")
            else:
                ok(f"{server}: copy matches registry version {entry.get('version')}")

            try:
                instructions = squash(server_instructions(url))
            except Exception as exc:
                fail(f"{server}: could not read its MCP instructions: {exc}")
                continue
            stale = [readme_phrase for readme_phrase, source in PRICE_FACTS[server]
                     if squash(source) not in instructions]
            missing = [readme_phrase for readme_phrase, _ in PRICE_FACTS[server]
                       if squash(readme_phrase) not in squash(readme)]
            for phrase in stale:
                fail(f"{server}: the server no longer says what README claims: {phrase!r}")
            for phrase in missing:
                fail(f"{server}: README no longer contains the checked claim {phrase!r}")
            if not stale and not missing:
                ok(f"{server}: README price and free-tier figures match the live server")

    for folder, size in (("logos", None), ("cline", (400, 400))):
        for server in SERVERS:
            names = [f"{server}-400.png"] if folder == "cline" else [f"{server}-256.png", f"{server}-512.png"]
            for name in names:
                path = ROOT / folder / name
                want = size or (int(name.rsplit("-", 1)[1][:-4]),) * 2
                got = png_size(path) if path.exists() else None
                if got != want:
                    fail(f"{folder}/{name} is {got}, expected a {want[0]}x{want[1]} PNG")
    ok("icon sizes checked")

    workflow = ROOT / ".github" / "workflows" / "check.yml"
    problems = check_ci_workflow(workflow.read_text(encoding="utf-8"))
    for problem in problems:
        fail(f".github/workflows/check.yml {problem}")
    refused = len(failures)
    bad_samples = (
        ("on:\n  pull_request:\njobs:\n  c:\n    name: CI Required\n", "no merge_group trigger"),
        ("on:\n  merge_group:\njobs:\n  c:\n    name: CI Required\n", "no checks_requested type"),
        ("on:\n  merge_group:\n    types: [checks_requested]\n  pull_request:\n    paths: [x]\n"
         "jobs:\n  c:\n    name: CI Required\n", "a paths filter"),
        ("on:\n  merge_group:\n    types: [checks_requested]\njobs:\n  c:\n    name: CI Required\n"
         "    steps:\n      - run: echo ${{ github.head_ref }}\n", "unguarded PR-only context"),
    )
    for sample, what in bad_samples:
        if not check_ci_workflow(sample):
            fail(f"check_ci_workflow accepted {what}")
    if not problems and len(failures) == refused:
        ok("check.yml reports CI Required on merge_group, and the check refuses bad shapes")

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
