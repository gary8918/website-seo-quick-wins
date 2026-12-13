"""Offline regressions for audit interpretations and evidence boundaries."""
import tempfile
import unittest
from pathlib import Path

from collect_site_evidence import collect, url_key
from analyze_site_evidence import analyze


BASE = "https://example.com/"


def document(path="", title="Basket", description="Basket details", body="", canonical=None, robots=""):
    url = BASE + path
    return (f'<html><head><title>{title}</title><meta name="description" content="{description}">'
            f'<link rel="canonical" href="{canonical or url}"><meta name="robots" content="{robots}">'
            f'</head><body><main><h1>{title}</h1>{body}</main></body></html>')


def manifest(pages, **coverage):
    return {"site_url": BASE, "retrieved_at": "2026-12-01T10:00:00Z", "coverage": coverage or {"mode": "sampled"},
            "pages": [{"url": BASE + path, "status": 200, "html": html, **extra}
                      for path, html, extra in pages]}


def run(data):
    return analyze(collect(data, Path("."), site_url=BASE))


class EvidenceTests(unittest.TestCase):
    def test_healthy_metadata_has_no_absence_observations(self):
        report = run(manifest([("", document(), {})]))
        self.assertEqual(report["coverage"]["analyzable_same_host_pages"], 1)
        self.assertFalse(report["observations"].get("missing_observed_title"))
        self.assertFalse(report["observations"].get("missing_or_multiple_canonicals"))
        self.assertNotIn("seo_score", report)

    def test_challenges_errors_unknown_status_and_empty_content_are_excluded(self):
        data = manifest([("", document(), {}), ("blocked/", document(title="Just a moment..."), {}),
                         ("error/", document(), {"status": 403}),
                         ("unknown/", document(), {"status": None}), ("empty/", "", {})])
        report = run(data)
        self.assertEqual(report["coverage"]["analyzable_same_host_pages"], 1)
        self.assertEqual(len(report["coverage"]["excluded_records"]), 4)
        self.assertTrue(all(p["reason"] for p in report["coverage"]["excluded_records"]))

    def test_partial_provider_export_does_not_invent_missing_tags(self):
        report = run({"results": [{"metadata": {"url": BASE, "statusCode": 200, "title": "Known title"}, "markdown": "[Product](https://example.com/p/)"}]})
        self.assertFalse(report["observations"].get("missing_observed_description"))
        self.assertFalse(report["observations"].get("missing_or_multiple_canonicals"))
        self.assertEqual(report["link_graph"]["edges_by_zone"], {"unclassified": 1})
        self.assertFalse(report["pages"][0]["links_complete_in_snapshot"])
        self.assertIsNone(report["pages"][0]["retrieved_at"])

    def test_html_fragment_does_not_prove_missing_head(self):
        report = run(manifest([("", '<main><h1>Known title</h1></main>', {"html_complete": False})]))
        self.assertFalse(report["observations"].get("missing_observed_title"))
        self.assertFalse(report["observations"].get("missing_observed_description"))
        self.assertFalse(report["pages"][0]["links_complete_in_snapshot"])

    def test_links_keep_zones_deduplicate_anchors_and_ignore_self_fragments(self):
        source = document(body='<nav><a href="/p/">Product</a><a href="/p/"><img src="/p.jpg" alt="Basket"></a></nav>'
                               '<a href="#details">Self</a><section class="related products"><a href="/q/">Other</a></section>'
                               '<footer><a href="/p/">Product</a></footer>')
        report = run(manifest([("", source, {}), ("p/", document("p/"), {}), ("q/", document("q/"), {})]))
        graph = report["link_graph"]
        self.assertEqual(graph["unique_source_target_pairs"], 2)
        self.assertEqual(graph["incoming_sources"][BASE + "p/"]["navigation"], [BASE])
        self.assertEqual(graph["incoming_sources"][BASE + "q/"]["related"], [BASE])
        self.assertEqual(graph["no_observed_incoming_links"], [])

    def test_pagination_canonical_and_intentional_noindex_are_observations(self):
        report = run(manifest([("catalog/", document("catalog/"), {}),
                               ("catalog/?page=2", document("catalog/?page=2"), {}),
                               ("catalog/?sort=name", document(canonical=BASE+"catalog/", robots="noindex,follow"), {})]))
        self.assertEqual(report["coverage"]["query_urls_among_analyzable"], 2)
        self.assertEqual(len(report["observations"]["different_declared_canonical"]), 1)
        self.assertEqual(len(report["observations"]["duplicate_title_groups_for_review"]), 1)
        self.assertEqual(report["observations"]["observed_noindex"], [BASE + "catalog/?sort=name"])

    def test_quote_only_product_and_malformed_jsonld_are_distinct(self):
        html = document(body='<script type="application/ld+json">{"@type":"Product","name":"Basket"}</script>'
                             '<script type="application/ld+json">not json</script>')
        report = run(manifest([("", html, {})]))
        self.assertEqual(report["coverage"]["page_types"], {"product": 1})
        self.assertEqual(len(report["observations"]["jsonld_parse_errors"]), 1)
        self.assertEqual(len(report["observations"]["product_nodes_without_offer_or_review_for_eligibility_review"]), 1)

    def test_shared_suffix_is_not_an_identical_description(self):
        suffix = "View body and overall dimensions interior size materials contents load weight and export carton details."
        report = run(manifest([(str(i)+"/", document(str(i)+"/", description=f"Product {i}. " + suffix), {}) for i in range(3)]))
        self.assertEqual(report["observations"]["duplicate_description_groups_for_review"], [])
        self.assertEqual(len(report["observations"]["shared_description_endings_for_review"]), 1)

    def test_primary_image_before_heading_and_empty_alt(self):
        html = '<main><img src="/hero.jpg" alt="Basket"><h1>Basket</h1><img src="/decor.svg" alt=""><img src="/detail.jpg"></main>'
        report = run(manifest([("", html, {})]))
        page = report["pages"][0]
        self.assertEqual(page["image_count_observed"], 3)
        self.assertEqual(page["images_without_alt_attribute"], [BASE+"detail.jpg"])
        self.assertEqual(page["images_with_empty_alt_for_context_review"], [BASE+"decor.svg"])

    def test_failed_sitemap_page_not_counted_as_success(self):
        report = run(manifest([("", document(), {}), ("failed/", document(), {"status": 403})],
                              mode="partial", sitemap_urls=[BASE, BASE+"failed/", BASE+"not-fetched/"]))
        self.assertEqual(report["coverage"]["sitemap"]["expected"], 3)
        self.assertEqual(report["coverage"]["sitemap"]["successfully_retrieved_requested_urls"], 1)

    def test_multiple_snapshots_resolve_redirect_without_double_counting(self):
        report = run(manifest([("", document(body='<a href="/old/">Product</a>'), {}),
                               ("old/", document("new/"), {"final_url": BASE+"new/"}),
                               ("new/", document("new/"), {})]))
        self.assertEqual(report["coverage"]["unique_final_urls"], 2)
        self.assertEqual(report["link_graph"]["incoming_sources"][BASE+"new/"]["content"], [BASE])

    def test_saved_file_preserves_observation_date(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"page.html").write_text(document(), encoding="utf-8")
            data = {"site_url": BASE, "retrieved_at": "2020-01-01T00:00:00Z", "pages": [{"url": BASE, "status": 200, "html_path": "page.html"}]}
            evidence = collect(data, root)
            self.assertEqual(evidence["pages"][0]["retrieved_at"], "2020-01-01T00:00:00Z")
            self.assertEqual(len(evidence["pages"][0]["html_sha256"]), 64)

    def test_www_root_redirect_establishes_audited_host(self):
        report = run(manifest([("", document(canonical="https://www.example.com/", body='<a href="/p/">Product</a>'),
                               {"final_url": "https://www.example.com/"}),
                              ("p/", document(canonical="https://www.example.com/p/"),
                               {"final_url": "https://www.example.com/p/"})]))
        self.assertEqual(report["coverage"]["analyzable_same_host_pages"], 2)
        self.assertEqual(report["effective_site_url"], "https://www.example.com/")
        self.assertEqual(report["link_graph"]["no_observed_incoming_links"], [])

    def test_newer_known_snapshot_wins_over_an_old_snapshot(self):
        report = run(manifest([("", document(title="Old"), {"retrieved_at": "2020-01-01T00:00:00Z"}),
                              ("", document(title="New"), {"retrieved_at": "2026-12-01T10:00:00Z"})]))
        self.assertEqual(report["pages"][0]["title"], "New")

    def test_known_content_with_unknown_http_is_analyzed_without_inventing_status(self):
        report = run(manifest([("", document(), {"status": None, "content_status": "ok"})], sitemap_urls=[BASE]))
        self.assertEqual(report["coverage"]["analyzable_same_host_pages"], 1)
        self.assertEqual(report["coverage"]["http_status_counts_among_analyzable"], {"unknown": 1})
        self.assertIsNone(report["pages"][0]["http_status"])
        self.assertEqual(report["coverage"]["sitemap"]["verified_2xx_requested_urls"], 0)

    def test_newer_failed_snapshot_does_not_silently_fall_back_to_old_success(self):
        report = run(manifest([("", document(title="Old"), {"retrieved_at": "2020-01-01T00:00:00Z"}),
                              ("", document(title="Access denied"), {"status": 403, "retrieved_at": "2026-12-01T10:00:00Z"})], sitemap_urls=[BASE]))
        self.assertEqual(report["coverage"]["analyzable_same_host_pages"], 0)
        self.assertEqual(report["coverage"]["sitemap"]["successfully_retrieved_requested_urls"], 0)

    def test_url_normalization_preserves_semantic_differences(self):
        self.assertEqual(url_key("https://EXAMPLE.COM:443/P/?b=2&a=1#part"), BASE+"P/?b=2&a=1")
        self.assertNotEqual(url_key(BASE+"p"), url_key(BASE+"p/"))
        self.assertIsNone(url_key("mailto:test@example.com"))
        self.assertIsNone(url_key("https://user:secret@example.com/"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
