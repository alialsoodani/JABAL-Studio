"""Check the generated site's discoverability, local navigation and public scope."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = set()
        self.text = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append((tag, attrs))
        if "id" in attrs:
            assert attrs["id"] not in self.ids, "Duplicate document ID"
            self.ids.add(attrs["id"])

    def handle_data(self, data):
        self.text.append(data)


def check(root: Path):
    config = json.loads((ROOT / "site/config.json").read_text(encoding="utf-8"))
    base = config["url"]
    prefix = urlparse(base).path
    for language, relative in (("ar", "index.html"), ("en", "en/index.html")):
        page = Page()
        data = (root / relative).read_text(encoding="utf-8")
        page.feed(data)
        tags = page.tags
        html = next(a for t, a in tags if t == "html")
        assert html["lang"] == language and html["dir"] == ("rtl" if language == "ar" else "ltr")
        assert sum(t == "h1" for t, a in tags) == 1
        assert "جبل ستوديو" in data and "JABAL Studio" in data
        assert not any(t == "script" for t, a in tags), "Content must work without client JavaScript"
        assert not any(t in ("form", "input", "iframe") for t, a in tags), "No audio collection or embedded trackers"
        meta = {a.get("name", a.get("property")): a.get("content") for t, a in tags if t == "meta"}
        assert 50 <= len(meta["description"]) <= 250
        assert "noindex" not in meta["robots"] and "nofollow" not in meta["robots"]
        assert meta["viewport"] == "width=device-width, initial-scale=1"
        assert meta["og:url"] == base + ("en/" if language == "en" else "")
        alternate = {a.get("hreflang"): a["href"] for t, a in tags if t == "link" and a.get("rel") == "alternate"}
        assert alternate == {"ar": base, "en": base + "en/", "x-default": base}
        assert next(a["href"] for t, a in tags if t == "link" and a.get("rel") == "canonical") == meta["og:url"]
        for tag, a in tags:
            if tag == "img":
                assert "alt" in a and "width" in a and "height" in a
            target = a.get("href") if tag in ("a", "link") else a.get("src") if tag == "img" else None
            if not target: continue
            parsed = urlparse(target)
            if parsed.scheme: continue
            if target.startswith("#"):
                assert target[1:] in page.ids, target
                continue
            assert parsed.path.startswith(prefix), target
            local = root / unquote(parsed.path[len(prefix):])
            if local.is_dir(): local /= "index.html"
            assert local.is_file(), target
        assert config["version"] in data and config["channel"] in data
        assert ("تجريبية" in data if language == "ar" else "experimental" in data)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [item.text for item in ET.parse(root / "sitemap.xml").findall("s:url/s:loc", ns)]
    assert locations == [base, base + "en/"]
    files = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
    expected_files = {"index.html", "en/index.html", "sitemap.xml", ".nojekyll",
                         "assets/styles.css", "assets/jabal.ico", "assets/studio-ar.png", "assets/studio-en.png",
                         "assets/background-ar.png", "assets/background-en.png"}
    verification_file = config.get("google_verification_file", "")
    if verification_file:
        assert re.fullmatch(r"google[0-9a-f]{16}\.html", verification_file)
        verification_data = (root / verification_file).read_bytes()
        assert verification_data == (ROOT / "site" / verification_file).read_bytes(), "Google verification file changed"
        assert verification_data.strip() == ("google-site-verification: " + verification_file).encode("ascii")
        expected_files.add(verification_file)
    assert set(files) == expected_files, files
    print("Verified both languages, canonical/hreflang, descriptions, sitemap, navigation, assets and public-only output")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "build/pages/JABAL-Studio")
    check(parser.parse_args().root.resolve())
