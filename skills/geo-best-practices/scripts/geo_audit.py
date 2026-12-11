#!/usr/bin/env python3
"""Deterministic GEO (Generative Engine Optimization) site & static-export auditor.

Uses Python 3 standard library only. Supports either an HTTP(S) base URL or a local
static export directory (e.g. Next.js `out/`).
"""

from __future__ import annotations

import argparse
import html.parser
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AI_SEARCH_BOTS = (
    "OAI-SearchBot",
    "ChatGPT-User",
    "PerplexityBot",
    "Claude-SearchBot",
    "ClaudeBot",
    "Google-Extended",
    "Applebot",
)


def extract_ld_nodes(obj: object) -> list[dict]:
    nodes: list[dict] = []
    if isinstance(obj, list):
        for item in obj:
            nodes.extend(extract_ld_nodes(item))
    elif isinstance(obj, dict):
        nodes.append(obj)
        graph = obj.get("@graph")
        if isinstance(graph, list):
            for item in graph:
                nodes.extend(extract_ld_nodes(item))
    return nodes


def parse_robots_ai_bots(robots_txt: str) -> tuple[list[str], list[str]]:
    """Return (allowed_bots, blocked_bots), falling back to User-agent: * if present."""
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[str, str]] = []
    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            if agents or rules:
                groups.append((agents, rules))
                agents, rules = [], []
            continue
        if ":" not in line:
            continue
        key, val = [part.strip() for part in line.split(":", 1)]
        low = key.lower()
        if low == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(val)
        elif low in ("allow", "disallow"):
            rules.append((low, val))
    if agents or rules:
        groups.append((agents, rules))

    wildcard_rules = [r for grp_agents, grp_rules in groups if "*" in grp_agents for r in grp_rules]
    allowed: list[str] = []
    blocked: list[str] = []
    for bot in AI_SEARCH_BOTS:
        bot_low = bot.lower()
        specific = [r for grp_agents, grp_rules in groups if any(a.lower() == bot_low for a in grp_agents) for r in grp_rules]
        effective = specific or wildcard_rules
        if not effective:
            continue
        if any(kind == "disallow" and path == "/" for kind, path in effective) and not any(
            kind == "allow" and path == "/" for kind, path in effective
        ):
            blocked.append(bot)
        elif any(kind == "allow" for kind, _ in effective) or not any(
            kind == "disallow" and path == "/" for kind, path in effective
        ):
            allowed.append(bot)
    return allowed, blocked


class HeadAndMetaParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.description = ""
        self.canonical = ""
        self.robots = ""
        self.json_ld: list[dict] = []
        self._in_ld = False
        self._ld_chunks: list[str] = []
        self.links: set[str] = set()
        self.text_len = 0
        self._skip_text = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = attr_map.get("name", "").lower()
            if name == "description":
                self.description = attr_map.get("content", "")
            elif name == "robots":
                self.robots = attr_map.get("content", "")
        elif tag == "link":
            rel = {part.lower() for part in attr_map.get("rel", "").split()}
            if "canonical" in rel:
                self.canonical = attr_map.get("href", "")
        elif tag == "script":
            if attr_map.get("type", "").lower() == "application/ld+json":
                self._in_ld = True
                self._ld_chunks = []
            else:
                self._skip_text += 1
        elif tag == "style":
            self._skip_text += 1
        elif tag == "a" and attr_map.get("href"):
            self.links.add(attr_map["href"])

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            if self._in_ld:
                self._in_ld = False
                raw = "".join(self._ld_chunks).strip()
                try:
                    parsed = json.loads(raw)
                    if isinstance(parsed, list):
                        self.json_ld.extend(x for x in parsed if isinstance(x, dict))
                    elif isinstance(parsed, dict):
                        self.json_ld.append(parsed)
                except json.JSONDecodeError:
                    pass
            elif self._skip_text > 0:
                self._skip_text -= 1
        elif tag == "style" and self._skip_text > 0:
            self._skip_text -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        elif self._in_ld:
            self._ld_chunks.append(data)
        elif self._skip_text == 0:
            stripped = data.strip()
            if stripped:
                self.text_len += len(stripped)


def fetch_text(url: str, timeout: int = 10, user_agent: str = "geo-best-practices-audit/1.0") -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception:
        return 0, ""


def probe_ai_bot_waf(base_url: str) -> dict[str, int]:
    """Check whether CDN/WAF returns 403/429 to key AI search bot User-Agents."""
    results: dict[str, int] = {}
    for bot in ("OAI-SearchBot", "PerplexityBot", "Claude-SearchBot"):
        req = urllib.request.Request(base_url, method="HEAD", headers={"User-Agent": bot})
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                results[bot] = resp.status
        except urllib.error.HTTPError as exc:
            results[bot] = exc.code
        except Exception:
            results[bot] = 0
    return results


def read_target(target: str, rel_path: str) -> tuple[int, str]:
    p = Path(target)
    if p.exists() and p.is_dir():
        clean = rel_path.lstrip("/") or "index.html"
        candidates = [p / clean]
        if clean.endswith("/"):
            candidates.append(p / clean / "index.html")
        elif "." not in Path(clean).name:
            candidates.append(p / clean / "index.html")
        for candidate in candidates:
            if candidate.is_file():
                return 200, candidate.read_text(encoding="utf-8", errors="replace")
        return 404, ""
    base = target.rstrip("/")
    suffix = rel_path if rel_path.startswith("/") else "/" + rel_path
    return fetch_text(base + suffix)


def audit_target(target: str) -> dict:
    is_local = Path(target).is_dir()
    status_home, html_home = read_target(target, "/")
    status_robots, robots_txt = read_target(target, "/robots.txt")
    status_sitemap, sitemap_xml = read_target(target, "/sitemap.xml")
    status_llms, llms_txt = read_target(target, "/llms.txt")
    status_llms_full, llms_full_txt = read_target(target, "/llms-full.txt")

    parser = HeadAndMetaParser()
    if html_home:
        parser.feed(html_home)

    ld_nodes = extract_ld_nodes(parser.json_ld)
    ld_types = sorted({str(item.get("@type")) for item in ld_nodes if item.get("@type")})
    has_date_modified = any("dateModified" in item for item in ld_nodes)
    llms_abs_urls = re.findall(r"https?://[^\s)>]+", llms_txt)
    llms_rel_urls = re.findall(r"\(\./[^)]+\)", llms_txt)
    allowed_ai_bots, blocked_ai_bots = parse_robots_ai_bots(robots_txt)
    sitemap_urls = len(re.findall(r"<loc>", sitemap_xml))

    checks: list[dict] = []
    score = 100

    def add_check(check_id: str, passed: bool, weight: int, detail: str, fix: str = "") -> None:
        nonlocal score
        if not passed:
            score = max(0, score - weight)
        checks.append({
            "id": check_id,
            "status": "PASS" if passed else "FAIL",
            "weight": weight,
            "detail": detail,
            "fix": fix if not passed else "",
        })

    add_check(
        "SSR_HOME",
        status_home == 200 and parser.text_len >= 400 and bool(parser.title.strip()) and bool(parser.description.strip()),
        20,
        f"HTTP {status_home}, visible SSR text {parser.text_len} chars, title={bool(parser.title.strip())}, meta description={bool(parser.description.strip())}",
        "Serve complete static/SSR HTML with non-empty title, meta description, and extractable body text.",
    )
    add_check(
        "CANONICAL_PRESENT",
        bool(parser.canonical.startswith("http")),
        12,
        f"canonical={parser.canonical or '(missing)'}",
        "Emit an absolute <link rel='canonical'> pointing to the primary domain.",
    )
    is_mirror = bool(parser.canonical and not is_local and urllib.parse.urlparse(target).netloc
                     and urllib.parse.urlparse(parser.canonical).netloc != urllib.parse.urlparse(target).netloc)
    if is_mirror:
        add_check(
            "MIRROR_NOINDEX",
            "noindex" in parser.robots.lower(),
            10,
            f"Mirror host points canonical to {parser.canonical}; robots='{parser.robots or 'unset'}'",
            "Set <meta name='robots' content='noindex, follow'> on secondary mirrors to prevent duplicate index dilution.",
        )
    add_check(
        "JSONLD_RICH_SCHEMA",
        bool(ld_types) and has_date_modified,
        15,
        f"JSON-LD types={ld_types or 'none'}, dateModified={has_date_modified}",
        "Include SoftwareApplication/FAQPage/Article JSON-LD with explicit dateModified.",
    )
    add_check(
        "ROBOTS_AI_CRAWLERS",
        status_robots == 200 and len(allowed_ai_bots) >= 4 and not blocked_ai_bots,
        15,
        f"robots.txt HTTP {status_robots}; allowed={allowed_ai_bots}, blocked={blocked_ai_bots}",
        "Ensure OAI-SearchBot, ChatGPT-User, PerplexityBot, Claude-SearchBot, ClaudeBot, Google-Extended, and Applebot are allowed in robots.txt and not overridden by CDN managed rules.",
    )
    if not is_local:
        waf_statuses = probe_ai_bot_waf(target.rstrip("/") + "/")
        waf_blocked = [bot for bot, code in waf_statuses.items() if code in (401, 403, 429)]
        add_check(
            "EDGE_AI_BOT_HTTP",
            len(waf_blocked) == 0,
            10,
            f"Live AI User-Agent HEAD statuses={waf_statuses}",
            "Disable CDN/WAF AI bot blocking rules (e.g. Cloudflare Bot Fight Mode / AI Crawl Control) returning 403 to search bots.",
        )
    add_check(
        "SITEMAP_XML",
        status_sitemap == 200 and sitemap_urls >= 1,
        10,
        f"sitemap.xml HTTP {status_sitemap}; <loc> count={sitemap_urls}",
        "Expose an up-to-date sitemap.xml referenced from robots.txt.",
    )
    add_check(
        "LLMS_TXT_ABSOLUTE",
        status_llms == 200 and len(llms_abs_urls) >= 3 and len(llms_rel_urls) == 0,
        15,
        f"llms.txt HTTP {status_llms}; absolute URLs={len(llms_abs_urls)}, relative=./ URLs={len(llms_rel_urls)}",
        "Serve /llms.txt with absolute canonical HTTPS URLs (avoid ./ relative links).",
    )
    add_check(
        "LLMS_FULL_TXT",
        status_llms_full == 200 and len(llms_full_txt) >= 1500,
        13,
        f"llms-full.txt HTTP {status_llms_full}; size={len(llms_full_txt)} chars",
        "Publish /llms-full.txt with self-contained Markdown documentation, specs, and benchmark stats.",
    )

    return {
        "target": target,
        "mode": "local_export" if is_local else "live_url",
        "is_mirror": is_mirror,
        "score": score,
        "title": parser.title.strip(),
        "canonical": parser.canonical,
        "robots_meta": parser.robots,
        "json_ld_types": ld_types,
        "checks": checks,
    }


def format_markdown(report: dict) -> str:
    lines = [
        f"# GEO Audit Report — {report['target']}",
        "",
        f"- **Score**: {report['score']}/100 ({'Mirror' if report['is_mirror'] else 'Primary'} · {report['mode']})",
        f"- **Canonical**: `{report['canonical'] or '(missing)'}`",
        f"- **Robots meta**: `{report['robots_meta'] or '(default index, follow)'}`",
        f"- **JSON-LD types**: {', '.join(report['json_ld_types']) or 'none'}",
        "",
        "| Check | Status | Detail |",
        "| :--- | :---: | :--- |",
    ]
    for c in report["checks"]:
        lines.append(f"| `{c['id']}` | {c['status']} | {c['detail']} |")
    fixes = [c for c in report["checks"] if c["status"] == "FAIL" and c["fix"]]
    if fixes:
        lines.extend(["", "## Priority Fixes", ""])
        for i, c in enumerate(fixes, 1):
            lines.append(f"{i}. **{c['id']}** (-{c['weight']} pts): {c['fix']}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a live URL or static export directory for GEO readiness.")
    ap.add_argument("target", help="Live base URL (https://...) or local static directory (./out)")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = ap.parse_args()

    report = audit_target(args.target)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
