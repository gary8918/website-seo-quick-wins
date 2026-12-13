# Interpretation criteria

Use these decision rules with current evidence. They are not a list of mandatory fixes.

## Retrieval, crawlability, and indexability

- Confirm HTTP status from an actual response or a tool field documented as HTTP status. Missing status is unknown, not 200. A successful tool invocation is not necessarily a successful page retrieval.
- A 200 challenge/login/error response is not a content page. A challenge to your client establishes only that access limitation. Googlebot access requires appropriate logs or Google's own inspection evidence.
- Inspect relevant robots.txt user-agent groups and URL matching; do not treat any `Disallow` as a site-wide block. A missing robots file does not itself prevent crawling.
- Distinguish crawling from indexing. Do not block crawling of a URL whose `noindex` must still be seen without considering the consequence. Unexpected noindex on a commercial page is a candidate; intended search/filter/utility exclusions may be healthy.
- Compare sitemap URLs with successfully examined pages. Report absent, failed, redirected, excluded, and out-of-scope URLs separately. A working sitemap is not proof it was submitted, accepted, or fully indexed.
- A different canonical may be intentional. Record multiple/conflicting canonicals for inspection; do not assume a declared canonical is Google's chosen canonical or silently use it as a redirect.
- Preserve pagination identity and inspect crawlable navigation. Shared pagination titles are not automatically errors. Do not recommend canonicalizing every page to page one.
- Filter, sort, search, and tracking URLs need a coherent strategy based on their purpose and actual duplication. Never blanket-noindex or block all query parameters.
- A small site does not automatically have a crawl-budget problem. Avoid adding speculative technical projects without evidence of consequences.

## Titles, descriptions, headings, and intent

- Review page duty and actual query intent before rewriting. Category, product, guide, service, and contact pages have different duties.
- Character counts are editing aids, not universal ranking thresholds. Search presentation also varies. Do not label every title over 60 characters a defect.
- Unique prefixes with a shared description ending are template repetition, not identical descriptions. Rewrite where the current snippet misses useful differentiation; prioritize relevant impression data when available.
- Multiple H1s or a skipped heading level warrants structural inspection, not an automatic ranking diagnosis. Describe accessibility and clarity effects accurately.
- Business-specific facts matter more than padding to a target word count. Additional text can distract from product selection. Avoid generic FAQs, duplicate location pages, or splitting one topic into near-identical pages solely to increase coverage.
- Keyword overlap does not establish cannibalization. Examine page roles and query-to-page performance before recommending merges, redirects, or deletion.
- SERP analysis is a dated sample. Name the market and search method; separate observed result types from inferred intent and unmeasured demand. Do not copy competitor claims or treat their wording as the user's capabilities.

## Link graphs and discovery

- Separate navigation, footer, breadcrumb, contextual, and related-product links. Content-zone link classification is not automatically a judgment that the link is editorially contextual.
- Count unique source-page/target-page pairs; image and title anchors to the same product are not two referring pages. Exclude self-links from incoming-page counts.
- Preserve pagination URLs, redirects, and canonical relationships explicitly. Unknown link context stays unknown; provider Markdown is an incomplete link representation.
- An absence in one module does not mean the page is orphaned. An orphan claim needs a credible intended-URL inventory and sufficiently complete site-wide discovery evidence. Prefer 'no observed incoming links in this scope' when completeness is uncertain.
- A lower link count alone is not a defect. Assess commercial importance, navigation paths, relevance, and whether proposed links help compare or act.
- Link guide examples to suitable products and collections; link products to useful decision guides. Do not force a link quota onto every page or prescribe an arbitrary maximum click depth.

## Business facts, credibility, and organic conversion

- Reconcile conflicting values against the owning specification or confirmed business source. Public wording can establish what the site says, not whether a physical claim is true.
- Distinguish estimates, development targets, standard configurations, measured samples, tested claims, and approved order specifications. Record dependencies if approval evidence is unavailable.
- Company profiles, authorship, dates, and case studies should reflect real people and events. Do not invent experience, reviews, measurements, credentials, or logo permissions.
- Publish/review dates must reflect real publication or review. Do not recommend changing dates merely to appear fresh.
- Downloads, worksheets, contact improvements, and additional photographs often benefit buyer decisions. Label their primary mechanism correctly rather than promising rankings.
- Account/profile link recommendations must be conditional unless presence, accuracy, ownership, and authorization are verified. An audit does not authorize submissions or outreach.

## Images, performance, and structured data

- Inspect the whole page: a primary image may precede the H1. Separate primary product media from recommendations and chrome. Count photo variants only when actually observed.
- Missing alt attributes, intentionally empty alt, meaningful content descriptions, and decorative imagery are different cases. Avoid keyword-stuffing alt text or requiring descriptive alt on decorations.
- A PNG is an opportunity to compare encoding and visual quality, not proof the page is slow. A challenge response's byte count is not an asset's byte size.
- Distinguish markup observations, lab tests, and field metrics. Do not claim Core Web Vitals failures or guaranteed savings from source inspection. Do not add high priority/preload to every image or lazy-load an identified above-the-fold LCP image.
- Only remove assets after checking their dependencies and verifying affected user flows. An audit may identify candidates but does not perform removal.
- Parse existing JSON-LD before recommending more. Avoid conflicting schema from multiple providers. Inspect the existing SEO setup before suggesting a plugin.
- Product schema without offers/reviews can be appropriate for a quote-only catalogue. Report rich-result eligibility separately from schema presence/validity, and verify current official requirements. Never invent prices, zero-price offers, stock, GTINs, or ratings.
- Adding material/colour properties can improve descriptive consistency; it does not guarantee a supported search enhancement. FAQ, author, organization, and other schemas likewise require current eligibility and visible factual content.

## Private performance data

- Search Console impressions, position, clicks, and CTR need query/page/date/country/device context. Aggregate averages can conceal different intents. No universal CTR percentage proves a problem.
- An average position of roughly 5-20 is a triage heuristic, not a guaranteed easy opportunity. Consider intent, business value, result layout, and evidence that the page can improve.
- Exported top rows may be incomplete. Do not sum page and query tables together, average averages without valid weights, or claim total coverage from truncated exports.
- Separate successful enquiry events from form starts and button clicks. Verify event definitions before attributing commercial benefit.
- Completion is verified by crawl/markup/functional checks. Outcomes need a suitable later comparison using comparable segments and allowing for seasonality, recrawling, and other changes. Do not create monitoring automations unless requested.
