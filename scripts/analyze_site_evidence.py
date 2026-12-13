"""Produce scoped observations from normalized evidence; never assign SEO scores."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from collect_site_evidence import schema_nodes, url_key


def usable(page):
    status = page.get("status")
    response_ok = (isinstance(status, int) and 200 <= status < 300) or (status is None and page.get("content_status") == "ok")
    return (response_ok
            and page.get("content_status") in {"ok", "unverified"}
            and bool(page.get("observed_fields")))


def snapshot_rank(page):
    try:
        moment = datetime.fromisoformat((page.get("retrieved_at") or "").replace("Z", "+00:00"))
        timestamp = moment.timestamp() if moment.tzinfo else 0
    except ValueError:
        timestamp = 0
    return timestamp, usable(page), len(page.get("observed_fields", [])), page.get("links_complete", False)


def exclusion_reason(page, hosts):
    if urlsplit(page["final_url"]).netloc not in hosts:
        return "outside_audited_hosts"
    if page.get("content_status") not in {"ok", "unverified"}:
        return "content_status:" + str(page.get("content_status"))
    if page.get("status") is None and page.get("content_status") != "ok":
        return "unknown_http_status_and_unverified_content"
    if not page.get("observed_fields"):
        return "no_analyzable_fields"
    return "http_status:" + str(page.get("status"))


def analyze(data):
    if data.get("schema_version") != 1:
        raise ValueError("Expected normalized evidence schema_version 1.")
    site = data["site_url"]
    requested_groups = defaultdict(list)
    for page in data["pages"]:
        requested_groups[page["url"]].append(page)
    current_records = [max(values, key=snapshot_rank) for values in requested_groups.values()]
    root = next((p for p in sorted(current_records, key=snapshot_rank, reverse=True)
                 if p["url"] == url_key(site) and usable(p)), None)
    effective_site = root["final_url"] if root else site
    hosts = {urlsplit(site).netloc, urlsplit(effective_site).netloc}
    grouped = defaultdict(list)
    for page in current_records:
        grouped[page["final_url"]].append(page)
    # Prefer newer dated observations, then successful/richer captures at the same time.
    pages = [max(values, key=snapshot_rank)
             for values in grouped.values()]
    good = [p for p in pages if usable(p) and urlsplit(p["final_url"]).netloc in hosts]
    observed = {p["final_url"] for p in good}
    aliases = {p["url"]: p["final_url"] for p in current_records if usable(p)}
    report = {"schema_version": 1, "site_url": site, "effective_site_url": effective_site, "scope": data.get("coverage", {}),
              "coverage": {"input_records": len(data["pages"]), "unique_final_urls": len(pages),
                           "analyzable_same_host_pages": len(good),
                           "http_status_counts_among_analyzable": dict(Counter(str(p["status"]) if p.get("status") is not None else "unknown" for p in good)),
                           "query_urls_among_analyzable": sum(bool(urlsplit(p["final_url"]).query) for p in good),
                           "page_types": dict(Counter(p.get("page_type", "unknown") for p in good)),
                           "excluded_records": [{"url": p["url"], "status": p.get("status"), "content_status": p.get("content_status"), "reason": exclusion_reason(p, hosts)}
                                                for p in pages if p not in good],
                           "duplicate_final_url_records": {u: len(v) for u, v in grouped.items() if len(v) > 1}},
              "observations": {}, "pages": [], "limitations": list(data.get("limitations", []))}
    report["coverage"]["duplicate_requested_url_records"] = {u: len(v) for u, v in requested_groups.items() if len(v) > 1}
    checks = defaultdict(list)
    titles, descriptions, endings = defaultdict(list), defaultdict(list), defaultdict(list)
    incoming = defaultdict(lambda: defaultdict(set))
    edges = set()
    for p in good:
        url = p["final_url"]
        fields = set(p["observed_fields"])
        desc = p.get("descriptions", []) or []
        canonicals = p.get("canonicals", []) or []
        robots = " ".join(p.get("robots", []) or []) + " " + (p.get("x_robots_tag") or "")
        title = p.get("title") or ""
        if "title" in fields:
            if not title.strip():
                checks["missing_observed_title"].append(url)
            else:
                titles[title].append(url)
        if "descriptions" in fields:
            if not any(desc):
                checks["missing_observed_description"].append(url)
            elif len(desc) > 1:
                checks["multiple_descriptions"].append(url)
            if len(desc) == 1 and desc[0]:
                descriptions[desc[0]].append(url)
                tokens = desc[0].split()
                if len(tokens) >= 12:
                    endings[" ".join(tokens[-12:])].append(url)
        if "canonicals" in fields:
            if len(canonicals) != 1 or not canonicals[0]:
                checks["missing_or_multiple_canonicals"].append({"url": url, "values": canonicals})
            elif canonicals[0] != url:
                checks["different_declared_canonical"].append({"url": url, "canonical": canonicals[0]})
        if "noindex" in robots.lower():
            checks["observed_noindex"].append(url)
        h1 = [h for h in p.get("headings", []) or [] if h.get("level") == 1]
        if "headings" in fields and len(h1) != 1:
            checks["h1_count_for_review"].append({"url": url, "count": len(h1)})
        for error in p.get("jsonld_errors", []):
            checks["jsonld_parse_errors"].append({"url": url, "error": error})
        for node in schema_nodes(p.get("jsonld", [])):
            types = node["@type"] if isinstance(node["@type"], list) else [node["@type"]]
            if "Product" in types and not any(key in node for key in ("offers", "review", "aggregateRating")):
                checks["product_nodes_without_offer_or_review_for_eligibility_review"].append({"url": url, "node_id": node.get("@id")})
        for link in p.get("links", []):
            target = url_key(link.get("url"), url)
            target = aliases.get(target, target)
            if not target or urlsplit(target).netloc not in hosts or target == url:
                continue
            zone = link.get("zone", "unclassified")
            edges.add((url, target, zone))
            incoming[target][zone].add(url)
        report["pages"].append({"url": url, "retrieved_at": p.get("retrieved_at"),
                                "http_status": p.get("status"), "content_status": p.get("content_status"),
                                "page_type": p.get("page_type"), "observed_fields": sorted(fields),
                                "links_complete_in_snapshot": p.get("links_complete", False),
                                "title": title, "descriptions": desc, "canonicals": canonicals,
                                "image_count_observed": len(p.get("images", [])),
                                "images_complete_in_snapshot": p.get("images_complete", False),
                                "images_without_alt_attribute": [i.get("url") for i in p.get("images", []) if i.get("alt") is None],
                                "images_with_empty_alt_for_context_review": [i.get("url") for i in p.get("images", []) if i.get("alt") == ""]})
    checks["duplicate_title_groups_for_review"] = [{"value": k, "urls": v} for k, v in titles.items() if len(v) > 1]
    checks["duplicate_description_groups_for_review"] = [{"value": k, "urls": v} for k, v in descriptions.items() if len(v) > 1]
    checks["shared_description_endings_for_review"] = [{"ending": k, "urls": v} for k, v in endings.items() if len(v) >= 3]
    report["observations"] = dict(checks)
    report["link_graph"] = {"unique_source_target_pairs": len({(s, t) for s, t, _ in edges}),
                            "edges_by_zone": dict(Counter(zone for _, _, zone in edges)),
                            "incoming_sources": {target: {zone: sorted(sources) for zone, sources in zones.items()} for target, zones in sorted(incoming.items())},
                            "no_observed_incoming_links": sorted(u for u in observed if u not in {url_key(site), url_key(effective_site)} and u not in incoming)}
    expected = {key for u in data.get("coverage", {}).get("sitemap_urls", []) if (key := url_key(u, site))}
    if expected:
        successful_requested = {p["url"] for p in current_records if usable(p)}
        report["coverage"]["sitemap"] = {"expected": len(expected), "successfully_retrieved_requested_urls": len(expected & successful_requested),
                                           "verified_2xx_requested_urls": len(expected & {p["url"] for p in current_records if usable(p) and isinstance(p.get("status"), int)}),
                                           "not_successfully_retrieved": sorted(expected - successful_requested)}
    report["limitations"] += [
        "Observations require interpretation: intentional noindex, canonical relationships and repeated pagination metadata are not automatic defects.",
        "Graph counts unique pages, retains pagination, removes fragments/self-links, resolves observed redirects, and does not collapse declared canonicals.",
        "No observed incoming links is not proof of orphaning. Link zones based on class names are heuristics; content-zone links are not necessarily editorial endorsements.",
        "A Product node without offers/reviews may suit a quote-only catalogue; it is not labeled invalid. Confirm current rich-result rules separately.",
        "Missing fields in incomplete exports are unknown. Source HTML may omit client-rendered content. No SEO priorities or performance outcomes are computed."]
    if any(len(v) > 1 for v in list(grouped.values()) + list(requested_groups.values())):
        report["limitations"].append("Duplicate snapshots prefer a newer known timestamp, then success/field coverage at the same time. Unknown/ambiguous dates or conflicting captures require manual review.")
    if any(p.get("status") is None for p in good):
        report["limitations"].append("Explicitly successful content snapshots can be analyzed with unknown HTTP status; this is not evidence of a 200 response or successful Googlebot access.")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = analyze(json.loads(args.input.read_text(encoding="utf-8-sig")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "coverage": result["coverage"]}))


if __name__ == "__main__":
    main()
