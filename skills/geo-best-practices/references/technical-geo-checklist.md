# Technical GEO & Discovery Checklist

## 1. SSR / Static HTML Completeness
- Core value proposition, FAQ answers, structured comparison tables, and internal `<a href>` directory links must exist in initial HTTP HTML without waiting for client-side JS or tab clicks.
- Never replace crawlable HTML links with JS `onClick` routers.

## 2. Multi-Domain & Mirror Canonical Hygiene
- Choose **one** primary canonical origin (e.g., `https://tool.example.com`).
- Any regional mirror or subpath deployment must set:
  - `<link rel="canonical" href="https://primary-origin/..." />`
  - `<meta name="robots" content="noindex, follow" />`
- Keep `sitemap.xml` and `llms.txt` pointing strictly to the primary canonical origin.

## 3. AI Crawler Access (`robots.txt` + Edge WAF)
Explicitly permit search-oriented AI crawlers alongside `*` in `robots.txt`:
- `OAI-SearchBot` and `ChatGPT-User` (OpenAI / ChatGPT Search)
- `PerplexityBot` (Perplexity)
- `Claude-SearchBot` and `ClaudeBot` (Anthropic)
- `Google-Extended` and `Applebot`
- Verify CDN/WAF settings (e.g., Cloudflare *Block AI Scrapers and Crawlers* / *Bot Fight Mode*) do not return `403` to these User-Agents.

## 4. Machine-Readable Discovery (`llms.txt` & `llms-full.txt`)
- Generate both files at build time from code registries so they never drift from routes or rule counts.
- **`/llms.txt`**: Concise index with **full absolute HTTPS URLs** (never `./relative/` paths), 1-line summary per tool/guide, and a direct link to `/llms-full.txt`.
- **`/llms-full.txt`**: Single self-contained Markdown reference containing architecture/formats table, deterministic rules/specs, verified benchmark table with sample size & date, and all canonical URLs.

## 5. Structured Data (JSON-LD)
- Tool / SaaS Homepage: `SoftwareApplication` + `FAQPage` matching visible on-page FAQ text 1:1.
- Personal / Brand Homepage: `WebSite` + `Person` (with `sameAs` links to GitHub/social profiles).
- Tool subpages: `SoftwareApplication` + `FAQPage`.
- Guides, benchmarks & specs: `Article` or `TechArticle` + `FAQPage`.
- Always include `datePublished`, `dateModified` (ISO date), `softwareVersion` (for tools), `author`/`publisher`, and `sameAs` (linking public GitHub repos/docs).

## 6. Search Engine Submission
- Submit `sitemap.xml` to both **Google Search Console** (Google AI Overviews / Gemini) and **Bing Webmaster Tools** (ChatGPT Search / Copilot heavily depend on Bing index).
- Integrate **IndexNow** in CI/CD so new or updated pages notify Bing immediately on release.
