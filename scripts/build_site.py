"""Build the public, bilingual GitHub Pages site with Python's standard library.

Only explicit public assets are copied. No desktop runtime, user data, or secrets
are needed. The published download is pinned independently of unreleased app code.
"""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import re
import shutil
from string import Template
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def build(destination: Path) -> None:
    source = ROOT / "site"
    config = json.loads((source / "config.json").read_text(encoding="utf-8"))
    content = json.loads((source / "content.json").read_text(encoding="utf-8"))
    template = Template((source / "template.html").read_text(encoding="utf-8"))
    base, repo = config["url"], config["repository"]
    assert base.startswith("https://") and base.endswith("/")
    assert repo == "https://github.com/alialsoodani/JABAL-Studio"
    assert re.fullmatch(r"\d+\.\d+\.\d+", config["version"])
    version, channel = config["version"], config["channel"]
    assert channel in ("Beta", "Stable")
    token = config.get("google_site_verification", "")
    assert not token or re.fullmatch(r"[A-Za-z0-9_-]{10,200}", token), "Use only the Google HTML-tag token"
    path = urlparse(base).path
    release = repo + "/releases/tag/v" + version
    download = repo + "/releases/download/v" + version + "/JABAL-Studio-Setup-" + version + "-x64.exe"
    assets = destination / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    verification_file = config.get("google_verification_file", "")
    if verification_file:
        assert re.fullmatch(r"google[0-9a-f]{16}\.html", verification_file), "Use the Google verification filename"
        verification_source = source / verification_file
        assert verification_source.read_bytes().strip() == (
            "google-site-verification: " + verification_file).encode("ascii"), "Keep the Google file unchanged"
        shutil.copy2(verification_source, destination / verification_file)
    for name in ("studio-ar.png", "studio-en.png", "background-ar.png", "background-en.png"):
        shutil.copy2(ROOT / "docs/images" / name, assets / name)
    shutil.copy2(ROOT / "src/jabal/assets/jabal.ico", assets / "jabal.ico")
    shutil.copy2(source / "styles.css", assets / "styles.css")
    for language, strings in content.items():
        assert language in ("ar", "en")
        values = {key: escape(value, quote=True) for key, value in strings.items() if isinstance(value, str)}
        values["compatibility"] = escape(strings["compatibility"].format(
            version=version, channel=channel, size_mb=round(config["installer_bytes"] / 1_000_000)))
        features = "".join(f'<article class="feature"><h3>{escape(title)}</h3><p>{escape(text)}</p></article>'
                           for title, text in strings["features"])
        steps = "".join(f'<li><h3>{escape(title)}</h3><p>{escape(text)}</p></li>' for title, text in strings["steps"])
        faq = "".join(f'<details><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>'
                       for question, answer in strings["faq"])
        other = "en" if language == "ar" else "ar"
        values.update(
            language=language, direction="rtl" if language == "ar" else "ltr", path=path,
            other_language_code=other, other_direction="ltr" if other == "en" else "rtl",
            canonical=base + ("en/" if language == "en" else ""),
            arabic_url=base, english_url=base + "en/", other_url=path + ("en/" if other == "en" else ""),
            home=path + ("en/" if language == "en" else ""), share_image=base + "assets/studio-" + language + ".png",
            version=version, channel=channel, download_url=download, repository=repo,
            release_url=release, stable_url=repo + "/releases/tag/v0.5.0", checksum_url=download + ".sha256",
            guide_url=repo + "#readme", privacy_url=repo + "/blob/main/PRIVACY.md", issues_url=repo + "/issues",
            navigation_label="التنقل الرئيسي" if language == "ar" else "Main navigation",
            beta_label="عن النسخة التجريبية" if language == "ar" else "About the beta",
            local_label="خصوصية الصوت" if language == "ar" else "Audio privacy",
            version_label="الإصدار المتاح للتنزيل" if language == "ar" else "Available download",
            features=features, steps=steps, faq=faq,
            verification=f'<meta name="google-site-verification" content="{escape(token, quote=True)}">' if token else "",
        )
        output = destination / ("en" if language == "en" else "")
        output.mkdir(parents=True, exist_ok=True)
        (output / "index.html").write_text(template.substitute(values), encoding="utf-8")
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    sitemap = ET.Element("{" + namespace + "}urlset")
    for address in (base, base + "en/"):
        entry = ET.SubElement(sitemap, "{" + namespace + "}url")
        ET.SubElement(entry, "{" + namespace + "}loc").text = address
    ET.ElementTree(sitemap).write(destination / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (destination / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built Arabic/English public pages in {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/pages/JABAL-Studio")
    build(parser.parse_args().output.resolve())
