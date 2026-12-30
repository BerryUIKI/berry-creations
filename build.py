"""Build the seven localized gallery trees for GitHub Pages."""
import json
from html import escape as esc
from pathlib import Path

SITE = "https://creations.berryuiki.com"
OUT = Path("docs")
LANGS = json.loads(Path("locales.json").read_text())["locales"]
COPY = json.loads(Path("copy.json").read_text())
esc_attr = esc
PET_REPO = "https://github.com/BerryUIKI/Huayuqi-Pet-Releases"
ADDITIONS = {
    "fortune": ("huayuqi", 24), "moo-talk": ("berrymoo", 24),
    "kitten-scenes": ("kitten", 24), "red-packets": ("dollarhua", 24),
    "spring-show": ("huayuqi", 24), "moo-plush": ("berrymoo", 24),
    "requirements": ("huayuqi", 24), "moo-pixel": ("berrymoo", 24),
    "kitten-motion": ("kitten", 24), "workday": ("huayuqi", 24),
    "moo-ink": ("berrymoo", 24), "moo-loop": ("berrymoo", 24),
    "revision": ("spirit", 24), "overtime": ("spirit", 24),
    "reactions": ("spirit", 4),
}
ALBUMS = {
    **ADDITIONS,
    "hoodie": ("huayuqi", 24), "lace": ("huayuqi", 24),
    "emotions": ("huayuqi", 24),
    "love": ("huayuqi", 24),
    "nowork": ("huayuqi", 24), "spring2027": ("huayuqi", 6),
    "mood": ("huayuqi", 24),
    "daily": ("huayuqi", 24), "office": ("huayuqi", 24),
    "code": ("huayuqi", 24), "ai": ("huayuqi", 24),
    "ghost": ("spirit", 24),
    "devil": ("huayuqi", 24),
}
# Populate only with verified WeChat album URLs and matching QR artwork.
WECHAT = {"daily": 'https://sticker.weixin.qq.com/cgi-bin/mmemoticon-bin/emoticonview?oper=single&t=shop/detail&productid=aL2PCfwK/89qO7sF6/+I+UDhfwEjhec2ZNvdnLLJRd/O1mUqdwZIouvsIAO8jg7xNa51AVndBh70CSegMpELB06Ei+QZtsseUXhTyysG6dNs='}
WECHAT.update(code="https://w.url.cn/s/ABlAQ8I", office="https://w.url.cn/s/AuuGX7j",
              ai="https://w.url.cn/s/AUfcLoR")
STORIES = json.loads(Path("stories.json").read_text())
PLAIN_ONLY = {"fortune": "BerryUIKIFortuneDiary", "hoodie": "BerryUIKICatchYourHeart", "lace": "BerryUIKIRoseDate",
              "devil": "BerryUIKILittleDevil", "emotions": "BerryUIKIEmotions", "love": "BerryUIKILoveDiary", "mood": "BerryUIKIMoodAlbum", "nowork": "BerryUIKINoWork",
              "spring2027": "BerryUIKISpring2027"}
REPLIES = {"hoodie": (13, 5, 12), "lace": (10, 6, 16), "devil": (1, 3, 6),
           "emotions": (6, 11, 19),
           "love": (3, 14, 20), "nowork": (1, 9, 21), "spring2027": (2, 4, 6),
           "daily": (17, 19, 24), "office": (3, 18, 22), "code": (2, 5, 22),
           "ai": (7, 16, 24), "mood": (3, 23, 24), "ghost": (1, 14, 12)}
MULTILINGUAL = {"daily": "HuayuqiDaily", "office": "PixelOffice", "code": "BerryUIKICodeMode", "ai": "BerryUIKIAILab"}
GALLERY_ROUTES = ["", "wallpapers/", "wallpapers/mobile/", "pets/huayuqi/", "characters/huayuqi/", "characters/dollarhua/", "characters/spirit/"]
GALLERY_ROUTES.extend(["characters/berrymoo/", "characters/kitten/"])
GALLERY_ROUTES.extend(f"stickers/{key}/" for key in ALBUMS)


def default_version(key, locale):
    if locale in ("zh", "zh-hant") and key in WECHAT:
        return "wechat"
    return "en" if locale == "en" else "plain"


def album_art(key, locale):
    if default_version(key, locale) == "wechat":
        if key == "ai":
            return "vibe"
        return key + "-wx"
    if key not in MULTILINGUAL or locale in ("zh", "zh-hant"):
        return key
    return key + ("-en" if locale == "en" else "-neutral")


def badge(key):
    # Actual gallery launch dates, in UTC. The browser expires labels without a rebuild.
    launched = dict.fromkeys(MULTILINGUAL, "2026-12-26")
    launched.update(mood="2026-12-26", nowork="2026-12-26", spring2027="2026-12-26", love="2026-12-27", emotions="2026-12-27")
    launched.update(dict.fromkeys(("hoodie", "lace", "devil"), "2026-12-28"))
    launched.update(dict.fromkeys(ADDITIONS, "2026-12-30"))
    return f'<span class="fresh" hidden data-launched="{launched[key]}">NEW</span>' if key in launched else ""


def platform_action(label, url, image, detail, hint, new_tab, wx=False, subtitle=""):
    icon = """<svg width="21" height="21" viewBox="0 0 21 21" fill="currentColor" aria-hidden="true">
<path fill-rule="evenodd" d="M1 1h8v8H1zM3 3v4h4V3zM12 1h8v8h-8zM14 3v4h4V3zM1 12h8v8H1zM3 14v4h4v-4z"/>
<path d="M4 4h2v2H4zM15 4h2v2h-2zM4 15h2v2H4zM11 11h4v4h-4zM17 11h3v2h-3zM17 15h3v5h-2v-3h-3v3h-4v-3h4v-2z"/></svg>"""
    service = "wechat" if wx else "telegram"
    sub = f"<small>{subtitle}</small>" if subtitle else ""
    return f"""<div class="install {service}">
<a href="{url}" {new_tab}><span>{label} ↗</span>{sub}</a>
<details class="qr"><summary aria-label="{label} · QR">{icon}</summary>
<div class="qr-card"><strong>{detail}</strong>
<img src="/art/{image}.png" alt="{label} QR" width="210" height="210">{hint}</div>
</details></div>"""


def render(locale, route):
    g = {key: esc(value) for key, value in COPY[locale].items()}
    root = f"/{locale}/"
    pet = root + "pets/huayuqi/"
    media = "/art/"
    new_tab = f'target="_blank" rel="noopener" aria-description="{g["newTab"]}"'
    title = g["title"]
    social = ""
    content = ""
    if route.startswith("wallpapers/"):
        phone = route == "wallpapers/mobile/"
        title = g["phone" if phone else "desktop"]
        collections = (("sea", 3), ("sakura", 3), ("moon", 3)) if phone else (
            ("classic", 12), ("small", 12), ("scenes", 6))
        content = '<div class="studio-tabs">'
        for path, device in (("wallpapers/", "desktop"), ("wallpapers/mobile/", "phone")):
            current = ' aria-current="page"' if path == route else ""
            content += f'<a{current} href="{root}{path}">{g[device]}</a>'
        intro = g["phoneIntro" if phone else "wallIntro"]
        content += f'</div><p class="story">{intro}</p><div class="studio-tabs">'
        content += "".join(f'<a href="#{k}">{g[k]} · {n}</a>' for k, n in collections) + '</div>'
        for k, n in collections:
            layout = "walls phones" if phone else "walls"
            content += f'<section id="{k}"><h2>{g[k]}</h2><div class="{layout}">'
            variants = ("clock", "lock", "home") if phone else [f"{i:02}" for i in range(1, n + 1)]
            for variant in variants:
                kind = g["app" if variant == "home" else variant] if phone else variant
                label = f"{g[k]} · {kind}"
                dimensions = "" if phone else 'width="960" height="540"'
                content += f"""<button type="button" aria-label="{g['preview']} · {label}">
<img src="/art/wallpapers/{k}-{variant}.webp" alt="{label}" {dimensions} loading="lazy" draggable="false">
<span>{kind}</span></button>"""
            content += "</div></section>"
        content += f"""<dialog class="wall-view" aria-label="{title}">
<form method="dialog"><button autofocus>× {g['closePreview']}</button></form>
<img alt="" draggable="false"><div><button data-step="-1">←</button><strong aria-live="polite"></strong><button data-step="1">→</button></div></dialog>"""
        cover = "sea-clock" if phone else "scenes-02"
        social = f'<meta property="og:image" content="{SITE}/art/wallpapers/{cover}.webp">'
    elif route == "pets/huayuqi/":
        title = g["huayuqi"] + " · Codex"
        moves = "".join(f'<button type="button" data-move="{row}">{name}</button>'
                        for row, name in zip((0, 1, 3, 4, 6, 7), g["moves"].split()))
        content = f"""
<div class="pet-stage">
  <div><div class="pet-frame" role="img" aria-label="{title}"></div>
    <div class="studio-tabs" id="pet-moves" hidden>{moves}</div></div>
  <div><p class="section-kicker">Pets V2 · v1.0.1</p>
    <a class="btn btn-primary" href="{PET_REPO}/releases/latest/download/huayuqi-desktop.zip">{g['download']} ↓</a>
    <a class="album-link" href="{PET_REPO}" {new_tab}>GitHub ↗</a>
    <p>{g['rights']}</p>
  </div>
</div>
<h2>{g['install']}</h2>
<ol class="pet-steps"><li>{g['copy']}
  <p>macOS <code>~/.codex/pets/</code></p>
  <p>Windows <code>%USERPROFILE%\\.codex\\pets\\</code></p>
  <p>CODEX_HOME <code>$CODEX_HOME/pets/</code></p></li>
  <li>{g['select']}</li></ol>
<details><summary>Codex · {g['install']}</summary><p id="pet-prompt">{g['prompt']}</p>
<button type="button" data-copy-prompt hidden>⧉ Codex</button></details>
<a class="album-link" href="https://learn.chatgpt.com/docs/pets" {new_tab}>OpenAI · Pets ↗</a>"""
    elif route.startswith("stickers/") and route != "stickers/":
        key = route.split("/")[1]
        character, count = ALBUMS[key]
        title = g[key]
        content = f"""<a class="album-link" href="{root}characters/{character}/">← {g[character]} · {count}</a>"""
        art = album_art(key, locale)
        entry = STORIES[locale][key]
        content += f'<p class="story">{esc(entry["story"])}</p>'
        version = route.split("/")[2] or default_version(key, locale)
        wx = version == "wechat"
        wechat = "微信" if locale in ("zh", "zh-hant") else "WeChat"
        legacy = wx and key == "ai"
        notice = f'<p class="legacy-preview">{g["legacyPreview"]}</p>' if legacy else ""
        if key in MULTILINGUAL or key in PLAIN_ONLY:
            editions = {"zh":"中文", "en":"English", "plain":g["neutral"]}
            caption = g["neutral"] if key in ("daily", "code") else g["captioned"]
            # A WeChat preview starts with the closest Telegram edition.
            tg = ("plain" if key in ("daily", "code") else "zh") if wx else version
            if key in PLAIN_ONLY:
                tg = version = "plain"
            tg_art = key if key in PLAIN_ONLY else key + {"zh":"", "en":"-en", "plain":"-neutral"}[tg]
            art = ("vibe" if legacy else key + "-wx") if wx else tg_art
            content += '<div id="preview"></div><div class="actions">'
            if key in WECHAT:
                subtitle = caption + (f' · {g["price"]}' if key == "code" else "")
                content += platform_action(wechat, esc(WECHAT[key]), key + "-wechat",
                                           f"{title} · {caption}", notice + f'<p>{g["hint"]}</p>',
                                           new_tab, wx=True, subtitle=subtitle)
            variant = {"zh":"ZH", "en":"EN", "plain":"NoText"}[tg]
            slug = PLAIN_ONLY[key] if key in PLAIN_ONLY else MULTILINGUAL[key]
            if (key, tg) == ("daily", "ZH"):
                slug = "BerryUIKIDaily"
            destination = f"https://t.me/addstickers/{slug}_{variant}_by_BerryUIKI_bot"
            edition = ("AI Lab · " if key == "ai" else "") + editions[tg]
            content += platform_action("Telegram", destination, tg_art + "-telegram",
                                       f"{title} · {edition}", "", new_tab, subtitle=edition)
            content += '</div>'
            if key in MULTILINGUAL:
                choices = {"wechat": f"{wechat} · {caption}"}
                choices.update({code: f"Telegram · {name}" for code, name in editions.items()})
                content += f'<details class="versions"><summary>{g["preview"]} · {choices[version]}</summary>'
                for choice, name in choices.items():
                    if choice != version:
                        content += f'<a href="{root}stickers/{key}/{choice}/#preview">{name}</a>'
                content += '</details>'
            content += notice
        poster_height = {6: 1064, 4: 514}.get(count, 1745)
        social = f"""<meta property="og:type" content="website">
<meta property="og:title" content="{title} · BerryUIKI">
<meta property="og:url" content="{SITE}{root}{route}">
<meta property="og:image" content="{SITE}/art/{art}-cover.jpg">
<meta property="og:image:width" content="1080"><meta property="og:image:height" content="567">
<meta name="twitter:card" content="summary_large_image">"""
        # Keep the current title card for sharing while the original artwork is on display.
        if legacy:
            art = "ai-v1"
        content += f"""
<div class="poster-tools">
  <button type="button" data-zoom hidden aria-haspopup="dialog">＋ {g['zoom']}</button>
  <button type="button" data-native-share hidden>{g['sharePack']}</button>
  <button type="button" data-share-album hidden>{g['share']}</button>
</div>
<dialog class="poster-dialog" aria-label="{title}">
  <form method="dialog"><button autofocus>× {g['closePreview']}</button></form>
  <div class="poster-scroll" tabindex="0"></div>
</dialog>
<img class="studio-poster" width="1080" height="{poster_height}" src="{media}{art}.jpg" alt="{title} · {count} {g['stickers']}">
<p>© BerryUIKI</p>"""
        sheet = key + "-wx" if wx else art
        content += f'<h2>{g["chats"]}</h2><div class="chats">'
        if legacy:
            content += f'<small>AI v1 · {g["neutral"]}</small>'
        for message in entry["messages"]:
            side = message["side"]
            if "text" in message:
                body = f'<p>{esc(message["text"])}</p>'
            else:
                position = message["sticker"] * 50
                body = (f'<span class="reply {key}" role="img" aria-label="{esc(message["alt"])}" '
                        f'style="background-image:url(/art/chat-{sheet}.webp);background-position:{position}% 0"></span>')
            content += f'<div class="message {side}">{body}</div>'
        content += '</div>'
        related = [k for k, (who, _) in ALBUMS.items() if who == character and k != key][:3]
        if related:
            content += f'<h2>{g["more"]}</h2><div class="studio-grid related">'
            for k in related:
                cover = album_art(k, locale)
                content += f"""<a href="{root}stickers/{k}/" {new_tab}>
<img loading="lazy" src="{media}{cover}-cover.jpg" width="1080" height="567" alt="">
<strong>{g[k]} ↗</strong><small>{g[character]} · {ALBUMS[k][1]}</small></a>"""
            content += '</div>'
    else:
        selected = route.split("/")[1] if route.startswith("characters/") and route != "characters/" else "all"
        title = g[selected] if selected != "all" else g["stickers"]
        filters = []
        for name in ("all", "huayuqi", "dollarhua", "berrymoo", "kitten", "spirit"):
            href = root + "stickers/" if name == "all" else root + f"characters/{name}/"
            current = ' aria-current="page"' if selected == name else ""
            filters.append(f'<a href="{href}"{current}>{g[name]}</a>')
        cards = []
        for key, (character, count) in ALBUMS.items():
            if route == "" and character == "spirit":
                continue
            if selected not in ("all", character):
                continue
            cards.append(f"""<a href="{root}stickers/{key}/" {new_tab}>
<img loading="lazy" width="1080" height="567" src="{media}{album_art(key, locale)}-cover.jpg" alt="">
<strong>{badge(key)}{g[key]} ↗</strong><small>{g[character]} · {count}</small></a>""")
        content = f'<div class="studio-tabs">{"".join(filters)}</div><div class="studio-grid">{"".join(cards)}</div>'

        if selected == "dollarhua":
            content = (f'<section class="pet-stage"><img class="profile" src="/art/dollarhua.jpg" alt="DollarHua">'
                       f'<div><p>{g["bio"]}</p><a class="btn" href="{root}characters/">← {g["characters"]}</a></div></section>' + content)
        if route in ("", "characters/"):
            title = g["home"] if not route else g["characters"]
            figures = "".join(f'<a class="figure {name}" href="{root}characters/{name}/"><span class="face"></span>{g[name]} →</a>' for name in (("huayuqi","dollarhua","berrymoo","kitten","spirit") if route else ("huayuqi","dollarhua","berrymoo","kitten")))
            content = f'<div class="figures">{figures}</div>' + f'<h2>{g["stickers"]} <a href="{root}stickers/">{g["all"]} →</a></h2><div class="studio-grid">{"".join(cards)}</div>'
    if not route:
        heading = f"""<section class="hero">
<div><b class="eyebrow">♥ BERRYUIKI / 01</b><h1>{title}</h1><p>{g['intro']}</p>
<a class="btn" href="{root}stickers/">{g['stickers']} →</a>
<a class="second" href="{pet}">{g['pets']} →</a></div>
<a class="world" href="{pet}" aria-label="{g['pets']}"><span class="pet-frame"></span></a></section>"""
    else:
        heading = f'<h1>{title}</h1>'
    options = "".join(f'<a lang="{l["htmlLang"]}" href="/{l["code"]}/{route}">{l["label"]}</a>' for l in LANGS)
    alternate = "".join(f'<link rel="alternate" hreflang="{l["hreflang"]}" href="{SITE}/{l["code"]}/{route}">' for l in LANGS)
    loc = next(l for l in LANGS if l["code"] == locale)
    active = ' aria-current="page"' if not route else ""
    nav = ""
    for section, label in (("characters/", "characters"),("stickers/", "stickers"),("pets/huayuqi/", "pets"), ("wallpapers/", "wallpapers")):
        current = ' aria-current="page"' if route.startswith(section) else ""
        nav += f'<a href="{root}{section}"{current}>{g[label]}</a>'
    return f"""<!doctype html>
<html lang="{loc['htmlLang']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title if not route else title + ' · BerryUIKI'}</title><meta name="description" content="{title} · {g['intro']}">
{social}<link rel="canonical" href="{SITE}{root}{route}">{alternate}
<link rel="alternate" hreflang="x-default" href="{SITE}/en/{route}">
<link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/style.css?v=dialogue1">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')||'light'}}catch{{}}</script>
<script defer src="/gallery.js?v=dialogue1"></script></head>
<body><header><div class="identity"><a class="brand" href="https://berryuiki.com/{locale}/" title="{g['back']}" aria-label="BerryUIKI · {g['back']}"><img src="/favicon.svg" alt="" width="32" height="32">BerryUIKI</a>
<span aria-hidden="true">/</span><a class="brand-section" href="{root}"{active}>{g['galleryHome']}</a></div>
<nav>{nav}</nav><details class="langs"><summary aria-label="{g['language']}">{loc['short']} ▾</summary><div>{options}</div></details>
<button id="theme" aria-label="{g['theme']}">◐</button></header>
<main>{heading}{content}</main>
<footer>© BerryUIKI <a href="https://berryuiki.com/{locale}/" {new_tab}>{g['back']} ↗</a>
<a href="https://github.com/BerryUIKI/berry-creations" {new_tab}>GitHub ↗</a></footer></body></html>"""


VERSIONS = [f"stickers/{key}/{v}/" for key in MULTILINGUAL for v in ("zh", "en", "plain", "wechat")]


def build():
    paths = []
    for route in GALLERY_ROUTES + VERSIONS + ["characters/", "stickers/"]:
        for code in COPY:
            path = OUT / code / route
            path.mkdir(parents=True, exist_ok=True)
            (path / "index.html").write_text(render(code, route))
            paths.append(f"{SITE}/{code}/{route}")
    items = "".join(f"<url><loc>{url}</loc></url>" for url in paths)
    (OUT / "sitemap.xml").write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>')
    (OUT / "index.html").write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>BerryUIKI Creations</title>
<script>
let lang = navigator.language.toLowerCase();
if (/^zh-(tw|hk|mo|hant)/.test(lang)) lang='zh-hant'; else lang=lang.split('-')[0];
try {lang=localStorage.getItem('lang')||lang} catch {}
location.replace('/'+(['zh','zh-hant','en','ja','ko','fr','de'].includes(lang)?lang:'en')+'/'+location.search+location.hash);
</script>""" + ' · '.join(f'<a href="/{l["code"]}/">{l["label"]}</a>' for l in LANGS) + '</html>')


if __name__ == "__main__":
    build()
