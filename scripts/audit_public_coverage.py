#!/usr/bin/env python3
"""Audit MCP tools against the live public Apify Store inventory.

The MCP package is a public product, so every advertised tool must target a
public Actor. Verified specs must also be integrated before a release. The
release script runs this audit in strict mode to prevent tool-count drift and
private Actor tools from reaching users again.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STORE_URL = "https://api.apify.com/v2/store"


def actor_map() -> dict[str, str]:
    tree = ast.parse((ROOT / "mcp_server.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "ACTORS"
            for target in node.targets
        ):
            values = ast.literal_eval(node.value)
            return {
                key: value.rsplit("/", 1)[-1]
                for key, value in values.items()
            }
    raise RuntimeError("ACTORS mapping not found in mcp_server.py")


def verified_spec_actors() -> set[str]:
    actors: set[str] = set()
    for path in sorted((ROOT / "specs").glob("*.json")):
        try:
            spec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if (
            isinstance(spec, dict)
            and spec.get("actor")
            and spec.get("tool")
            and spec.get("payload_mapping") is not None
            and spec.get("verification", {}).get("relevant") is True
        ):
            actors.add(spec["actor"])
    return actors


def store_items(username: str, *, agentic_only: bool = False) -> list[dict]:
    params: dict[str, object] = {"username": username, "limit": 100}
    if agentic_only:
        params["allowsAgenticUsers"] = "true"
    url = f"{STORE_URL}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "apify-mcp-release-audit/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    data = payload.get("data") or {}
    if int(data.get("total") or 0) > int(data.get("limit") or 100):
        raise RuntimeError("Store inventory exceeds the audit's one-page limit")
    return data.get("items") or []


def check_public_api(username, slug):
    """The Store index lags publication. Verify direct access without owner credentials."""
    path = urllib.parse.quote(username + '~' + slug, safe='')
    try:
        with urllib.request.urlopen('https://api.apify.com/v2/acts/' + path, timeout=30) as response:
            actor = json.load(response)['data']
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 404):
            return False
        raise
    return (actor.get('isPublic') is True and actor.get('username') == username
            and actor.get('name') == slug and not actor.get('isDeprecated')
            and actor.get('notice') in ('NONE', None)
            and actor.get('actorPermissionLevel') == 'LIMITED_PERMISSIONS'
            and bool(actor.get('taggedBuilds', {}).get('latest', {}).get('buildId')))


def audit(username: str) -> dict:
    actors = actor_map()
    defined = set(actors.values())
    specs = verified_spec_actors()
    public_items = store_items(username)
    public = {item["name"] for item in public_items}
    agentic = {
        item["name"] for item in store_items(username, agentic_only=True)
    }
    direct = {slug for slug in (defined - public) & specs if check_public_api(username, slug)}
    public_tools = defined & (public | direct)
    return {
        "username": username,
        "mcp_tool_count": len(actors),
        "public_actor_count": len(public | direct),
        "direct_public_tools_pending_mcp_check": sorted(direct),
        "public_mcp_tool_count": len(public_tools),
        "agentic_public_mcp_tool_count": len(public_tools & agentic),
        "mcp_tools_with_private_actors": sorted(defined - public - direct),
        "public_actors_without_mcp_tools": sorted(public - defined),
        "verified_specs_without_mcp_tools": sorted(specs - defined),
        "public_mcp_tools_not_agentic": sorted((defined & public) - agentic),
    }


# Public Actors deliberately kept OUT of the MCP catalogue, with the reason.
# They are not blockers: shipping a tool whose source refuses datacenter
# traffic wastes a buyer's first call.
HELD_PUBLIC = {
    "ia-business-entity-search": "Iowa SoS blocks Apify datacenter IPs (Cloudflare 403); pending Console unpublish",
    "courtlistener-case-search": "Retired 2026-11-10 (CourtListener closed anonymous API); monetization cancelled, unpublish after notice period",
    "wi-business-entity-search": "Retired 2026-11-10 (WI DFI refuses Apify egress); monetization cancelled, unpublish after notice period",
    "substack-posts-scraper": "Published 2026-11-12 by the Survive agent; no reviewed MCP spec yet",
    "job-postings-scraper": "Published 2026-11-12 by the Survive agent; no reviewed MCP spec yet",
    "bluesky-search-and-author-scraper": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "tech-stack-detector": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "google-news-search": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "google-autocomplete-keyword-suggestions": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "app-store-reviews-search": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "apple-app-store-scraper": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
    "ia-new-llc-filings": "Retired 2026-12-19 (no outside users); deprecated, pricing ends 2027-01-02, unpublish after the notice period",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="captainhandsome")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--require-release-ready", action="store_true")
    parser.add_argument("--check-direct-mcp", action="store_true",
                        help="Start capped MCP smoke runs for verified public Actors still absent from Store search.")
    args = parser.parse_args()

    report = audit(args.username)
    pending = report['direct_public_tools_pending_mcp_check']
    if pending and args.check_direct_mcp:
        if len(pending) > 10:
            raise RuntimeError("Review Store availability before running more than ten direct checks.")
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT))
        import mcp_server
        from e2e_tools import CASES
        names = []
        for slug in pending:
            spec = json.loads((ROOT / 'specs' / (slug + '.json')).read_text(encoding='utf-8'))
            name = spec['tool']['name']
            with patch.object(mcp_server, 'run_actor_sync', return_value=[]) as run:
                mcp_server.handle_request({'id':1, 'method':'tools/call',
                    'params':{'name':name,'arguments':CASES[name][0]}})
                if run.call_count != 1 or run.call_args.args[0] != args.username + '/' + slug:
                    raise RuntimeError(f'Unexpected tool mapping for {slug}')
            names.append(name)
        subprocess.run([sys.executable, str(ROOT / "scripts/e2e_tools.py"), *names], check=True,
                       env={**os.environ, 'APIFY_MAX_CHARGE_USD':'0.10','E2E_RETRIES':'0'})
        report['direct_mcp_verified'] = pending
        report['direct_public_tools_pending_mcp_check'] = []
    report["held_public_actors"] = {a: r for a, r in HELD_PUBLIC.items() if a in report["public_actors_without_mcp_tools"]}
    blockers = (
        report["mcp_tools_with_private_actors"]
        + report['direct_public_tools_pending_mcp_check']
        + [a for a in report["public_actors_without_mcp_tools"] if a not in HELD_PUBLIC]
        + sorted((set(report["verified_specs_without_mcp_tools"]) & set(report["public_actors_without_mcp_tools"])) - set(HELD_PUBLIC))
        + report["public_mcp_tools_not_agentic"]
    )
    report["release_ready"] = not blockers

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            "MCP tools: {mcp_tool_count}; public Actors: {public_actor_count}; "
            "public tools: {public_mcp_tool_count}; agentic public tools: "
            "{agentic_public_mcp_tool_count}".format(**report)
        )
        for key in (
            "mcp_tools_with_private_actors",
            "direct_public_tools_pending_mcp_check",
            "direct_mcp_verified",
            "public_actors_without_mcp_tools",
            "verified_specs_without_mcp_tools",
            "public_mcp_tools_not_agentic",
        ):
            if report.get(key):
                print(f"{key}: {', '.join(report[key])}")
        print(f"release_ready: {report['release_ready']}")

    return 1 if args.require_release_ready and not report["release_ready"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
