# Report contract

Adapt length and layout to the user's request. Default to a complete inline answer in the conversation, with optional local evidence files. Do not require the user to open a file to understand the result.

## Opening

Give a concrete diagnosis, up to five recommended first actions, and the basis for prioritization. Include:

- Audit date, site, business goal, and material market/language assumptions.
- Successfully inspected unique URLs and page types; sitemap coverage where actually known; pagination separately.
- Full/sampled/partial scope, retrieval limitations, and whether Search Console, analytics, backlinks, or speed data were examined.
- Existing strengths that affect what should not be prioritized.

Do not call a successful public crawl proof of Google indexing. No synthetic scores or guaranteed uplift.

## Findings

Group related observations into one root action with the affected URL list. Keep four primary classes clear:

| Class | Report it as |
| --- | --- |
| Confirmed fix | Evidence establishes a defect and the intended correction |
| Optimization test | Plausible improvement with a measurable hypothesis |
| Organic conversion improvement | Buyer usefulness or lead/purchase completion benefit |
| Conditional opportunity | Missing evidence/access/assets/approval and what it would resolve |

Each finding carries this information, in a compact table or prose entry:

```json
{
  "id": "QW-01",
  "classification": "optimization_test",
  "action": "Replace generic snippets on the priority product pages",
  "affected_urls": ["https://example.com/products/example/"],
  "observation": "Unique product names followed by a shared generic ending",
  "evidence": [{"url": "https://example.com/products/example/", "observed_at": "2026-12-01T10:00:00Z", "locator": "head > meta[name=description]"}],
  "coverage": "10 sampled products; no site-wide claim",
  "benefit": "search_clicks",
  "mechanism": "Expose product differences relevant to the observed query intent",
  "priority": "medium",
  "confidence": "medium",
  "implementation_effort": "60-90 minutes",
  "readiness": "ready",
  "dependencies": [],
  "proposed_change": "Use the approved material, size and wholesale offer in distinct descriptions",
  "completion_check": "Fetch rendered pages and verify intended descriptions and unchanged canonical URLs",
  "outcome_check": "Compare relevant query CTR using comparable country/device segments after sufficient recrawling and impressions"
}
```

This is a finding template, not a requirement to print JSON in chat. Not every field must become its own table column. State 'unknown/not measured' where appropriate; do not fill gaps with fabricated values.

## Examples and execution order

For the strongest actions, give actual source-to-target link mappings, short before/after copy, or specific technical changes. Exact copy must use supported facts. Label targeting ideas provisional when market/SERP evidence is missing. Keep current URLs unless migration is justified.

Offer a realistic first-day and first-week order when useful. Separate hands-on time from dependency waiting time. Put multi-day or blocked items after ready quick wins. Do not manufacture five first actions or a full week of tasks for a healthy small site.

## Evidence and limits

Link affected live URLs and relevant authoritative sources near their claims. Optionally link local evidence/summary files. Distinguish current observations from historical fixtures, inferred intent, and unverified hypotheses. Note that no live changes were made during the audit. Report partial completion candidly if access limits remain.

For repeat audits, revalidate old findings and classify them as resolved, persisting, changed, or unverified. Do not copy them forward solely because an earlier report asserted them.
