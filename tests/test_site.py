from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROJECT_URLS = {
    "https://github.com/Bacuchito/Anime-Play",
    "https://github.com/Bacuchito/Docker-ts-app",
    "https://github.com/Bacuchito/Olena-Web",
    "https://github.com/Bacuchito/uptime-monitor",
    "https://github.com/Bacuchito/Ubung-b2",
}
LIVE_DEMO_URLS = {
    "https://bacuchito.github.io/Olena-Web/",
    "https://bacuchito.github.io/Ubung-b2/",
}
SECTION_IDS = {"overview", "projects", "about", "stack", "contact"}
PROJECT_IMAGE_FILES = {
    "anime-play.webp",
    "docker-ts-app.webp",
    "github-repositories.webp",
    "olena-web.webp",
    "ubung-b2.webp",
    "uptime-monitor.webp",
}
PUBLIC_CV = "assets/cv/lebenslauf-sergio-lattke.pdf"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[str] = []
        self.attrs: list[tuple[str, dict[str, str | None]]] = []
        self.ids: set[str] = set()
        self.id_list: list[str] = []
        self.hrefs: list[str] = []
        self.anchors: list[dict[str, object]] = []
        self.open_anchors: list[dict[str, object]] = []
        self.images: list[dict[str, str | None]] = []
        self.metas: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []
        self.scripts = 0
        self.styles = 0
        self.stacks: list[str] = []
        self.h1_text: list[str] = []
        self.html_lang: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        self.tags.append(tag)
        self.attrs.append((tag, data))
        if "id" in data and data["id"]:
            self.ids.add(data["id"])
            self.id_list.append(data["id"])
        if tag == "a":
            anchor = {"attrs": data, "text_parts": []}
            self.anchors.append(anchor)
            self.open_anchors.append(anchor)
        if tag == "a" and data.get("href") is not None:
            self.hrefs.append(data["href"] or "")
        if tag == "img":
            self.images.append(data)
        if tag == "meta":
            self.metas.append(data)
        if tag == "link":
            self.links.append(data)
        if tag == "script":
            self.scripts += 1
        if tag == "style":
            self.styles += 1
        if tag == "html":
            self.html_lang = data.get("lang")
        self.stacks.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.open_anchors:
            self.open_anchors.pop()
        if tag in self.stacks:
            self.stacks = self.stacks[: len(self.stacks) - 1 - self.stacks[::-1].index(tag)]

    def handle_data(self, data: str) -> None:
        if "h1" in self.stacks:
            self.h1_text.append(data)
        for anchor in self.open_anchors:
            text_parts = anchor["text_parts"]
            assert isinstance(text_parts, list)
            text_parts.append(data)


def parse(relative_path: str) -> PageParser:
    parser = PageParser()
    parser.feed((ROOT / relative_path).read_text(encoding="utf-8"))
    parser.close()
    return parser


class SiteStructureTests(unittest.TestCase):
    def test_required_deliverables_exist(self) -> None:
        for relative_path in (
            "index.html",
            "de/index.html",
            "assets/styles.css",
            "assets/avatar.png",
            "assets/favicon.svg",
            PUBLIC_CV,
            "assets/projects/provenance.json",
            "404.html",
            ".nojekyll",
        ):
            with self.subTest(path=relative_path):
                self.assertTrue((ROOT / relative_path).is_file(), relative_path)
        for image_name in PROJECT_IMAGE_FILES:
            with self.subTest(path=image_name):
                self.assertTrue((ROOT / "assets" / "projects" / image_name).is_file(), image_name)

    def test_english_page_is_complete(self) -> None:
        page = parse("index.html")
        self.assertEqual(page.html_lang, "en")
        self.assertEqual(page.tags.count("h1"), 1)
        self.assertEqual(page.tags.count("main"), 1)
        self.assertIn("Sergio Lattke", "".join(page.h1_text))
        for section_id in SECTION_IDS:
            self.assertIn(section_id, page.ids)
        self.assertTrue(PROJECT_URLS.issubset(set(page.hrefs)))
        self.assertTrue(LIVE_DEMO_URLS.issubset(set(page.hrefs)))

    def test_german_page_is_complete(self) -> None:
        page = parse("de/index.html")
        self.assertEqual(page.html_lang, "de")
        self.assertEqual(page.tags.count("h1"), 1)
        self.assertEqual(page.tags.count("main"), 1)
        self.assertIn("Sergio Lattke", "".join(page.h1_text))
        for section_id in SECTION_IDS:
            self.assertIn(section_id, page.ids)
        for project_url in PROJECT_URLS:
            self.assertIn(project_url, page.hrefs)
        for demo_url in LIVE_DEMO_URLS:
            self.assertIn(demo_url, page.hrefs)

    def test_language_versions_link_to_each_other(self) -> None:
        self.assertIn("de/", parse("index.html").hrefs)
        self.assertIn("../", parse("de/index.html").hrefs)

    def test_every_page_has_a_single_h1_and_five_project_cards(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            with self.subTest(path=relative_path):
                page = parse(relative_path)
                cards = sum(1 for tag, attrs in page.attrs if tag == "article" and "repo-card" in (attrs.get("class") or ""))
                self.assertEqual(cards, 5)
                self.assertEqual(page.tags.count("h1"), 1)

    def test_links_have_accessible_names_and_ids_are_unique(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            self.assertEqual(len(page.id_list), len(set(page.id_list)), "duplicate ids")
            self.assertGreater(len(page.anchors), 10)
            for index, anchor in enumerate(page.anchors):
                attrs = anchor["attrs"]
                text_parts = anchor["text_parts"]
                assert isinstance(attrs, dict)
                assert isinstance(text_parts, list)
                name = (attrs.get("aria-label") or "".join(text_parts)).strip()
                with self.subTest(page=relative_path, link=index):
                    self.assertTrue(name, "anchor has no accessible name")

    def test_landmarks_are_present(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            with self.subTest(page=relative_path):
                self.assertEqual(page.tags.count("header"), 1)
                self.assertEqual(page.tags.count("main"), 1)
                self.assertEqual(page.tags.count("footer"), 1)
                self.assertGreaterEqual(page.tags.count("nav"), 2)

    def test_local_links_and_assets_resolve(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            page_dir = (ROOT / relative_path).parent
            for tag, data in page.attrs:
                for attribute in ("href", "src"):
                    value = data.get(attribute)
                    if not value or value.startswith(("#", "mailto:", "https://", "http://")):
                        continue
                    target = (page_dir / value).resolve()
                    with self.subTest(page=relative_path, attribute=attribute, value=value):
                        self.assertTrue(target.exists(), f"{value} does not resolve from {relative_path}")

    def test_anchor_links_resolve_on_the_same_page(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            for href in page.hrefs:
                if href.startswith("#"):
                    with self.subTest(page=relative_path, href=href):
                        self.assertIn(href[1:], page.ids)

    def test_external_links_are_safe_and_expected(self) -> None:
        allowed_external = PROJECT_URLS | LIVE_DEMO_URLS | {
            "https://github.com/Bacuchito",
            "https://github.com/Bacuchito?tab=repositories",
            "https://github.com/Bacuchito/bacuchito.github.io",
        }
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            for href in page.hrefs:
                if href.startswith(("https://", "http://")):
                    with self.subTest(page=relative_path, href=href):
                        self.assertTrue(href.startswith("https://"), "plain HTTP link found")
                        self.assertIn(href.split("#", 1)[0].rstrip("/"), {url.rstrip("/") for url in allowed_external})
            for tag, attrs in page.attrs:
                if attrs.get("target") == "_blank":
                    rel = (attrs.get("rel") or "").split()
                    self.assertTrue({"noopener", "noreferrer"}.issubset(rel), "unsafe target=_blank link")

    def test_metadata_and_security_policy(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            metas = {meta.get("name") or meta.get("http-equiv"): meta for meta in page.metas if meta}
            self.assertIn("description", metas)
            self.assertTrue((metas.get("description") or {}).get("content"))
            self.assertIn("Content-Security-Policy", metas)
            self.assertIn("default-src 'none'", (metas["Content-Security-Policy"].get("content") or ""))
            self.assertIn("style-src 'self'", (metas["Content-Security-Policy"].get("content") or ""))
            self.assertEqual(page.scripts, 0, "no inline scripts are allowed on this static site")

    def test_each_project_card_has_a_reference_image(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            html = (ROOT / relative_path).read_text(encoding="utf-8")
            articles = re.findall(r'<article class="repo-card">(.*?)</article>', html, flags=re.S)
            self.assertEqual(len(articles), 5)
            for article in articles:
                media = re.search(r'<div class="repo-card__media">\s*<img\s+([^>]+)>', article)
                self.assertIsNotNone(media, "project card without a media image")
                attributes = media.group(1)
                self.assertRegex(attributes, r'src="(?:\.\./)?assets/projects/[^"]+\.webp"')
                self.assertRegex(attributes, r'alt="[^"]+"')
                self.assertRegex(attributes, r'width="1280"')
                self.assertRegex(attributes, r'height="720"')
            self.assertEqual(html.count('class="repo-card__media"'), 6)
            self.assertRegex(
                html,
                r'<a class="repo-card repo-card--all"[^>]*>\s*<div class="repo-card__media">\s*<img\s+[^>]*src="(?:\.\./)?assets/projects/github-repositories\.webp"',
            )

    def test_contact_email_is_current(self) -> None:
        email = "sergiolattke@gmail.com"
        for relative_path in ("index.html", "de/index.html"):
            html = (ROOT / relative_path).read_text(encoding="utf-8")
            mailtos = re.findall(r'href="mailto:([^"]+)"', html)
            self.assertGreaterEqual(html.count(f'href="mailto:{email}"'), 4)
            self.assertIn(f">{email}</a>", html)
            self.assertEqual(set(mailtos), {email})

    def test_public_cv_is_linked(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            links = [href for href in page.hrefs if href.endswith(PUBLIC_CV)]
            self.assertEqual(len(links), 2)

    def test_language_levels_are_current(self) -> None:
        expected = {
            "index.html": "Spanish (native), English (fluent), German (B2)",
            "de/index.html": "Spanisch (Muttersprache), Englisch (fließend), Deutsch (B2)",
        }
        for relative_path, phrase in expected.items():
            html = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn(phrase, html)
            self.assertNotIn("B2 in preparation", html)
            self.assertNotIn("B2-Vorbereitung", html)

    def test_dark_theme_is_forced(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            metas = {meta.get("name") or meta.get("http-equiv"): meta for meta in page.metas if meta}
            self.assertEqual((metas.get("color-scheme") or {}).get("content"), "dark")
        css = (ROOT / "assets" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("color-scheme: dark", css)
        self.assertNotIn("prefers-color-scheme", css)

    def test_language_metadata_is_complete(self) -> None:
        for relative_path, canonical in (
            ("index.html", "https://bacuchito.github.io/"),
            ("de/index.html", "https://bacuchito.github.io/de/"),
        ):
            page = parse(relative_path)
            canonical_links = [link for link in page.links if link.get("rel") == "canonical"]
            self.assertEqual([link.get("href") for link in canonical_links], [canonical])
            alternates = {
                link.get("hreflang"): link.get("href")
                for link in page.links
                if link.get("rel") == "alternate"
            }
            self.assertEqual(
                alternates,
                {
                    "en": "https://bacuchito.github.io/",
                    "de": "https://bacuchito.github.io/de/",
                    "x-default": "https://bacuchito.github.io/",
                },
            )

    def test_images_are_local_and_have_alt_text(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            self.assertGreaterEqual(len(page.images), 1)
            for image in page.images:
                self.assertTrue(image.get("src", "").startswith(("assets/", "../assets/")))
                self.assertTrue(image.get("alt", "").strip())
                self.assertTrue(image.get("width"))
                self.assertTrue(image.get("height"))

    def test_no_inline_styles_or_event_handlers(self) -> None:
        for relative_path in ("index.html", "de/index.html"):
            page = parse(relative_path)
            self.assertEqual(page.styles, 0, "move styles to the shared stylesheet")
            for tag, attrs in page.attrs:
                with self.subTest(page=relative_path, tag=tag):
                    self.assertNotIn("style", attrs)
                    self.assertFalse(any(key.startswith("on") for key in attrs), "event handler attribute found")


if __name__ == "__main__":
    unittest.main()
