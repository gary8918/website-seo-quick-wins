"""Normalize saved HTML manifests or provider crawl exports. No network calls."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit


def url_key(value, base=""):
    """Normalize host/scheme and strip fragments; retain path/query distinctions."""
    if not value:
        return None
    try:
        p = urlsplit(urljoin(base, value.strip()))
        if p.scheme.lower() not in {"http", "https"} or not p.hostname:
            return None
        if p.username or p.password:
            return None
        host = p.hostname.lower()
        if ":" in host:
            host = "[" + host + "]"
        if p.port and (p.scheme.lower(), p.port) not in {("http", 80), ("https", 443)}:
            host += ":" + str(p.port)
        return urlunsplit((p.scheme.lower(), host, p.path or "/", p.query, ""))
    except ValueError:
        return None


def schema_nodes(value):
    if isinstance(value, dict):
        if "@type" in value:
            yield value
        for child in value.values():
            yield from schema_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from schema_nodes(child)


def page_type(schemas):
    types = set()
    for node in schema_nodes(schemas):
        value = node["@type"]
        types.update(value if isinstance(value, list) else [value])
    for name, kind in [("Product", "product"), ("Article", "article"),
                       ("BlogPosting", "article"), ("CollectionPage", "collection")]:
        if name in types:
            return kind
    return "unknown"


class PageParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self, base, related_markers=()):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.stack = []
        self.related_markers = set(related_markers) | {"related-products", "related_products", "upsells", "up-sells"}
        self.title = []
        self.meta = []
        self.canonicals = []
        self.headings = []
        self.links = []
        self.images = []
        self.jsonld = []
        self.jsonld_errors = []
        self.anchor = None
        self.heading = None
        self.script = None

    def zone(self):
        tags = [tag for tag, _ in self.stack]
        tokens = {token.lower() for _, attrs in self.stack
                  for token in (attrs.get("class", "") + " " + attrs.get("id", "")).split()}
        if any("breadcrumb" in token for token in tokens):
            return "breadcrumb", "class_heuristic"
        if tokens & self.related_markers or {"related", "products"} <= tokens:
            return "related", "class_heuristic"
        if "nav" in tags:
            return "navigation", "semantic_html"
        if "footer" in tags:
            return "footer", "semantic_html"
        if "main" in tags or "article" in tags:
            return "content", "semantic_html"
        if "header" in tags:
            return "header", "semantic_html"
        return "unclassified", "unknown"

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag not in self.VOID:
            self.stack.append((tag, a))
        zone, basis = self.zone()
        if tag == "base" and a.get("href"):
            self.base = url_key(a["href"], self.base) or self.base
        elif tag == "meta":
            self.meta.append(a)
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(url_key(a.get("href"), self.base))
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.heading = {"level": int(tag[1]), "text": "", "zone": zone}
            self.headings.append(self.heading)
        elif tag == "a":
            self.anchor = {"url": url_key(a.get("href"), self.base), "text": "",
                           "zone": zone, "context_basis": basis, "rel": a.get("rel", "")}
            if self.anchor["url"]:
                self.links.append(self.anchor)
        elif tag == "img":
            self.images.append({"url": url_key(a.get("src"), self.base), "alt": a.get("alt"),
                                "zone": zone, "loading": a.get("loading"),
                                "width": a.get("width"), "height": a.get("height"),
                                "fetchpriority": a.get("fetchpriority"), "srcset": a.get("srcset")})
            if self.anchor and a.get("alt"):
                self.anchor["text"] += " " + a["alt"]
        elif tag == "script":
            self.script = [] if a.get("type", "").lower() == "application/ld+json" else None

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_data(self, data):
        tags = [tag for tag, _ in self.stack]
        if "script" in tags:
            if self.script is not None:
                self.script.append(data)
            return
        if "style" in tags:
            return
        if "title" in tags:
            self.title.append(data)
        if self.anchor:
            self.anchor["text"] += data
        if self.heading:
            self.heading["text"] += data

    def handle_endtag(self, tag):
        if tag == "a":
            self.anchor = None
        if tag.startswith("h") and len(tag) == 2 and tag[1].isdigit():
            self.heading = None
        if tag == "script" and self.script is not None:
            try:
                self.jsonld.append(json.loads("".join(self.script)))
            except (ValueError, TypeError) as exc:
                self.jsonld_errors.append(str(exc))
            self.script = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                self.stack = self.stack[:index]
                break

    def fields(self):
        for item in self.headings + self.links:
            item["text"] = " ".join(item["text"].split())
        return {"title": " ".join("".join(self.title).split()),
                "descriptions": [m.get("content", "") for m in self.meta if m.get("name", "").lower() == "description"],
                "canonicals": self.canonicals,
                "robots": [m.get("content", "") for m in self.meta if m.get("name", "").lower() in {"robots", "googlebot"}],
                "headings": self.headings, "links": self.links, "images": self.images,
                "jsonld": self.jsonld, "jsonld_errors": self.jsonld_errors}


def content_state(row):
    explicit = row.get("content_status")
    if explicit and explicit not in {"ok", "unverified"}:
        return explicit
    title = (row.get("title") or "").strip().lower()
    if re.match(r"^(access denied|just a moment|verify you are human|security verification|attention required|captcha)(\b|[.!])", title):
        return "suspected_challenge"
    return explicit or "unverified"


def collect(data, root, site_url=None, retrieved_at=None):
    run_time = data.get("completedAt")
    if isinstance(data.get("output"), dict):
        data = data["output"]
    is_manifest = "pages" in data
    items = data.get("pages") if is_manifest else data.get("results")
    if not isinstance(items, list):
        raise ValueError("Expected a manifest with pages[] or provider export with results[].")
    site = url_key(site_url or data.get("site_url"))
    if not site:
        raise ValueError("Provide an absolute --site-url or manifest site_url.")
    output = {"schema_version": 1, "site_url": site,
              "normalized_at": datetime.now(timezone.utc).isoformat(),
              "coverage": data.get("coverage", {"mode": "unspecified"}), "pages": [], "limitations": []}
    for item in items:
        meta = item if is_manifest else item.get("metadata", {})
        requested = url_key(meta.get("url") or meta.get("sourceUrl"), site)
        if not requested:
            raise ValueError("Each page needs an absolute or site-relative URL.")
        final = url_key(meta.get("final_url") or meta.get("finalUrl") or requested, requested)
        row = {"url": requested, "final_url": final, "status": meta.get("status", meta.get("statusCode")),
               "retrieved_at": item.get("retrieved_at") or meta.get("retrieved_at") or data.get("retrieved_at") or retrieved_at or run_time,
               "content_status": item.get("content_status") or meta.get("content_status"),
               "x_robots_tag": meta.get("x_robots_tag"), "observed_fields": [],
               "links_complete": False, "images_complete": False}
        html = item.get("html")
        if item.get("html_path"):
            path = (root / item["html_path"]).resolve()
            html = path.read_text(encoding="utf-8-sig")
            row["evidence_file"] = str(path)
        if isinstance(html, str):
            parser = PageParser(final, item.get("related_markers", []))
            parser.feed(html)
            row.update(parser.fields())
            row["observed_fields"] = ["title", "descriptions", "canonicals", "robots", "headings", "links", "images", "jsonld"]
            row["evidence_kind"] = "rendered_html" if item.get("rendered") else "source_html"
            row["snapshot_complete"] = item.get("html_complete", True)
            row["links_complete"] = row["images_complete"] = bool(row["snapshot_complete"])
            if not row["snapshot_complete"]:
                row["observed_fields"] = [key for key in row["observed_fields"] if row.get(key)]
            if not html.strip():
                row["content_status"] = "empty_snapshot"
            row["html_sha256"] = hashlib.sha256(html.encode("utf-8")).hexdigest()
        else:
            row["evidence_kind"] = "provider_metadata_markdown"
            mapping = {"title": "title", "description": "descriptions", "canonicalUrl": "canonicals",
                       "robots": "robots", "headings": "headings", "jsonLd": "jsonld"}
            for source, target in mapping.items():
                if source in meta:
                    value = meta[source]
                    if target in {"descriptions", "robots", "canonicals"}:
                        value = value if isinstance(value, list) else [value] if value else []
                    if target == "canonicals":
                        value = [url_key(v, final) for v in value]
                    row[target] = value
                    row["observed_fields"].append(target)
            row.setdefault("links", [])
            row.setdefault("images", [])
            if isinstance(item.get("markdown"), str):
                markdown = item["markdown"]
                row["markdown_sha256"] = hashlib.sha256(markdown.encode("utf-8")).hexdigest()
                row["observed_fields"] += ["links", "images"]
                for match in re.finditer(r"(!?)\[([^\]\n]*)\]\((https?://[^\s)]+)\)", markdown):
                    marker, label, href = match.groups()
                    if marker:
                        row["images"].append({"url": url_key(href), "alt": label, "zone": "unclassified"})
                    else:
                        row["links"].append({"url": url_key(href), "text": label, "zone": "unclassified", "context_basis": "unknown", "rel": ""})
        row["page_type"] = item.get("page_type") or page_type(row.get("jsonld", []))
        row["content_status"] = content_state(row)
        output["pages"].append(row)
    if any(not p["retrieved_at"] for p in output["pages"]):
        output["limitations"].append("Some observation times are unknown; normalization time does not establish freshness.")
    if any(not p["links_complete"] for p in output["pages"]):
        output["limitations"].append("Some link evidence is incomplete; Markdown links have unknown DOM context.")
    if any(p["evidence_kind"] == "source_html" for p in output["pages"]):
        output["limitations"].append("Source HTML does not establish the complete JavaScript-rendered page.")
    output["limitations"].append("Links and images are observations, not tests of destination/asset availability. No rankings or Google indexing data are inferred.")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--site-url")
    parser.add_argument("--retrieved-at", help="Actual snapshot time if absent in the source; never substitute today's date for an older crawl.")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    result = collect(data, args.input.parent, args.site_url, args.retrieved_at)
    result["input_file"] = str(args.input.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "pages": len(result["pages"]), "limitations": result["limitations"]}))


if __name__ == "__main__":
    main()
