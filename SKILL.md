---
name: website-seo-quick-wins
description: "Audit a live website for practical SEO quick wins using current page evidence and optional Search Console data. Prioritize confirmed fixes, optimization tests, organic conversion improvements, and conditional opportunities; provide affected URLs, concrete edits, effort, dependencies, and verification. Use for quick-win SEO audits and prioritized website improvement analyses. Full keyword research, comprehensive technical audits, implementation, and publishing are separate tasks."
---

# Website SEO Quick Wins

Turn a website URL into a useful, evidence-backed action list. The audit is read-only: do not edit the site, submit forms, publish content, change account settings, or send outreach. A URL is enough to start. Follow the user's requested market, scope, budget, format, and existing authorization.

## Start with the business and available evidence

Identify the business model, audience, language, conversion action, and commercially important pages from the site. Infer routine details and state material assumptions. Ask only when missing information changes the audit substantially; continue independent work while awaiting answers. Never make Search Console access a prerequisite for a public-site audit.

If relevant Search Console or analytics data is already available, use it early to select pages: relevant impressions, commercially useful queries, plausible ranking opportunities, weak click-through within comparable contexts, or valuable organic landing pages. Record dates, countries, devices, filters, and export limitations. Without private data, label priorities as public-evidence estimates; do not claim traffic, ranking, revenue, or indexing outcomes.

Adapt page duties to the business. B2B suppliers need specifications, MOQ, sample and packing information, credibility, and enquiry paths. Shops need useful categories, variants, availability, and purchase information. Service businesses need service scope, relevant location coverage, evidence of experience, and contact paths. Other sites need their own appropriate page duties. Do not apply one business's requirements universally.

## Collect bounded, current evidence

Prefer available purpose-built connectors/crawlers and existing authorized tools. This skill requires no particular vendor, CMS, third-party package, subscription, or account. Inspect tool capabilities and costs before choosing them. Honor user budgets; do not assume prior-task budgets apply. Avoid automatic CLI installs, upgrades, feedback submissions, and unrelated setup. If additional access or paid capacity is unavailable, continue with a clearly described smaller audit.

Inspect the homepage, robots.txt, sitemap declarations, priority landing pages, and representative templates. On a small site, a full sitemap crawl may be useful; otherwise sample by page type, business value, and likely issue. As an initial default, cap automated collection at 150 URLs and modest concurrency (2-3), adapting to site size, provider behavior, and user scope. Preserve robots/access controls. Stop a route after repeated access failures; try at most one suitable alternate route before proceeding with partial evidence. Do not label challenge pages as website content or infer Googlebot blocking from your own failed request.

Record requested/final URLs, retrieval times, actual HTTP status when supplied, content status, and whether evidence is source HTML, rendered HTML, provider metadata, or a screenshot. Save raw evidence locally when useful. An export saved today may contain older observations: preserve its real observation time or mark it unknown. Earlier audits identify leads; recheck changeable findings before reporting them as current.

Sitemap coverage, internal-link discovery, successful content retrieval, public indexability signals, and Google's actual indexing are separate measurements. Report denominators and exclusions. A sample cannot establish site-wide counts or prove there are no broken links.

### Optional local helpers

Use the standard-library Python helpers when saved evidence will improve repeatability. They make no network calls and change no website state. Inputs and limits are documented in [references/evidence-format.md](references/evidence-format.md).

```text
python scripts/collect_site_evidence.py INPUT.json --site-url https://example.com --output evidence.json
python scripts/analyze_site_evidence.py evidence.json --output observations.json
```

The collector accepts a manifest of saved HTML or a supported provider crawl export. Other tool outputs can be adapted to the manifest. Provider Markdown cannot reliably establish DOM link zones: those links remain unclassified and incomplete. The analyzer returns observations, coverage, and limitations, not an SEO score or automatic fixes. Use raw pages and manual review to resolve interpretation.

## Investigate the best candidates

Use [references/audit-criteria.md](references/audit-criteria.md) when interpreting technical, editorial, linking, performance, and private-data observations. Read the relevant portions rather than forcing every check onto every site.

For roughly 3-5 promising pages, inspect current search results in the relevant language and market when that would affect a recommendation. Record the query, date, market, observed result types, and direct sources. Distinguish wholesale, retail, informational, and mixed intent; compare the actual buying questions answered. Do not treat a few search results as keyword-volume data or a full keyword research project. If search evidence is unavailable, mark targeting recommendations provisional.

Consult current authoritative guidance when eligibility or a changeable SEO rule determines an action. Do not rely on a frozen checklist for rich results, structured data, crawler behavior, or search features. Prefer the site's owning source for business facts. Do not infer stock, prices, load ratings, composition, certifications, customer relationships, or production capability from imagery or category names.

## Decide what deserves action

Before promoting an observation, verify it on the affected page/template and ask:

- Is this actually a problem for the page's purpose, or an intentional implementation?
- What evidence supports the diagnosis, and what alternative explanation remains?
- What benefit is expected, through what mechanism: discovery/indexing, relevance, search clicks, buyer usefulness, or conversion?
- Is the proposed change materially better than leaving the current implementation in place?
- What facts, assets, access, or development work must exist first?

Classify each recommendation as exactly one primary category:

1. **Confirmed fix:** an observed defect with a verified correction; business intent may need confirmation before calling a directive incorrect.
2. **Optimization test:** plausible benefit that should be evaluated, rather than a demonstrated defect.
3. **Organic conversion improvement:** helps search visitors decide or enquire; do not present it as a direct ranking factor.
4. **Conditional opportunity:** depends on unavailable evidence, assets, access, or business confirmation. State the dependency and resulting decision.

Prioritize qualitatively using business relevance, likely benefit, evidence confidence, hands-on effort, readiness, and risk. No fabricated precision, guaranteed uplift, or arbitrary SEO score. Quick wins normally take minutes to about two hours and have ready inputs. Separate waiting time from implementation time. Larger or blocked opportunities belong in a separate backlog even when potentially valuable. Quick implementation does not imply quick search results.

Group by underlying action: one template fix with 68 affected URLs is one recommendation. Related findings may be substeps of that action. Return all supported useful opportunities without a numerical quota, padding, or treating every checklist item as a defect. Healthy sites may have few recommendations.

## Deliver an actionable report

Follow [references/report-format.md](references/report-format.md). Write the substantive analysis in the conversation by default; honor requested language, format, destination, and depth. Optional local HTML or evidence files supplement the answer. Do not create external Pages or publish reports without a request to do so.

Lead with up to five actions worth doing first, scope/coverage, and what already works. Give the full grouped backlog with URLs, evidence, classification, proposed change, benefit mechanism, priority/confidence, effort, dependencies, completion checks, and performance measurement where relevant. Scale presentation to avoid an unreadable table; short entries can link to detailed evidence.

For high-priority items, provide ready-to-use titles, descriptions, internal-link mappings, or copy edits when supported by approved facts. Do not produce keyword-stuffed rewrites or mass replacement recommendations merely because a template repeats. Keep existing URLs unless changing one has a justified benefit and a migration plan.

Close the work by distinguishing observed issues from unverified hypotheses and showing a realistic first-day/first-week order where useful. State material access limits and what was not measured. Do not imply implementation occurred during an audit.

## Validate and improve

For script changes, run `python scripts/test_evidence.py`. The regression cases check meaningful behavior, including challenge exclusion, incomplete evidence, canonical/pagination treatment, link-context counts, imagery before H1, and quote-only product observations.

For a substantial workflow revision, independently evaluate a realistic audit request against raw artifacts in an isolated workspace when delegation is available and authorized. Do not provide the intended findings to the evaluator. Assess evidence support, restraint on healthy sites, useful prioritization, clear dependencies, and scope fidelity. Fix demonstrated failures without accumulating unrelated rules. Use older snapshots as dated test fixtures, never as proof of current live behavior.
