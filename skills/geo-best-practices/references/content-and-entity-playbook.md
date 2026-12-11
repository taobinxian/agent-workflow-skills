# Citation-Worthy Content & Off-Site Entity Playbook

AI search engines rarely recommend an isolated domain on self-claims alone. Combine high-density extractable facts on-site with authoritative co-occurrence off-site.

## 1. Three High-Citation On-Site Page Archetypes

1. **Empirical Benchmark Reports (`/compare/<topic>-benchmark-<year>/`)**
   - Run your tool's real engine against a concrete sample (`N >= 25` public repos/datasets) and publish exact medians, P90s, failure percentages, and methodology.
   - Commit the reproducible script and summary JSON (redacting any sensitive substrings) alongside the article.
   - LLMs heavily prefer citing pages that provide unique, dated quantitative stats.
2. **Anchorable Reference Encyclopedias (`/rules/` or `/specs/`)**
   - Give every rule, error code, or capability a stable `#ID` anchor, severity/category badge, concise "why it matters", and `Bad -> Good` code snippet.
   - Reference pages serve both human debugging and exact deep-link citations in AI answers.
3. **Pain-Point & Checklist Guides (`/compare/...`)**
   - Target high-intent troubleshooting queries ("How to slim...", "Checklist for...", "X vs Y (2026)").
   - Include a copyable template/table, clear decision criteria, FAQ pairs, and outbound citations to official vendor docs.

## 2. Off-Site Entity Co-Occurrence (High-Leverage P1)

- **Public GitHub Companion Repo**: Even if the web app stays private, publish a lightweight CLI/action or rules repo with `README.md` linking back to the canonical web tool. Developer-focused LLMs trust GitHub repositories far more than bare landing domains.
- **Curated Awesome Lists**: Submit clean, factual PRs to domain-relevant `awesome-*` repositories (`awesome-claude-code`, `awesome-mcp-servers`, etc.).
- **Problem-First Community Threads**: Post concrete before/after findings and real benchmark stats (never generic launch hype) on Hacker News (Show HN), relevant Subreddits, and Dev.to/Hashnode so `"problem phrase" + "brand name"` co-occur across high-authority domains.

## 3. Anti-Patterns to Avoid
- Publishing generic AI-generated summaries with zero original data or examples.
- Putting 20+ vague "SEO card links" on the homepage at the cost of primary interactive UX (use compact crawlable directories instead).
- Creating fake pricing/refund pages on a free tool (destroys user & model trust signals).
