import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import build


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("src", "href") and value.startswith("/"):
                path = build.OUT / urlsplit(value).path.lstrip("/")
                if not path.exists():
                    raise AssertionError(path)


class Gallery(unittest.TestCase):
    def test_pages(self):
        for code in build.COPY:
            for route in build.GALLERY_ROUTES + ["characters/", "stickers/"]:
                html = build.render(code, route)
                self.assertEqual(html, (build.OUT / code / route / 'index.html').read_text())
                Links().feed(html)
                self.assertIn(f'class="brand" href="https://berryuiki.com/{code}/"', html)
                self.assertIn(f'class="brand-section" href="/{code}/"', html)
                if route in ("", "characters/"):
                    self.assertLess(html.index("figure huayuqi"), html.index("figure dollarhua"))
                    if route:
                        self.assertLess(html.index("figure dollarhua"), html.index("figure spirit"))
                    else:
                        self.assertNotIn("figure spirit", html)
                        self.assertNotIn("ghost-cover", html)
                self.assertEqual(html.count("<h1>"), 1)
                for other in build.COPY:
                    self.assertIn(f'href="/{other}/{route}"', html)
                if route in [f"stickers/{k}/" for k in build.MULTILINGUAL]:
                    variant = {"zh": "ZH", "zh-hant": "ZH", "en": "EN"}.get(code, "NoText")
                    self.assertIn(f"_{variant}_by_BerryUIKI_bot", html)
                    self.assertIn("poster-dialog", html)

    def test_variant_pages(self):
        for lang in build.COPY:
            for route in build.VERSIONS:
                _, pack, variant, _ = route.split("/")
                html = build.render(lang, route)
                self.assertEqual(html, (build.OUT / lang / route / "index.html").read_text())
                Links().feed(html)
                suffix = {"zh":"ZH","en":"EN","plain":"NoText"}[variant]
                self.assertIn(f"_{suffix}_by_BerryUIKI_bot", html)
                self.assertEqual("data-qr" in html, pack == "daily" and variant == "zh")
                self.assertIn('property="og:image"', html)
                self.assertIn('data-share-album', html)
