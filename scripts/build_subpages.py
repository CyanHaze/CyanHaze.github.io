#!/usr/bin/env python3
"""Build unified minimalist static subpages for Thoughts, Journal, and Life.

Reads existing Markdown sources in:
  - _thoughts/*.md
  - _journal/*.md
  - life/{music,movies,reading}.md
  - _misc/*.md

Outputs clean static HTML pages sharing /assets/home/style.css and /assets/home/main.js.
Re-run `python3 scripts/build_subpages.py` whenever you add or edit markdown files.
"""

from __future__ import annotations

import datetime
import glob
import html
import os
import re
import urllib.parse
from pathlib import Path
from typing import Any

import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent

MD = (
    MarkdownIt("commonmark", {"html": True, "typographer": False, "linkify": False})
    .enable("strikethrough")
    .enable("table")
)


def parse_md_file(path: Path) -> tuple[dict[str, Any], str]:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", raw, re.S)
    if not m:
        return {}, raw
    fm = yaml.safe_load(m.group(1)) or {}
    body = raw[m.end() :]
    return fm, body


def format_date(val: Any) -> tuple[str, str]:
    """Return (iso_sort_key, display_date)."""
    if isinstance(val, datetime.datetime):
        d = val.date()
        return d.isoformat(), d.strftime("%Y-%m-%d")
    if isinstance(val, datetime.date):
        return val.isoformat(), val.strftime("%Y-%m-%d")
    if isinstance(val, str) and val.strip():
        s = val.strip()
        return s, s
    return "", ""


def format_short_month(val: Any) -> str:
    iso, _ = format_date(val)
    if not iso:
        return ""
    try:
        d = datetime.date.fromisoformat(iso[:10])
        return d.strftime("%b %Y")
    except ValueError:
        return iso


def render_shell(
    *,
    title: str,
    description: str,
    active_nav: str,
    main_html: str,
    lang: str = "zh-CN",
) -> str:
    nav_items = [
        ("home", "/", "Home"),
        ("thoughts", "/thoughts/", "Thoughts"),
        ("learning", "/learning/", "Learning"),
        ("journal", "/journal/", "Journal"),
        ("life", "/life/", "Life"),
    ]
    nav_links_html = "\n          ".join(
        f'<a href="{href}"' + (' class="is-active"' if key == active_nav else '') + f">{label}</a>"
        for key, href, label in nav_items
    )

    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · Kai Cheng</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="theme-color" content="#f9fbfb">
  <link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/images/favicon-32x32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="/images/apple-touch-icon-180x180.png">
  <script>
    (function () {{
      var pref = null;
      try {{ pref = localStorage.getItem('cyanhaze-theme'); }} catch (e) {{}}
      document.documentElement.dataset.theme = pref || 'light';
    }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="/assets/home/style.css">
  <script src="/assets/home/main.js" defer></script>
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>

  <nav class="top-nav top-nav--subpage" aria-label="Primary navigation">
    <div class="top-nav__inner">
      <a class="top-nav__brand" href="/">Kai Cheng</a>
      <div class="top-nav__right">
        <div class="top-nav__links">
          {nav_links_html}
        </div>
        <button type="button" id="theme-toggle" class="theme-toggle" aria-label="Toggle color theme" title="Toggle light / dark theme">
          <svg class="icon-moon" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
          <svg class="icon-sun" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4.5"/>
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>
          </svg>
        </button>
      </div>
    </div>
  </nav>

  <main id="main" class="page">
{main_html}
  </main>
</body>
</html>
"""


def write_page(rel_path: str, content: str) -> None:
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def rewrite_journal_images(md_text: str) -> str:
    """Convert relative ./Figures25/... image syntax (even with spaces/parens) to clean figures."""
    pattern = re.compile(
        r'!\[([^\]]*)\]\(\s*(\./(?:Figures|Lecture|Live)\d{2}/[^\n]+?\.(?:jpg|jpeg|png|webp|gif))\s*(?:"([^"]*)")?\s*\)',
        re.I,
    )

    def repl(match: re.Match[str]) -> str:
        alt = match.group(1).strip()
        raw_rel = match.group(2).strip()
        title = (match.group(3) or "").strip()

        clean_rel = raw_rel[2:] if raw_rel.startswith("./") else raw_rel
        decoded = urllib.parse.unquote(clean_rel)
        encoded = urllib.parse.quote(decoded, safe="/-_.")
        src = f"/_journal/{encoded}"

        alt_attr = html.escape(title or ("" if alt in ("本地图片", "") or alt.startswith("image-") else alt))
        title_attr = f' title="{html.escape(title)}"' if title else ""
        caption = f"<figcaption>{html.escape(title)}</figcaption>" if title else ""
        return (
            f'\n<figure><img src="{src}" alt="{alt_attr}"{title_attr} '
            f'loading="lazy" decoding="async">{caption}</figure>\n'
        )

    return pattern.sub(repl, md_text)


def extract_leading_h1(md_text: str) -> tuple[str | None, str]:
    """If markdown body begins with `# Heading`, extract it so we don't duplicate H1."""
    m = re.match(r"^\s*#\s+(.+?)\s*\n+", md_text)
    if not m:
        return None, md_text
    return m.group(1).strip(), md_text[m.end() :]


def make_excerpt(md_text: str, max_len: int = 110) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^\n]+\)", "", md_text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"^#{1,6}\s+.*$", "", text, flags=re.M)
    text = re.sub(r"^\s*[-*>]+\s*", "", text, flags=re.M)
    text = re.sub(r"[*_~`]+", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    for line in text.splitlines():
        s = line.strip()
        if len(s) >= 12 and not s.startswith("---"):
            return (s[:max_len].rstrip() + "…") if len(s) > max_len else s
    return ""


def post_nav_html(prev_post: dict | None, next_post: dict | None) -> str:
    if not prev_post and not next_post:
        return ""
    parts = ['<nav class="post-nav" aria-label="Post navigation">']
    if prev_post:
        parts.append(
            f'<a class="post-nav__item" href="{prev_post["url"]}">'
            f'<span class="post-nav__label">&larr; Newer</span>'
            f'<span class="post-nav__title">{html.escape(prev_post["display_title"])}</span>'
            f"</a>"
        )
    if next_post:
        parts.append(
            f'<a class="post-nav__item post-nav__item--next" href="{next_post["url"]}">'
            f'<span class="post-nav__label">Older &rarr;</span>'
            f'<span class="post-nav__title">{html.escape(next_post["display_title"])}</span>'
            f"</a>"
        )
    parts.append("</nav>")
    return "\n".join(parts)


# ============================================================================
# 1. Thoughts
# ============================================================================

def build_thoughts() -> int:
    files = sorted((ROOT / "_thoughts").glob("*.md"))
    essays: list[dict[str, Any]] = []

    for f in files:
        fm, body = parse_md_file(f)
        raw_title = str(fm.get("title") or f.stem)
        clean_title = re.sub(r"^\d+\.\s*", "", raw_title).strip()
        num_match = re.match(r"^(\d+)\.", raw_title)
        order_num = int(num_match.group(1)) if num_match else 0

        permalink = str(fm.get("permalink") or "")
        slug = permalink.rstrip("/").split("/")[-1] if permalink else f.stem.lower().replace(" ", "-")
        iso, disp_date = format_date(fm.get("date"))
        excerpt = str(fm.get("excerpt") or "").strip() or make_excerpt(body, 140)

        # Strip duplicated excerpt paragraph at top of body if identical
        body_clean = body.strip()
        if excerpt and body_clean.startswith(excerpt):
            body_clean = body_clean[len(excerpt) :].lstrip()
            body_clean = re.sub(r"^---\s*\n+", "", body_clean)

        html_body = MD.render(body_clean)
        essays.append(
            {
                "order": order_num,
                "slug": slug,
                "url": f"/thoughts/{slug}/",
                "title": clean_title,
                "display_title": clean_title,
                "iso": iso,
                "date": disp_date,
                "short_date": format_short_month(fm.get("date")),
                "excerpt": excerpt,
                "html": html_body,
            }
        )

    # Sort newest / highest number first
    essays.sort(key=lambda e: (e["iso"], e["order"]), reverse=True)

    # Individual essay pages
    for i, essay in enumerate(essays):
        newer = essays[i - 1] if i > 0 else None
        older = essays[i + 1] if i + 1 < len(essays) else None
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(essay["title"])}</h1>
      <div class="subpage-meta">
        <time datetime="{essay["iso"]}">{essay["date"]}</time>
      </div>
    </header>
    <article class="prose">
      {essay["html"]}
    </article>
    {post_nav_html(newer, older)}"""
        write_page(
            f"thoughts/{essay['slug']}/index.html",
            render_shell(
                title=essay["title"],
                description=essay["excerpt"],
                active_nav="thoughts",
                main_html=main_html,
            ),
        )

    # Curated Talks & Interviews from _pages/research.md
    talks = [
        (
            "Danfei Xu",
            "Human Data, Behavior Cloning, Robot GPT-3, Full Stack, EgoMimic, Teleoperation, UMI",
            "https://youtu.be/__P5yygfRRQ?si=sAbUdhtjCZUiaTl-",
        ),
        (
            "Dr. Kaiming He (2023 Future Science Prize Laureate Lecture)",
            "Deep Residual Learning and How It Shaped the AI Landscape",
            "https://youtu.be/jEeL5Gf4vkk?si=gYxtTGiPF--B7oAC",
        ),
        (
            "Saining Xie (7-hour marathon interview)",
            "World Models, AMI Labs, Yann LeCun, Fei-Fei Li, and 42",
            "https://youtu.be/rIwgZWzUKm8?si=r3SJXHlQnjWWR9f3",
        ),
        (
            "Randy Pausch's Last Lecture",
            "Achieving Your Childhood Dreams",
            "https://youtu.be/ji5_MqicxSo?si=DLRUBDpBVmGtprYA",
        ),
    ]

    cards_html = "\n".join(
        f"""        <a class="essay-card" href="{e['url']}">
          <span class="essay-card__date">{e['date']}</span>
          <h2 class="essay-card__title">{html.escape(e['title'])}</h2>
          <p class="essay-card__excerpt">{html.escape(e['excerpt'])}</p>
        </a>"""
        for e in essays
    )
    talks_html = "\n".join(
        f'        <li><strong>{html.escape(speaker)}</strong>: '
        f'<a href="{url}" target="_blank" rel="noopener noreferrer">{html.escape(title)}</a></li>'
        for speaker, title, url in talks
    )

    index_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">Thoughts</h1>
    </header>

    <section aria-label="Essays">
      <div class="essay-cards">
{cards_html}
      </div>
    </section>

    <section class="section" aria-labelledby="talks-heading" style="margin-top: 2.2rem;">
      <div class="section__header">
        <h2 class="section__title" id="talks-heading">Recommended Talks &amp; Interviews</h2>
      </div>
      <ul class="talk-list">
{talks_html}
      </ul>
    </section>"""

    write_page(
        "thoughts/index.html",
        render_shell(
            title="Thoughts",
            description="Kai Cheng's research notes and reflections on physical representation, world models, and robotics.",
            active_nav="thoughts",
            main_html=index_html,
            lang="en",
        ),
    )
    return len(essays)


# ============================================================================
# 2. Journal
# ============================================================================

# Annual specials use the same suffix and display order each year (e.g. 26Research.md).
SPECIAL_ORDER = {
    "Review": (0, "年终"),
    "Research": (1, "科研"),
    "Live": (2, "现场"),
    "Reading": (3, "阅读"),
    "Movie": (4, "观影"),
    "Lecture": (5, "报告"),
    "Course": (6, "学习"),
}


def build_journal() -> int:
    files = sorted((ROOT / "_journal").glob("*.md"))
    posts: list[dict[str, Any]] = []

    for f in files:
        fm, body = parse_md_file(f)
        fm_title = str(fm.get("title") or f.stem)
        permalink = str(fm.get("permalink") or "")
        slug = permalink.rstrip("/").split("/")[-1] if permalink else f.stem

        stem = f.stem
        # Keep the archive usable for drafts without front matter.
        monthly = re.fullmatch(r"(\d{2})\.(\d{1,2})", stem)
        special = SPECIAL_ORDER.get(stem[2:]) if stem[:2].isdigit() else None
        if special:
            year = 2000 + int(stem[:2])
            order_idx, default_tag = special
            list_tag = fm.get("archive_label") or default_tag
            group = f"{year} Specials"
            sort_key = (year, 13, -order_idx)
            meta_label = fm_title
        elif monthly:
            year = 2000 + int(monthly[1])
            month = int(monthly[2])
            group = str(year)
            sort_key = (year, month, 0)
            list_tag = f"{month}月"
            meta_label = f"{year}年{month}月"
        else:
            group = "Other"
            sort_key = (0, 0, 0)
            list_tag = ""
            meta_label = fm_title

        h1_sub, body_without_h1 = extract_leading_h1(body)
        if h1_sub:
            main_title = h1_sub.split("|", 1)[1].strip() if "|" in h1_sub else h1_sub.strip()
        else:
            main_title = fm_title
            body_without_h1 = body

        processed_md = rewrite_journal_images(body_without_h1)
        html_body = MD.render(processed_md)
        excerpt = make_excerpt(body_without_h1, 96)

        posts.append(
            {
                "stem": stem,
                "slug": slug,
                "url": f"/journal/{slug}/",
                "title": main_title,
                "display_title": main_title,
                "list_tag": list_tag,
                "meta_label": meta_label,
                "group": group,
                "sort_key": sort_key,
                "excerpt": excerpt,
                "html": html_body,
            }
        )

    posts.sort(key=lambda p: p["sort_key"], reverse=True)

    # Individual journal pages
    for i, post in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(post["title"])}</h1>
      <div class="subpage-meta">{html.escape(post["meta_label"])}</div>
    </header>
    <article class="prose">
      {post["html"]}
    </article>
    {post_nav_html(newer, older)}"""

        write_page(
            f"journal/{post['slug']}/index.html",
            render_shell(
                title=post["title"],
                description=post["excerpt"] or post["title"],
                active_nav="journal",
                main_html=main_html,
                lang="zh-CN",
            ),
        )

    # Journal archive index
    groups: dict[str, list[dict[str, Any]]] = {}
    for post in posts:
        groups.setdefault(post["group"], []).append(post)

    tabs_html = []
    sections_html = []
    for glabel, gposts in groups.items():
        gkey = glabel.lower().replace(" ", "-")
        tabs_html.append(
            f'        <button type="button" class="tab-pill" data-filter-group="{gkey}" aria-pressed="false">{glabel}</button>'
        )
        rows = []
        for p in gposts:
            rows.append(
                f"""        <li class="post-row">
          <a class="post-row__link" href="{p['url']}">
            <span class="post-row__date">{html.escape(p['list_tag'])}</span>
            <span class="post-row__title">{html.escape(p['title'])}</span>
          </a>
        </li>"""
            )
        sections_html.append(
            f"""    <section class="archive-group" data-group="{gkey}">
      <h2 class="archive-group__heading">
        <span>{glabel}</span>
      </h2>
      <ul class="post-list">
{chr(10).join(rows)}
      </ul>
    </section>"""
        )

    index_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">Journal</h1>
      <div class="subpage-tabs" role="group" aria-label="Filter journal entries">
        <button type="button" class="tab-pill" data-filter-group="all" aria-pressed="true">All ({len(posts)})</button>
{chr(10).join(tabs_html)}
      </div>
    </header>

{chr(10).join(sections_html)}"""

    write_page(
        "journal/index.html",
        render_shell(
            title="Journal",
            description="Kai Cheng's monthly journals and year-end notes.",
            active_nav="journal",
            main_html=index_html,
            lang="zh-CN",
        ),
    )
    return len(posts)


# ============================================================================
# 3. Life (Hub + Music + Movies + Reading + Misc)
# ============================================================================

def clean_inner_html_text(fragment: str) -> str:
    """Keep clean inline breaks/emphasis while stripping old hardcoded inline colors."""
    s = re.sub(r"\s*style=\"[^\"]*\"", "", fragment)
    s = re.sub(r"\s*style='[^']*'", "", s)
    return s.strip()


def parse_review_entries(md_path: Path) -> list[dict[str, str]]:
    _, body = parse_md_file(md_path)
    # Match each top-level review card block
    blocks = re.findall(
        r'<div\s+style="margin-bottom:\s*50px;"[^>]*>(.*?)</div>\s*(?=<hr|<br|<a|<!--|\Z)',
        body,
        re.S,
    )
    entries = []
    for blk in blocks:
        title_m = re.search(r"<h3[^>]*>(.*?)</h3>", blk, re.S)
        title = html.unescape(re.sub(r"<[^>]+>", "", title_m.group(1))).strip() if title_m else ""

        # First <p> after <h3> is meta (director/author)
        after_h3 = blk[title_m.end() :] if title_m else blk
        meta_m = re.search(r"<p[^>]*>(.*?)</p>", after_h3, re.S)
        meta_raw = meta_m.group(1).strip() if meta_m else ""
        is_fav = "Favorite" in meta_raw or "★" in meta_raw
        meta_text = html.unescape(re.sub(r"<[^>]+>", "", meta_raw)).strip()
        meta_text = re.sub(r"\s*\|\s*★\s*Favorite\s*", "", meta_text).strip()

        # Quote div
        quote_m = re.search(r"<div[^>]*>\s*<p[^>]*>(.*?)</p>\s*</div>", after_h3, re.S)
        quote_html = ""
        after_quote = after_h3
        if quote_m:
            q_inner = quote_m.group(1)
            # Remove the decorative quote mark span
            q_inner = re.sub(r"<span[^>]*>.*?❝.*?</span>", "", q_inner, flags=re.S)
            q_inner = re.sub(r"^\s*(?:<br\s*/?>\s*)+", "", q_inner)
            q_inner = re.sub(r"(?:\s*<br\s*/?>\s*)+$", "", q_inner)
            quote_html = clean_inner_html_text(q_inner)
            after_quote = after_h3[quote_m.end() :]
        elif meta_m:
            after_quote = after_h3[meta_m.end() :]

        comment_ps = re.findall(r"<p[^>]*>(.*?)</p>", after_quote, re.S)
        comment_html = "\n".join(
            f"<p>{clean_inner_html_text(p)}</p>" for p in comment_ps if p.strip()
        )
        if title:
            entries.append(
                {
                    "title": title,
                    "meta": meta_text,
                    "favorite": "1" if is_fav else "",
                    "quote": quote_html,
                    "comment": comment_html,
                }
            )
    return entries


def build_life_music() -> int:
    _, body = parse_md_file(ROOT / "life/music.md")
    # Split off Live Performances section
    live_split = re.split(r"###\s*🎧\s*Live Performances", body, maxsplit=1)
    albums_part = live_split[0]
    live_part = live_split[1] if len(live_split) > 1 else ""
    live_part = re.sub(r'<a\s+href="/life/"[^>]*>.*?</a>', "", live_part, flags=re.S).strip()

    # Parse album cards
    album_blocks = re.findall(
        r'<div\s+style="display:\s*flex;[^>]*>(.*?)</div>\s*</div>\s*(?=<hr|<!--|\Z)',
        albums_part,
        re.S,
    )
    albums = []
    for blk in album_blocks:
        img_m = re.search(r'<img[^>]+src="([^"]+)"', blk)
        h3_m = re.search(r"<h3[^>]*>(.*?)</h3>", blk, re.S)
        ps = re.findall(r"<p[^>]*>(.*?)</p>", blk, re.S)
        if not h3_m:
            continue
        img_src = img_m.group(1) if img_m else ""
        # URL-encode spaces in album image filenames
        if img_src.startswith("/life/album/"):
            fname = urllib.parse.unquote(img_src[len("/life/album/") :])
            img_src = "/life/album/" + urllib.parse.quote(fname, safe="-_.")
        title = html.unescape(re.sub(r"<[^>]+>", "", h3_m.group(1))).strip()
        meta_html = clean_inner_html_text(ps[0]) if len(ps) >= 1 else ""
        review_html = "\n".join(f"<p class=\"album-review\">{clean_inner_html_text(p)}</p>" for p in ps[1:])
        albums.append(
            {
                "img": img_src,
                "title": title,
                "meta": meta_html,
                "review": review_html,
            }
        )

    album_cards_html = "\n".join(
        f"""      <article class="album-card">
        <img class="album-cover" src="{a['img']}" alt="{html.escape(a['title'])} cover" loading="lazy" decoding="async">
        <div class="album-body">
          <h2 class="album-title">{html.escape(a['title'])}</h2>
          <p class="album-meta">{a['meta']}</p>
          {a['review']}
        </div>
      </article>"""
        for a in albums
    )

    live_html = MD.render(live_part) if live_part else ""

    main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">🎸 Music</h1>
      <p class="subpage-lead">Math-Rock, Fusion Jazz, and Midwest Emo.</p>
    </header>

    <section aria-label="Favorite Albums">
      <div class="album-list">
{album_cards_html}
      </div>
    </section>

    <section class="section" aria-labelledby="live-heading" style="margin-top: 2.2rem;">
      <div class="section__header">
        <h2 class="section__title" id="live-heading">Live Performances</h2>
      </div>
      <div class="prose">
        {live_html}
      </div>
    </section>"""

    write_page(
        "life/music/index.html",
        render_shell(
            title="Music · Life",
            description="Favorite albums and live performances — Math-Rock, Fusion Jazz, and Midwest Emo.",
            active_nav="life",
            main_html=main_html,
            lang="en",
        ),
    )
    return len(albums)


def build_life_movies() -> int:
    entries = parse_review_entries(ROOT / "life/movies.md")
    cards = []
    for e in entries:
        fav_html = ' &middot; <span class="review-entry__fav">★ Favorite</span>' if e["favorite"] else ""
        quote_html = f'<blockquote class="review-quote"><p>{e["quote"]}</p></blockquote>' if e["quote"] else ""
        cards.append(
            f"""      <article class="review-entry">
        <h2 class="review-entry__title">{html.escape(e["title"])}</h2>
        <p class="review-entry__meta">{html.escape(e["meta"])}{fav_html}</p>
        {quote_html}
        <div class="review-comment">{e["comment"]}</div>
      </article>"""
        )

    main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">🎬 Movies</h1>
      <p class="subpage-lead">Cinema is a dream we dream together.</p>
    </header>

    <div class="review-list">
{chr(10).join(cards)}
    </div>"""

    write_page(
        "life/movies/index.html",
        render_shell(
            title="Movies · Life",
            description="Films that visually and narratively inspired Kai Cheng.",
            active_nav="life",
            main_html=main_html,
            lang="zh-CN",
        ),
    )
    return len(entries)


def build_life_reading() -> int:
    entries = parse_review_entries(ROOT / "life/reading.md")
    cards = []
    for e in entries:
        quote_html = f'<blockquote class="review-quote"><p>{e["quote"]}</p></blockquote>' if e["quote"] else ""
        cards.append(
            f"""      <article class="review-entry">
        <h2 class="review-entry__title">{html.escape(e["title"])}</h2>
        <p class="review-entry__meta">{html.escape(e["meta"])}</p>
        {quote_html}
        <div class="review-comment">{e["comment"]}</div>
      </article>"""
        )

    main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">📚 Reading</h1>
      <p class="subpage-lead">Reading is how I sense the world.</p>
    </header>

    <div class="review-list">
{chr(10).join(cards)}
    </div>"""

    write_page(
        "life/reading/index.html",
        render_shell(
            title="Reading · Life",
            description="Kai Cheng's reading list, quotes, and reflections.",
            active_nav="life",
            main_html=main_html,
            lang="zh-CN",
        ),
    )
    return len(entries)


def build_life_misc() -> int:
    files = sorted((ROOT / "_misc").glob("*.md"))
    notes = []
    for f in files:
        fm, body = parse_md_file(f)
        title = str(fm.get("title") or f.stem)
        slug = f.stem.lower()
        h1_sub, body_clean = extract_leading_h1(body)
        if not h1_sub:
            body_clean = body
        excerpt = make_excerpt(body_clean, 100)
        html_body = MD.render(body_clean)
        notes.append(
            {
                "slug": slug,
                "url": f"/life/misc/{slug}/",
                "title": title,
                "subtitle": h1_sub if (h1_sub and h1_sub.lower() != title.lower()) else "",
                "excerpt": excerpt,
                "html": html_body,
            }
        )

    for n in notes:
        sub_html = f'<p class="subpage-lead">{html.escape(n["subtitle"])}</p>' if n["subtitle"] else ""
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(n["title"])}</h1>
      {sub_html}
    </header>
    <article class="prose">
      {n["html"]}
    </article>"""
        write_page(
            f"life/misc/{n['slug']}/index.html",
            render_shell(
                title=f"{n['title']} · Toolbox",
                description=n["excerpt"] or n["title"],
                active_nav="life",
                main_html=main_html,
                lang="zh-CN",
            ),
        )

    rows = "\n".join(
        f"""      <li class="post-row">
        <a class="post-row__link post-row__link--simple" href="{n['url']}">
          <span class="post-row__title">{html.escape(n['title'])}</span>
        </a>
      </li>"""
        for n in notes
    )
    index_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">🛠️ Toolbox</h1>
    </header>
    <ul class="post-list">
{rows}
    </ul>"""

    write_page(
        "life/misc/index.html",
        render_shell(
            title="Toolbox · Life",
            description="Workflow cheat sheets and practical notes.",
            active_nav="life",
            main_html=index_html,
            lang="zh-CN",
        ),
    )
    return len(notes)


def build_life() -> dict[str, int]:
    n_music = build_life_music()
    n_movies = build_life_movies()
    n_reading = build_life_reading()
    n_misc = build_life_misc()

    hub_html = """    <header class="subpage-header">
      <h1 class="subpage-title">Life</h1>
    </header>

    <div class="life-grid">
      <a class="life-card life-card--music" href="/life/music/">
        <span class="life-card__icon" aria-hidden="true">🎸</span>
        <h2 class="life-card__title">Music</h2>
        <p class="life-card__desc">Math-Rock, Fusion Jazz, Post-Rock, and live shows.</p>
      </a>

      <a class="life-card life-card--movies" href="/life/movies/">
        <span class="life-card__icon" aria-hidden="true">🎬</span>
        <h2 class="life-card__title">Movies</h2>
        <p class="life-card__desc">Films and notes.</p>
      </a>

      <a class="life-card life-card--reading" href="/life/reading/">
        <span class="life-card__icon" aria-hidden="true">📚</span>
        <h2 class="life-card__title">Reading</h2>
        <p class="life-card__desc">Books, excerpts, and notes.</p>
      </a>

      <a class="life-card life-card--toolbox" href="/life/misc/">
        <span class="life-card__icon" aria-hidden="true">🛠️</span>
        <h2 class="life-card__title">Toolbox</h2>
        <p class="life-card__desc">Git, ROS 2, SSH, PowerShell, and environment notes.</p>
      </a>
    </div>"""

    write_page(
        "life/index.html",
        render_shell(
            title="Life",
            description="Music, movies, reading, and toolbox — the softer side of Kai Cheng's world.",
            active_nav="life",
            main_html=hub_html,
            lang="en",
        ),
    )
    return {"music": n_music, "movies": n_movies, "reading": n_reading, "misc": n_misc}


# ============================================================================
# 4. Learning (Hub + Courses + Textbooks + Notes)
# ============================================================================

def rewrite_note_pdfs(md_text: str) -> str:
    """Rewrite relative ./files/pdf/... embeds in _notes to /_notes/files/pdf/... and remove fallback links."""
    def repl_url(match: re.Match[str]) -> str:
        attr = match.group(1)
        rel = match.group(2)
        decoded = urllib.parse.unquote(rel)
        encoded = urllib.parse.quote(decoded, safe="/-_.")
        return f'{attr}="/_notes/files/pdf/{encoded}"'

    out = re.sub(r"<!--\s*这是一个备用链接\s*-->\s*", "", md_text)
    out = re.sub(
        r'<p\s+style="margin-top:\s*10px;"[^>]*>.*?点击这里下载\s*PDF.*?</p>',
        "",
        out,
        flags=re.S,
    )
    out = re.sub(r'(src|href)="\./files/pdf/([^"]+)"', repl_url, out)
    out = re.sub(r'<div\s+style="text-align:\s*center;">', '<div class="pdf-box">', out)
    out = re.sub(r'\s*width="100%"\s+height="800px"', "", out)
    return out


COURSE_META_OVERRIDES = {
    "6.S183 A Practical Introduction to Diffusion Models": (
        "MIT · 6.S183",
        "A Practical Introduction to Diffusion Models",
    ),
    "CS231A Computer Vision, From 3D Perception to 3D Reconstruction and beyond": (
        "Stanford · CS231A",
        "Computer Vision: From 3D Perception to 3D Reconstruction",
    ),
    "CS231n Deep Learning for Computer Vision": (
        "Stanford · CS231n",
        "Deep Learning for Computer Vision",
    ),
    "CS50 This is CS50x": (
        "Harvard · CS50",
        "Introduction to Computer Science (CS50x)",
    ),
    "CS61A Structure and Interpretation of Computer Programs": (
        "UC Berkeley · CS61A",
        "Structure and Interpretation of Computer Programs",
    ),
    "DeepMind Reinforcement Learning": (
        "UCL & DeepMind · COMPM050",
        "Reinforcement Learning",
    ),
    "Mathematical Foundation of Reinforcement Learning": (
        "Westlake University",
        "Mathematical Foundations of Reinforcement Learning",
    ),
    "UMich EECS 498-007  598-005 Deep Learning for Computer Vision": (
        "UMich · EECS 498-007 / 598-005",
        "Deep Learning for Computer Vision",
    ),
}


def build_learning() -> dict[str, int]:
    # --- Courses ---
    courses = []
    for f in sorted((ROOT / "_courses").glob("*.md")):
        fm, body = parse_md_file(f)
        raw_title = str(fm.get("title") or f.stem)
        permalink = str(fm.get("permalink") or "")
        slug = permalink.rstrip("/").split("/")[-1] if permalink else re.sub(r"[^a-zA-Z0-9._-]+", "-", f.stem).strip("-")
        iso, disp_date = format_date(fm.get("date"))
        tags = fm.get("tags") or []
        tag = str(tags[0]) if isinstance(tags, list) and tags else str(tags)
        school = str(fm.get("school") or "")
        code = str(fm.get("code") or "")
        term = str(fm.get("term") or "")
        excerpt = str(fm.get("excerpt") or "").strip()

        if f.stem in COURSE_META_OVERRIDES:
            eyebrow, title = COURSE_META_OVERRIDES[f.stem]
        else:
            eyebrow = " · ".join(p for p in [school, code] if p)
            title = re.sub(r"^[^:]+:\s*", "", raw_title).strip()

        h1_sub, body_clean = extract_leading_h1(body)
        if not h1_sub:
            body_clean = body
        html_body = MD.render(body_clean)

        courses.append(
            {
                "slug": slug,
                "url": f"/learning/courses/{slug}/",
                "eyebrow": eyebrow,
                "title": title,
                "school": school,
                "code": code,
                "term": term,
                "tag": tag,
                "iso": iso,
                "date": disp_date,
                "excerpt": excerpt,
                "html": html_body,
            }
        )

    courses.sort(key=lambda c: c["iso"], reverse=True)

    for c in courses:
        meta_parts = [p for p in [c["eyebrow"], c["term"]] if p]
        meta_line = " &middot; ".join(html.escape(p) for p in meta_parts)
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(c["title"])}</h1>
      <div class="subpage-meta">{meta_line}</div>
    </header>
    <article class="prose">
      {c["html"]}
    </article>"""
        write_page(
            f"learning/courses/{c['slug']}/index.html",
            render_shell(
                title=f"{c['title']} · Learning",
                description=c["excerpt"] or c["title"],
                active_nav="learning",
                main_html=main_html,
                lang="zh-CN",
            ),
        )

    ai_count = sum(1 for c in courses if c["tag"].upper() == "AI")
    cs_count = sum(1 for c in courses if c["tag"].upper() == "CS")

    course_cards = []
    for c in courses:
        tag_upper = c["tag"].upper()
        tag_cls = "course-tag course-tag--cs" if tag_upper == "CS" else "course-tag"
        tag_html = f'<span class="{tag_cls}">{html.escape(c["tag"])}</span>' if c["tag"] else ""
        term_html = f'<div class="course-card__foot">{html.escape(c["term"])}</div>' if c["term"] else ""
        course_cards.append(
            f"""      <a class="course-card" data-group="{tag_upper.lower()}" href="{c['url']}">
        <div class="course-card__top">
          <span class="course-card__school">{html.escape(c['eyebrow'])}</span>
          {tag_html}
        </div>
        <h2 class="course-card__title">{html.escape(c['title'])}</h2>
        <p class="course-card__desc">{html.escape(c['excerpt'])}</p>
        {term_html}
      </a>"""
        )

    courses_index = f"""    <header class="subpage-header">
      <h1 class="subpage-title">🎓 Courses</h1>
      <div class="subpage-tabs" role="group" aria-label="Filter courses">
        <button type="button" class="tab-pill" data-filter-group="all" aria-pressed="true">All ({len(courses)})</button>
        <button type="button" class="tab-pill" data-filter-group="ai" aria-pressed="false">AI ({ai_count})</button>
        <button type="button" class="tab-pill" data-filter-group="cs" aria-pressed="false">CS ({cs_count})</button>
      </div>
    </header>
    <div class="course-grid">
{chr(10).join(course_cards)}
    </div>"""

    write_page(
        "learning/courses/index.html",
        render_shell(
            title="Courses · Learning",
            description="Curriculum and course notes.",
            active_nav="learning",
            main_html=courses_index,
            lang="en",
        ),
    )

    # --- Textbooks ---
    textbooks = []
    for f in sorted((ROOT / "_textbooks").glob("*.md")):
        fm, body = parse_md_file(f)
        title = str(fm.get("title") or f.stem)
        slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", f.stem).strip("-").lower()
        author = str(fm.get("author") or "")
        tags = fm.get("tags") or []
        tag = str(tags[0]) if isinstance(tags, list) and tags else str(tags)
        excerpt = str(fm.get("excerpt") or "").strip()

        h1_sub, body_clean = extract_leading_h1(body)
        if not h1_sub:
            body_clean = body
        html_body = MD.render(body_clean)

        textbooks.append(
            {
                "slug": slug,
                "url": f"/learning/textbooks/{slug}/",
                "title": title,
                "author": author,
                "tag": tag,
                "excerpt": excerpt,
                "html": html_body,
            }
        )

    for b in textbooks:
        meta_parts = [p for p in [b["author"], b["tag"]] if p]
        meta_line = " &middot; ".join(html.escape(p) for p in meta_parts)
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(b["title"])}</h1>
      <div class="subpage-meta">{meta_line}</div>
    </header>
    <article class="prose">
      {b["html"]}
    </article>"""
        write_page(
            f"learning/textbooks/{b['slug']}/index.html",
            render_shell(
                title=f"{b['title']} · Textbooks",
                description=b["excerpt"] or b["title"],
                active_nav="learning",
                main_html=main_html,
                lang="zh-CN",
            ),
        )

    tb_cards = "\n".join(
        f"""      <a class="essay-card" href="{b['url']}">
        <span class="essay-card__date">{html.escape(b['author'])} &middot; {html.escape(b['tag'])}</span>
        <h2 class="essay-card__title">{html.escape(b['title'])}</h2>
        <p class="essay-card__excerpt">{html.escape(b['excerpt'])}</p>
      </a>"""
        for b in textbooks
    )
    tb_index = f"""    <header class="subpage-header">
      <h1 class="subpage-title">📖 Textbooks</h1>
    </header>
    <div class="essay-cards">
{tb_cards}
    </div>"""
    write_page(
        "learning/textbooks/index.html",
        render_shell(
            title="Textbooks · Learning",
            description="Mathematics and theory textbook notes.",
            active_nav="learning",
            main_html=tb_index,
            lang="zh-CN",
        ),
    )

    # --- Course Notes (PDFs) ---
    note_slug_map = {
        "人工智能基础A": "ai-foundations",
        "大学物理实验": "physics-lab",
        "材料力学公式": "mechanics-of-materials",
        "自动控制原理": "automatic-control",
    }
    notes = []
    for f in sorted((ROOT / "_notes").glob("*.md")):
        fm, body = parse_md_file(f)
        title = str(fm.get("title") or f.stem)
        slug = note_slug_map.get(f.stem, f.stem)
        iso, disp_date = format_date(fm.get("date"))
        h1_sub, body_clean = extract_leading_h1(body)
        if not h1_sub:
            body_clean = body
        processed = rewrite_note_pdfs(body_clean)
        html_body = MD.render(processed)
        notes.append(
            {
                "slug": slug,
                "url": f"/learning/notes/{slug}/",
                "title": title,
                "iso": iso,
                "date": disp_date,
                "html": html_body,
            }
        )
    notes.sort(key=lambda n: n["iso"], reverse=True)

    for n in notes:
        main_html = f"""    <header class="subpage-header">
      <h1 class="subpage-title">{html.escape(n["title"])}</h1>
      <div class="subpage-meta"><time datetime="{n['iso']}">{n['date']}</time></div>
    </header>
    <article class="prose">
      {n["html"]}
    </article>"""
        write_page(
            f"learning/notes/{n['slug']}/index.html",
            render_shell(
                title=f"{n['title']} · Notes",
                description=n["title"],
                active_nav="learning",
                main_html=main_html,
                lang="zh-CN",
            ),
        )

    note_rows = "\n".join(
        f"""      <li class="post-row">
        <a class="post-row__link post-row__link--dated" href="{n['url']}">
          <time class="post-row__date" datetime="{n['iso']}">{n['date']}</time>
          <span class="post-row__title">{html.escape(n['title'])}</span>
        </a>
      </li>"""
        for n in notes
    )
    notes_index = f"""    <header class="subpage-header">
      <h1 class="subpage-title">📝 Course Notes</h1>
    </header>
    <ul class="post-list">
{note_rows}
    </ul>"""
    write_page(
        "learning/notes/index.html",
        render_shell(
            title="Course Notes · Learning",
            description="ZJU course cheat sheets and study notes.",
            active_nav="learning",
            main_html=notes_index,
            lang="zh-CN",
        ),
    )

    # --- Learning Hub (/learning/) ---
    hub_html = """    <header class="subpage-header">
      <h1 class="subpage-title">Learning</h1>
    </header>

    <div class="learning-hub-grid">
      <a class="life-card life-card--courses" href="/learning/courses/">
        <span class="life-card__icon" aria-hidden="true">🎓</span>
        <h2 class="life-card__title">Courses</h2>
        <p class="life-card__desc">CS, vision, reinforcement learning, and diffusion.</p>
      </a>

      <a class="life-card life-card--textbooks" href="/learning/textbooks/">
        <span class="life-card__icon" aria-hidden="true">📖</span>
        <h2 class="life-card__title">Textbooks</h2>
        <p class="life-card__desc">Mathematics and theoretical foundations.</p>
      </a>

      <a class="life-card life-card--notes" href="/learning/notes/">
        <span class="life-card__icon" aria-hidden="true">📝</span>
        <h2 class="life-card__title">Course Notes</h2>
        <p class="life-card__desc">ZJU course cheat sheets and lab PDFs.</p>
      </a>
    </div>

    <section class="section" aria-labelledby="topics-heading" style="margin-top: 2rem;">
      <div class="section__header">
        <h2 class="section__title" id="topics-heading">Knowledge Map</h2>
      </div>
      <ul class="knowledge-rows">
        <li class="knowledge-row">
          <span class="knowledge-row__label">Mathematics</span>
          <div class="chip-list">
            <span class="chip">Linear Algebra</span>
            <span class="chip">Abstract Algebra</span>
            <span class="chip">Analysis</span>
            <span class="chip">Probability</span>
            <span class="chip">Topology</span>
            <span class="chip">ODEs</span>
            <span class="chip">Fourier Analysis</span>
          </div>
        </li>

        <li class="knowledge-row">
          <span class="knowledge-row__label">Computer Science &amp; AI</span>
          <div class="chip-list">
            <span class="chip">Computer Vision</span>
            <span class="chip">Deep Learning</span>
            <span class="chip">Reinforcement Learning</span>
            <span class="chip">Diffusion Models</span>
            <span class="chip">Data Structures</span>
            <span class="chip">Algorithms</span>
            <span class="chip">Audio DSP</span>
          </div>
        </li>

        <li class="knowledge-row">
          <span class="knowledge-row__label">Tools &amp; Languages</span>
          <div class="chip-list">
            <span class="chip">Python</span>
            <span class="chip">C++</span>
            <span class="chip">PyTorch</span>
            <span class="chip">Git</span>
            <span class="chip">ROS 2</span>
            <span class="chip">Lean 4</span>
            <span class="chip">Linux</span>
          </div>
        </li>
      </ul>
    </section>"""

    write_page(
        "learning/index.html",
        render_shell(
            title="Learning",
            description="Kai Cheng's courses, textbooks, and study notes.",
            active_nav="learning",
            main_html=hub_html,
            lang="en",
        ),
    )
    return {"courses": len(courses), "textbooks": len(textbooks), "notes": len(notes)}


def main() -> None:
    n_thoughts = build_thoughts()
    n_journal = build_journal()
    life_counts = build_life()
    learning_counts = build_learning()
    print(
        f"Built static subpages: {n_thoughts} thoughts, {n_journal} journal posts, "
        f"life ({life_counts['music']} albums, {life_counts['movies']} movies, "
        f"{life_counts['reading']} books, {life_counts['misc']} misc notes), "
        f"learning ({learning_counts['courses']} courses, {learning_counts['textbooks']} textbooks, "
        f"{learning_counts['notes']} notes)."
    )


if __name__ == "__main__":
    main()
