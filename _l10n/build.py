#!/usr/bin/env python3
"""Build the translated selling pages of kepto.com.au.

    python3 _l10n/build.py

Writes /<folder>/index.html (home) and /<folder>/download/index.html for every
language in LANGS except English, from the copy in _l10n/<folder>.json. It also
refreshes the hreflang block and the language switcher on the two English pages
(between the <!-- l10n:... --> markers), so all eleven stay in step.

Privacy, Terms, News, Support and the guides stay English. The legal footer
(.lp-foot) is copied word for word from the English pages; never translate it.

Translated screenshots
----------------------
Every phone screenshot on a translated home page goes through shot(). Drop the
translated captures in img/l10n/<folder>/ with the same names as the English
files, both widths:

    img/l10n/<folder>/app-home.webp      + app-home-900.webp      (hero, front phone)
    img/l10n/<folder>/app-detect.webp    + app-detect-900.webp    (hero, back phone)
    img/l10n/<folder>/app-scan.webp      + app-scan-900.webp      (How it works, step 1)
    img/l10n/<folder>/app-split.webp     + app-split-900.webp     (How it works, step 2)
    img/l10n/<folder>/app-items.webp     + app-items-900.webp     (How it works, step 3)
    img/l10n/<folder>/app-vault.webp     + app-vault-900.webp     (Document Vault)

600 x 1304 and 900 x 1956 webp, like the English ones. Then run this script
again. A screenshot without both files keeps the English image.
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_V = "24"

APP_STORE_HOME = "https://apps.apple.com/au/app/kepto/id6775776531"
APP_STORE_DL = "https://apps.apple.com/app/kepto/id6775776531"
PLAY = "https://play.google.com/store/apps/details?id=au.com.retrieverlabs.kepto"

# folder, html lang / hreflang, own name
LANGS = [
    ("", "en", "English"),
    ("es", "es", "Español"),
    ("fr", "fr", "Français"),
    ("de", "de", "Deutsch"),
    ("it", "it", "Italiano"),
    ("pt-br", "pt-BR", "Português"),
    ("id", "id", "Bahasa Indonesia"),
    ("ja", "ja", "日本語"),
    ("ko", "ko", "한국어"),
    ("zh-hans", "zh-Hans", "简体中文"),
    ("zh-hant", "zh-Hant", "繁體中文"),
]

# English image and its cache-busting query, per screenshot
SHOTS = {
    "home": "?v=3",
    "detect": "",
    "scan": "",
    "split": "",
    "items": "?v=2",
    "vault": "?v=2",
}

def _legal(path):
    """The legal footer, copied word for word from an English page. Never translated."""
    src = open(os.path.join(ROOT, path), encoding="utf-8").read()
    return re.search(r'<div class="lp-foot">\s*(.*?)\s*</div>', src, re.S).group(1)


LEGAL_FOOT_HOME = _legal("index.html")
LEGAL_FOOT_DL = _legal("download/index.html")

_EN_HOME = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
_SVGS = re.findall(r'<svg viewBox="0 0 24 24" aria-hidden="true">.*?</svg>', _EN_HOME)
APPLE_SVG, PLAY_SVG = _SVGS[0], _SVGS[1]  # copied from the English page, never retyped

ITEMS = [  # image, years left
    ("coffee", "2.0"), ("washer", "4.9"), ("watch", "1.4"), ("tv", "2.7"),
    ("laptop", "0.8"), ("headphones", "1.1"), ("fridge", "3.5"), ("camera", "1.9"),
]


def a(s):
    """Escape for an attribute value."""
    return html.escape(s, quote=True)


def url(folder, page=""):
    return "/" + (folder + "/" if folder else "") + page


def shot(folder, name):
    """src and srcset for one phone screenshot, translated if it exists."""
    loc = f"img/l10n/{folder}/app-{name}"
    if os.path.exists(os.path.join(ROOT, loc + ".webp")) and os.path.exists(os.path.join(ROOT, loc + "-900.webp")):
        base, q = "/" + loc, ""
    else:
        base, q = f"/img/app-{name}", SHOTS[name]
    return f'src="{base}.webp{q}" srcset="{base}.webp{q} 600w, {base}-900.webp{q} 900w"'


def alternates(page):
    out = []
    for folder, code, _ in LANGS:
        out.append(f'<link rel="alternate" hreflang="{code}" href="https://kepto.com.au{url(folder, page)}">')
    out.append(f'<link rel="alternate" hreflang="x-default" href="https://kepto.com.au{url("", page)}">')
    return "\n".join(out)


def switcher(current, page, label):
    links = []
    for folder, code, name in LANGS:
        cur = ' aria-current="page"' if folder == current else ""
        links.append(f'<a href="{url(folder, page)}" lang="{code}" hreflang="{code}"{cur}>{name}</a>')
    return f'<nav class="langs" aria-label="{a(label)}">' + "".join(links) + "</nav>"


def stores(t, apple_href, newtab=True):
    tgt = ' target="_blank" rel="noopener"' if newtab else ""
    return (
        f'<div class="stores">\n'
        f'  <a class="store" href="{apple_href}"{tgt}>\n    {APPLE_SVG}\n'
        f'    <span><small>{t["apple_small"]}</small>{t["apple_big"]}</span>\n  </a>\n'
        f'  <a class="store" href="{PLAY}"{tgt}>\n    {PLAY_SVG}\n'
        f'    <span><small>{t["play_small"]}</small>{t["play_big"]}</span>\n  </a>\n'
        f'</div>'
    )


def header(folder, t, active_home):
    act = ' active' if active_home else ''
    return f'''<header class="site-head">
  <a class="brand" href="{url(folder)}">
    <img src="/img/kepto-logo-sm.png" alt="">
    <span>Kepto</span>
  </a>
  <nav class="pill-nav" aria-label="{a(t["nav_label"])}">
    <a href="{url(folder)}" class="nav-home{act}">{t["nav_home"]}</a>
    <a href="/news/" hreflang="en">{t["nav_news"]}</a>
    <a href="/support/" hreflang="en">{t["nav_support"]}</a>
    <a href="/privacy/" hreflang="en" class="nav-legal">{t["nav_privacy"]}</a>
    <a href="/terms/" hreflang="en" class="nav-legal">{t["nav_terms"]}</a>
  </nav>
</header>'''


def footer(folder, t, page, legal, first_link=""):
    links = (
        first_link
        + f'<a href="/support/" hreflang="en">{t["nav_support"]}</a>'
        + f'<a href="/privacy/" hreflang="en">{t["nav_privacy"]}</a>'
        + f'<a href="/terms/" hreflang="en">{t["nav_terms"]}</a>'
        + f'<a href="/delete-data/" hreflang="en">{t["foot_delete"]}</a>'
        + f'<a href="/guides/" hreflang="en">{t["foot_guides"]}</a>'
        + f'<a href="/news/" hreflang="en">{t["nav_news"]}</a>'
    )
    if page == "":
        links += (f'<a href="{APP_STORE_HOME}" target="_blank" rel="noopener">App Store</a>'
                  f'<a href="{PLAY}" target="_blank" rel="noopener">Google Play</a>')
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-brand"><img src="/img/kepto-logo-sm.png" alt="">Kepto</div>
    <div class="lp-foot" lang="en">
      {legal}
    </div>
    <div class="foot-links">
      {links}
    </div>
    <p class="foot-note">{t["legal_english"]}</p>
    {switcher(folder, page, t["lang_label"])}
  </div>
</footer>'''


def head_common(folder, code, t, page, title, desc, og_title):
    canon = f"https://kepto.com.au{url(folder, page)}"
    return f'''<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{a(desc)}">
<link rel="canonical" href="{canon}">
{alternates(page)}
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kepto">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{a(og_title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:image" content="https://kepto.com.au/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{a(t["og_image_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(og_title)}">
<meta name="twitter:description" content="{a(desc)}">
<meta name="twitter:image" content="https://kepto.com.au/img/og.jpg">
<link rel="apple-touch-icon" href="/img/kepto-icon.png">'''


FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Poppins:wght@600;700&display=swap">'''


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def home(folder, code, t):
    dot = f'<span class="dot">{t["dot"]}</span>' if t["dot"] else ""
    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage", "inLanguage": code,
        "mainEntity": [{"@type": "Question", "name": strip_tags(q),
                        "acceptedAnswer": {"@type": "Answer", "text": strip_tags(ans)}} for q, ans in t["faq"]],
    }
    keep_cards = []
    for i, (img, n) in enumerate(ITEMS * 4):
        name = t["items"][i % 8]
        hidden = ' aria-hidden="true"' if i >= 8 else ""
        num = n.replace(".", t["decimal"])
        left = t["years_left"].replace("{n}", f"<strong>{num}</strong>")
        keep_cards.append(
            f'        <div class="keep"{hidden}><img src="/img/item-{img}.webp" width="400" height="400" loading="lazy" decoding="async" alt=""><b>{name}</b><span class="stamp">{t["stamp"]}</span><small>{left}</small></div>')
    keeps = "\n".join(keep_cards)
    steps = []
    for i, (h3, p, shotname, alt) in enumerate(t["steps"]):
        steps.append(f'''        <article class="card step reveal">
          <span class="step-n">{i + 1}</span>
          <div class="step-copy">
            <h3>{h3}</h3>
            <p>{p}</p>
          </div>
          <div class="step-shot"><div class="phone"><img {shot(folder, shotname)} sizes="(max-width: 600px) 220px, 280px" width="600" height="1304" loading="lazy" alt="{a(alt)}"></div></div>
        </article>''')
    steps = "\n".join(steps)
    ticks = "\n".join(f"          <li>{x}</li>" for x in t["vault_ticks"])
    perks = "\n".join(f"            <li>{x}</li>" for x in t["perks"])
    faqs = "\n".join(f'''        <details name="faq">
          <summary>{q}</summary>
          <div class="ans"><p>{ans}</p></div>
        </details>''' for q, ans in t["faq"])
    gripes = "\n".join(f"          <li><b>{b}</b> {txt}</li>" for b, txt in t["gripes"])
    story1 = "\n".join(f"        <p>{p}</p>" for p in t["story_before"])
    home_shot_src = shot(folder, "home")
    m = re.match(r'src="([^"]+)" srcset="([^"]+)"', home_shot_src)
    preload = f'<link rel="preload" as="image" href="{m.group(1)}" imagesrcset="{m.group(2)}" imagesizes="(max-width: 600px) 220px, 280px" fetchpriority="high">'

    return f'''<!DOCTYPE html>
<html lang="{code}">
<head>
{head_common(folder, code, t, "", t["title"], t["description"], t["og_title"])}
<meta name="apple-itunes-app" content="app-id=6775776531">
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<meta name="theme-color" content="#FAF6EC">
<link rel="icon" type="image/png" sizes="96x96" href="/img/kepto-icon-96.png">
{FONTS}
{preload}
<link rel="stylesheet" href="/css/site.css?v={CSS_V}">
<script>document.documentElement.classList.add('js');</script>
</head>
<body>

<!-- Generated by _l10n/build.py from _l10n/{folder}.json. Edit those, not this file. -->

{header(folder, t, True)}

<main>

  <!-- HERO -->
  <section class="hero">
    <div class="hero-copy">
      <h1>{t["hero_h1"]}{dot}</h1>
      <p class="hero-sub">{t["hero_sub"]}</p>
      {stores(t, APP_STORE_HOME)}
      <p class="rank">{t["rank1"]}</p>
      <p class="rank">{t["rank2"]}</p>
      <p class="note">{t["platforms"]} <a href="#how">{t["see_how"]}</a></p>
      <p class="note lang-note">{t["scanner_note"]}</p>
    </div>

    <div class="hero-art">
      <div class="notif one"><img src="/img/kepto-icon-96.png" width="96" height="96" alt=""><div><span class="n-app">Kepto<i>{t["notif1_time"]}</i></span><b>{t["notif1_title"]}</b><span>{t["notif1_body"]}</span></div></div>
      <div class="phone back"><img {shot(folder, "detect")} sizes="(max-width: 600px) 220px, 280px" width="600" height="1304" alt="{a(t["alt_detect"])}"></div>
      <div class="phone front"><img {home_shot_src} sizes="(max-width: 600px) 220px, 280px" width="600" height="1304" fetchpriority="high" alt="{a(t["alt_home"])}"></div>
      <div class="notif two"><img src="/img/kepto-icon-96.png" width="96" height="96" alt=""><div><span class="n-app">Kepto<i>{t["notif2_time"]}</i></span><b>{t["notif2_title"]}</b><span>{t["notif2_body"]}</span></div></div>
    </div>
  </section>

  <!-- WHAT IT COVERS -->
  <section class="section tinted">
    <div class="wrap center">
      <div class="kicker">{t["keeps_kicker"]}</div>
      <h2>{t["keeps_h2"]}{dot}</h2>
      <p class="lede">{t["keeps_lede"]}</p>
    </div>
    <div class="keeps">
      <div class="keeps-track">
{keeps}
      </div>
    </div>
  </section>

  <!-- HOW IT WORKS -->
  <section class="section" id="how">
    <div class="wrap">
      <div class="kicker">{t["how_kicker"]}</div>
      <h2>{t["how_h2"]}{dot}</h2>
      <div class="steps">
{steps}
      </div>
    </div>
  </section>

  <!-- VAULT -->
  <section class="section night">
    <div class="wrap">
      <div class="night-copy">
        <div class="kicker">{t["vault_kicker"]}</div>
        <h2>{t["vault_h2"]}{dot}</h2>
        <p class="lede">{t["vault_lede"]}</p>
        <ul class="ticks">
{ticks}
        </ul>
      </div>
      <div class="night-art">
        <div class="phone"><img {shot(folder, "vault")} sizes="(max-width: 600px) 220px, 280px" width="600" height="1304" loading="lazy" alt="{a(t["alt_vault"])}"></div>
      </div>
    </div>
  </section>

  <!-- PRICING -->
  <section class="section" id="pricing">
    <div class="wrap">
      <div class="plus reveal">
        <span class="tab">{t["plus_tab"]}</span>
        <div>
          <div class="kicker">Kepto+</div>
          <h2>{t["plus_h2"]}{dot}</h2>
          <p class="lede">{t["plus_lede"]}</p>
          <div class="plans">
            <div class="plan best">
              <div><b>Kepto+</b><small>{t["plan_plus"]}</small></div>
              <em>{t["plan_plus_em"]}</em>
            </div>
            <div class="plan">
              <div><b>{t["plan_free"]}</b><small>{t["plan_free_small"]}</small></div>
              <em>{t["plan_free_em"]}</em>
            </div>
          </div>
        </div>
        <div>
          <ul class="perks">
{perks}
          </ul>
          {stores(t, APP_STORE_HOME)}
        </div>
      </div>
    </div>
  </section>

  <!-- QUESTIONS -->
  <section class="section tinted">
    <div class="wrap">
      <div class="center">
        <div class="kicker">{t["faq_kicker"]}</div>
        <h2>{t["faq_h2"]}{dot}</h2>
      </div>
      <div class="faq">
{faqs}
      </div>
      <p class="more"><a href="/support/" hreflang="en">{t["faq_more"]}</a></p>
    </div>
  </section>

  <!-- WHO MAKES KEPTO -->
  <section class="section maker" id="about">
    <div class="wrap maker-grid">
      <div class="maker-head">
        <div class="kicker">{t["maker_kicker"]}</div>
        <h2>{t["maker_h2"]}{dot}</h2>
        <figure class="maker-photo"><img src="/img/rohan-480.webp" srcset="/img/rohan-480.webp 480w, /img/rohan-800.webp 800w" sizes="(max-width: 900px) 300px, 360px" width="800" height="1000" loading="lazy" alt="{a(t["alt_rohan"])}"><figcaption><b>Rohan</b>Retriever Labs</figcaption></figure>
      </div>
      <div class="maker-story">
{story1}
        <ol class="gripes">
{gripes}
        </ol>
        <p>{t["story_after"]}</p>
        <div class="card trust">
          <p><b>{t["trust_b"]}</b>{t["trust_p"]}</p>
        </div>
        {stores(t, APP_STORE_HOME)}
        <form class="news-signup home-news" action="https://buttondown.com/api/emails/embed-subscribe/kepto" method="post">
          <label class="form-label" for="home-news-email">{t["news_label"]}</label>
          <div class="news-signup-row">
            <input class="form-input" id="home-news-email" type="email" name="email" autocomplete="email" placeholder="you@example.com" required>
            <input type="hidden" name="embed" value="1">
            <input type="hidden" name="tag" value="home">
            <button class="form-submit" type="submit">{t["news_join"]}</button>
          </div>
          <p class="home-news-note">{t["news_note"]} <a href="/news/" hreflang="en">{t["news_past"]}</a></p>
        </form>
      </div>
    </div>
  </section>

</main>

{footer(folder, t, "", LEGAL_FOOT_HOME)}

<script>
  (function () {{
    var els = document.querySelectorAll('.reveal');
    if (!('IntersectionObserver' in window)) {{
      els.forEach(function (el) {{ el.classList.add('in'); }});
      return;
    }}
    var io = new IntersectionObserver(function (entries) {{
      entries.forEach(function (e) {{
        if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }}
      }});
    }}, {{ rootMargin: '0px 0px -8% 0px' }});
    els.forEach(function (el) {{ io.observe(el); }});
  }}());
</script>
<script>
  // One FAQ answer open at a time (name="faq" does this natively; this covers older browsers).
  document.querySelectorAll('details[name="faq"]').forEach(function (d, _, all) {{
    d.addEventListener('toggle', function () {{
      if (d.open) all.forEach(function (o) {{ if (o !== d) o.open = false; }});
    }});
  }});
</script>
</body>
</html>
'''


def download(folder, code, t):
    dot = f'<span class="dot">{t["dot"]}</span>' if t["dot"] else ""
    learn = f'<a href="{url(folder)}">{t["dl_learn_more"]}</a>'
    return f'''<!DOCTYPE html>
<html lang="{code}">
<head>
{head_common(folder, code, t, "download/", t["dl_title"], t["dl_description"], t["dl_og_title"])}
<link rel="icon" type="image/png" sizes="96x96" href="/img/kepto-icon-96.png">
<script>
  (function () {{
    var ua = navigator.userAgent || '';
    var apple = /iPhone|iPad|iPod/i.test(ua) ||
      (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1);
    if (/Android/i.test(ua)) {{
      window.location.replace('{PLAY}');
    }} else if (apple) {{
      window.location.replace('{APP_STORE_DL}');
    }}
  }}());
</script>
<meta name="theme-color" content="#FAF6EC">
{FONTS}
<link rel="stylesheet" href="/css/site.css?v={CSS_V}">
</head>
<body>

<!-- Generated by _l10n/build.py from _l10n/{folder}.json. Edit those, not this file. -->

{header(folder, t, False)}

<main class="dl">
  <div class="dl-card">
    <img src="/img/kepto-logo-sm.png" alt="Kepto">
    <h1>{t["dl_h1"]}{dot}</h1>
    <p class="dl-sub">{t["dl_sub"]}</p>
    {stores(t, APP_STORE_DL, newtab=False)}
    <p class="note">{t["dl_note"]}</p>
    <p class="note lang-note">{t["scanner_note"]}</p>
  </div>
</main>

{footer(folder, t, "download/", LEGAL_FOOT_DL, learn)}

</body>
</html>
'''


def patch_english():
    """Refresh the hreflang links and the switcher on the English pages."""
    for page, path in (("", "index.html"), ("download/", "download/index.html")):
        p = os.path.join(ROOT, path)
        s = open(p, encoding="utf-8").read()
        s = re.sub(r"<!-- l10n:alternates -->.*?<!-- /l10n:alternates -->",
                   lambda _: "<!-- l10n:alternates -->\n" + alternates(page) + "\n<!-- /l10n:alternates -->", s, flags=re.S)
        s = re.sub(r"<!-- l10n:langs -->.*?<!-- /l10n:langs -->",
                   lambda _: "<!-- l10n:langs -->\n    " + switcher("", page, "Language") + "\n    <!-- /l10n:langs -->", s, flags=re.S)
        open(p, "w", encoding="utf-8").write(s)


def main():
    for folder, code, _ in LANGS[1:]:
        src = os.path.join(ROOT, "_l10n", folder + ".json")
        if not os.path.exists(src):
            print("skipped", folder, "(no _l10n/" + folder + ".json)")
            continue
        t = json.load(open(src, encoding="utf-8"))
        for page, render in (("index.html", home), ("download/index.html", download)):
            out = os.path.join(ROOT, folder, page)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "w", encoding="utf-8").write(render(folder, code, t))
            print("wrote", os.path.relpath(out, ROOT))
    patch_english()
    print("patched index.html, download/index.html")


if __name__ == "__main__":
    main()
