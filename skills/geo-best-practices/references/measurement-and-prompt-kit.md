# GEO Measurement & Bi-Weekly Prompt Audit Kit

## 1. First-Party AI Referrer Attribution

Track `referrer_host` alongside `page_view` and meaningful product conversion events (never rely solely on vanity PV). Group referrers into four reporting buckets:

- **AI Search**: `chatgpt.com`, `perplexity.ai`, `claude.ai`, `gemini.google.com`, `copilot.microsoft.com`, `you.com`, `phind.com`
- **Search Engines**: `google.*`, `bing.com`, `duckduckgo.com`, `search.brave.com`
- **Developer Communities**: `github.com`, `news.ycombinator.com`, `reddit.com`, `dev.to`, `t.co`, `x.com`
- **Direct / Other**: everything else

Compare **UV-to-core-action rate** across AI Search vs. Search vs. Community to see which cited pages actually bring qualified users.

## 2. Bi-Weekly 15-Prompt Citation Audit

Run 15 realistic user prompts every 2 weeks in incognito/clean sessions across **ChatGPT Search**, **Perplexity**, **Claude**, **Gemini**, and **Google AI Overviews**:

- **5 Troubleshooting Prompts** (pain-point queries where your tool solves the exact failure, e.g., *"My CLAUDE.md is bloated and burning tokens, how do I split it?"*)
- **5 Category / Tool Discovery Prompts** (e.g., *"Free browser-local linter for CLAUDE.md, AGENTS.md, and SKILL.md"*)
- **5 Specification / Security Prompts** (e.g., *"How to audit SKILL.md for prompt injection and broken references?"*)

Score each `(engine, prompt)` pair with 4 fields:
1. `Mentioned` (0/1 — brand/product named)
2. `Linked` (0/1 — clickable citation URL returned)
3. `Cited URL` (exact URL cited: `/`, `/rules/`, `/tools/...`, `/compare/...`, or external GitHub/Reddit)
4. `Competitors Cited` (which pages won the citation instead — inspect their structure to inform the next content/entity sprint)
