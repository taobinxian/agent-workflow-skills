---
name: geo-best-practices
description: >-
  Audit and implement Generative Engine Optimization (GEO) for websites, dev tools,
  and docs across AI search engines. Use when asked about GEO, AI search visibility,
  llms.txt, mirror canonicals, JSON-LD, or citation tracking (含 GEO 优化与 AI 收录诊断).
---

# GEO Best Practices (Generative Engine Optimization)

Design and audit sites for **verifiable machine retrieval and third-party citation**, not keyword stuffing or vanity blog posts.

## Four-Layer Execution Workflow

1. **Audit baseline first** — Run `scripts/geo_audit.py <url-or-static-out-dir>` before planning edits to measure real gaps across SSR HTML, canonical hygiene, AI crawler rules, `llms.txt`, and JSON-LD.
2. **Fix P0 technical crawlability & canonical hygiene** — Ensure crawlers receive complete SSR/static HTML with zero duplicate-mirror dilution and explicit AI bot access. See [references/technical-geo-checklist.md](references/technical-geo-checklist.md).
3. **Build P1–P2 citation moats & off-site entity co-occurrence** — Pair empirical benchmarks, anchorable reference specs, and official-source comparisons with public GitHub entities, curated lists, and problem-first community posts. See [references/content-and-entity-playbook.md](references/content-and-entity-playbook.md).
4. **Close the P3 measurement loop** — Track AI referrer conversions in first-party analytics and run a bi-weekly 15-prompt incognito citation audit. See [references/measurement-and-prompt-kit.md](references/measurement-and-prompt-kit.md).

## Script Usage

Audit a live site or local static export (`out/` / `dist/`) from the skill directory (`<skill-dir>`):

```bash
python3 <skill-dir>/scripts/geo_audit.py https://example.com/
python3 <skill-dir>/scripts/geo_audit.py ./out --format json
```

The script checks SSR visibility, `<link rel="canonical">`, `robots` meta tags, JSON-LD types (`SoftwareApplication`, `FAQPage`, `Article`, `TechArticle`, `WebSite`, `Person`, `dateModified`), `/robots.txt` + live AI-bot HTTP probe, `/sitemap.xml`, and `/llms.txt` + `/llms-full.txt` absolute URLs.

## Hard Guardrails

- **Never fabricate statistics**: Every benchmark metric, sample size, or reduction percentage must trace to a reproducible script and committed dataset with exact run date.
- **Unify multi-domain mirrors**: Point secondary mirrors' `<link rel="canonical">` to the primary domain and add `noindex, follow` (or block indexing) so citation authority never splits.
- **Keep SSR language aligned with target search market**: For global dev tools, serve initial SSR HTML in English and switch secondary locales on the client without breaking hydration; for personal/regional sites, match initial SSR HTML to the primary audience language.
- **Do not block search bots via edge WAF**: Explicitly check Cloudflare/CDN Bot Fight settings in addition to `robots.txt`.
