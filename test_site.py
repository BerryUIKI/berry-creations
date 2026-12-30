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
                    self.assertEqual(html.count('class="install '), 2)
                if route in ("stickers/emotions/", "stickers/nowork/", "stickers/spring2027/"):
                    key = route.split("/")[1]
                    self.assertIn(build.PLAIN_ONLY[key] + "_NoText_by_BerryUIKI_bot", html)
                    self.assertEqual(html.count('class="install '), 1)
                    self.assertNotIn('class="versions"', html)
                    self.assertIn(f"/art/{key}-telegram.png", html)
                    self.assertIn(f"/art/chat-{key}.webp", html)
                if route == "wallpapers/mobile/":
                    self.assertEqual(html.count('src="/art/wallpapers/'), 9)
                    self.assertNotIn(".zip", html)
                    for theme in ("sea", "sakura", "moon"):
                        for style in ("clock", "lock", "home"):
                            self.assertIn(f"/art/wallpapers/{theme}-{style}.webp", html)
                if route == "wallpapers/":
                    self.assertEqual(html.count('src="/art/wallpapers/'), 30)
                    self.assertNotIn(".zip", html)
                if route == "stickers/emotions/":
                    self.assertIn("https://t.me/addstickers/BerryUIKIEmotions_NoText_by_BerryUIKI_bot", html)
                    self.assertIn('/art/emotions.jpg', html)
                    self.assertIn('/art/chat-emotions.webp', html)
                if route == "stickers/love/":
                    self.assertIn("BerryUIKILoveDiary_NoText_by_BerryUIKI_bot", html)
                    self.assertNotIn("install wechat", html)
                if route == "stickers/mood/":
                    self.assertIn("BerryUIKIMoodAlbum_NoText_by_BerryUIKI_bot", html)
                    self.assertNotIn("versions", html)
                if route.startswith("stickers/") and route != "stickers/":
                    self.assertNotIn("<figcaption>", html)
                    self.assertIn('class="story"', html)
                self.assertNotIn("/stickers/debug/", html)

    def test_variant_pages(self):
        for lang in build.COPY:
            for route in build.VERSIONS:
                _, pack, variant, _ = route.split("/")
                html = build.render(lang, route)
                self.assertEqual(html, (build.OUT / lang / route / "index.html").read_text())
                Links().feed(html)
                legacy = variant == "wechat" and pack == "ai"
                self.assertEqual(html.count(build.COPY[lang]["legacyPreview"]), 2 if legacy else 0)
                self.assertEqual("/art/ai-v1.jpg" in html, legacy)
                self.assertEqual(html.count('class="qr"'), 2)
                self.assertEqual(html.count('class="actions"'), 1)
                self.assertEqual(html.count(build.COPY[lang]["price"]), int(pack == "code"))
                self.assertNotIn('class="note"', html)
                self.assertNotIn('class="studio-tabs platforms"', html)
                self.assertIn('class="studio-grid related"', html)
                self.assertNotIn(f'href="/{lang}/stickers/{pack}/" target=', html.split('class="studio-grid related"')[1])
                self.assertEqual(html.count('class="reply '), 3)
                sheet = pack + {"wechat":"-wx","zh":"","en":"-en","plain":"-neutral"}[variant]
                self.assertTrue((build.OUT / "art" / f"chat-{sheet}.webp").is_file())
                self.assertIn(f"/art/chat-{sheet}.webp", html)
                self.assertIn("微信" if lang.startswith("zh") else "WeChat", html)
                if variant == "wechat":
                    self.assertIn("install wechat", html)
                    self.assertIn("t.me/addstickers", html)
                    self.assertIn(f"/art/{pack}-wechat.png", html)
                    if pack in ("daily", "code", "office"):
                        self.assertIn(f"/art/{pack}-wx.jpg", html)
                    self.assertEqual(build.COPY[lang]["price"] in html, pack == "code")
                else:
                    suffix = {"zh":"ZH","en":"EN","plain":"NoText"}[variant]
                    self.assertIn(f"_{suffix}_by_BerryUIKI_bot", html)
                    self.assertIn("install wechat", html)
                    art = pack + {"zh":"", "en":"-en", "plain":"-neutral"}[variant]
                    self.assertIn(f"/art/{art}-telegram.png", html)
                self.assertIn('property="og:image"', html)
                self.assertIn('data-share-album', html)

    def test_gallery_additions(self):
        for lang in build.COPY:
            index = build.render(lang, "stickers/")
            for key, (character, count) in build.ADDITIONS.items():
                route = f"stickers/{key}/"
                album = build.render(lang, route)
                for page in (index, build.render(lang, f"characters/{character}/")):
                    self.assertIn(f'href="/{lang}/{route}"', page)
                    self.assertIn(f'/art/{key}-cover.jpg', page)
                self.assertIn(f'/art/{key}.jpg', album)
                self.assertTrue((build.OUT / "art" / f"chat-{key}.webp").is_file())
                self.assertEqual(album.count('class="install '), int(key == "fortune"))
                if key == "fortune":
                    self.assertIn("https://t.me/addstickers/BerryUIKIFortuneDiary_NoText_by_BerryUIKI_bot", album)
                self.assertNotIn(".zip", album)
                if count == 4:
                    self.assertIn('height="514"', album)

    def test_conversations(self):
        for lang in build.COPY:
            for key in build.ALBUMS:
                messages = build.STORIES[lang][key]["messages"]
                for side in ("left", "right"):
                    turns = [m for m in messages if m["side"] == side]
                    self.assertTrue(any(m.get("text") for m in turns))
                    self.assertTrue(any(m.get("alt") for m in turns))
                self.assertEqual(sorted(m["sticker"] for m in messages if "sticker" in m), [0, 1, 2])

    def test_three_telegram_albums(self):
        for lang in build.COPY:
            index = build.render(lang, "stickers/")
            for key, slug in (("hoodie", "CatchYourHeart"), ("lace", "RoseDate"), ("devil", "LittleDevil")):
                html = build.render(lang, f"stickers/{key}/")
                self.assertIn(f"https://t.me/addstickers/BerryUIKI{slug}_NoText_by_BerryUIKI_bot", html)
                self.assertIn(f"/art/{key}-telegram.png", html)
                self.assertNotIn("install wechat", html)
                self.assertIn(f'/{lang}/stickers/{key}/', index)
            self.assertEqual(list(build.ALBUMS)[-1], "devil")
