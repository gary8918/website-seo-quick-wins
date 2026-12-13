# Saved evidence and helpers

These Python 3 helpers use only the standard library, run offline, and write only the specified output. Fetch pages using an available authorized tool first. They do not crawl, interpret robots.txt, query Search Console, measure speed, or verify link/image destination status. No credential or vendor configuration is required.

## Input A: saved HTML manifest

```json
{
  "site_url": "https://example.com/",
  "retrieved_at": "2026-12-01T10:00:00Z",
  "coverage": {
    "mode": "sampled",
    "sitemap_urls": ["https://example.com/", "https://example.com/products/basket/"]
  },
  "pages": [
    {
      "url": "https://example.com/products/basket/",
      "final_url": "https://example.com/products/basket/",
      "status": 200,
      "content_status": "ok",
      "html_path": "html/basket.html",
      "rendered": true,
      "html_complete": true,
      "page_type": "product",
      "x_robots_tag": null,
      "related_markers": ["theme-related-baskets"]
    }
  ]
}
```

`html_path` is relative to the manifest; UTF-8 saved HTML is expected. `html` may instead contain an inline HTML string. Specify actual integer HTTP status only when known. `retrieved_at` can be supplied per page. A page type is optional; the helper can infer product, article, or collection from structured data. Otherwise it remains unknown. `related_markers` supplies exact class/id tokens found during manual template inspection; related classification remains explicitly heuristic.

Use `html_complete: false` for fragments/truncated snapshots: missing tags then remain unknown instead of becoming absence findings. `rendered: false` (the default) means source HTML and cannot establish all client-rendered content. `content_status` can record an access failure even when HTTP status is 200; non-ok/non-unverified statuses are excluded from page analysis. An explicit `content_status: "ok"` allows content analysis when HTTP status is unknown, while preserving that status as unknown. Do not set it merely to force analysis of unverified content. A small title heuristic also flags common challenge pages, but is not a comprehensive access detector. Review tool screenshots, body content, final URLs, and redirects when uncertain.

The helpers retain fragments only as evidence in raw inputs; link-graph URLs drop fragments. Scheme/host case and default ports are normalized. Paths, trailing slashes, query values/order, and pagination remain distinct. No tracking parameters or canonical variants are silently collapsed.

## Input B: provider crawl export

Supported shape: `{ "results": [{ "markdown": "...", "metadata": {...} }] }`. A surrounding `{ "output": ... , "completedAt": ... }` run envelope is also accepted. This covers the saved Context.dev-style audit export without depending on that service.

Recognized metadata fields are `url`/`sourceUrl`, `finalUrl`, `statusCode`, `title`, `description`, `canonicalUrl`, `robots`, `headings` (objects with integer `level` and `text`), and `jsonLd` (parsed JSON objects/arrays). Omitted fields remain unknown; an explicitly empty field records absence in the provider metadata. Pass `--site-url`. Use `--retrieved-at` only when the actual snapshot date is known and absent from the export; no inference from local file modification time.

Provider Markdown supplies only an incomplete list of simple Markdown links/images. Nested image links, raw HTML, reference links, JavaScript navigation, and DOM zones are not reconstructed. Links stay `unclassified`; do not use this input to assert contextual-link or related-product absence. Retrieve saved HTML or manually verified link evidence for those questions. Metadata is not proof of the complete DOM or the source of an HTTP header.

## Commands

Run from the skill directory, or use absolute script paths:

```text
python scripts/collect_site_evidence.py manifest.json --output evidence.json
python scripts/collect_site_evidence.py crawl-export.json --site-url https://example.com/ --retrieved-at 2026-12-01T10:00:00Z --output evidence.json
python scripts/analyze_site_evidence.py evidence.json --output observations.json
python scripts/test_evidence.py
```

## Reading the outputs

`evidence.json` contains observation times, evidence kind, observed-field coverage, conservative URL normalization, parsed head data, links/images with context where available, schema, and hashes of raw HTML/Markdown. `normalized_at` is processing time, not evidence freshness.

`observations.json` contains:

- Coverage with input count, unique final URLs, analyzable same-host pages, query URLs, excluded records, duplicate observations, and optional sitemap retrieval coverage.
- Candidate metadata/heading/canonical/schema observations. These need human/model interpretation before becoming fixes.
- Shared description endings separately from exact duplicate descriptions. The 12-word suffix grouping is a triage heuristic, not a similarity score or diagnosis.
- Unique incoming source pages by link zone. Duplicate anchors and self-links do not inflate counts. Observed redirects are resolved; declared canonicals are shown separately.
- An observed successful root redirect establishes the effective host (for example, apex to www). Other hosts remain external. Duplicate final-URL observations prefer the newer known timestamp, then success and field coverage at the same time; a newer failure does not silently fall back to stale success. Ambiguous dates still require review.
- Whole-page image observations, including images before the H1. Missing alt and empty alt are separate. It does not automatically identify primary product imagery.
- Product nodes lacking offers/reviews as an eligibility-review observation, never an invalid-schema verdict.
- Explicit limits on every absence or completeness claim.

The HTML parser handles ordinary saved HTML using Python's HTMLParser, not a browser's full error-recovery DOM algorithm. Related/breadcrumb class matching is heuristic. Manually verify findings against the raw/rendered page, especially malformed HTML, custom components, client-rendered pages, and abbreviated exports. A report cannot establish orphan pages, exact search intent, rich-result eligibility, speed, or business truth from these observations alone.

## Combining captures

Normalize each source first. For evidence of the same site, combine the normalized `pages` arrays and union the `limitations` in one schema-version-1 document. Preserve every page's original observation time, source, and completeness flags. Use `coverage.mode: "mixed"` and retain a sitemap inventory only when its provenance and scope are established; do not add two partial inventories' counts and call them complete coverage.

Pass the combined document to the analyzer. It deduplicates repeated requested URLs by known observation time, then repeated final URLs, while recording duplicate captures. For equal/unknown times it favors successful captures with more observed fields and complete snapshot links. Inspect conflicting captures manually. Do not merge older HTML fields into newer metadata and describe the result as one current page. The report counts input captures separately from unique analyzed URLs, including overlaps between provider and HTML evidence.
