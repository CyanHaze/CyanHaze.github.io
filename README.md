# Kai Cheng's Homepage

Personal academic homepage and notes hosted on GitHub Pages at [cyanhaze.github.io](https://cyanhaze.github.io/).

## Structure

- `index.html`, `404.html`, `assets/home/` — Static homepage, stylesheet, and scripts (light/dark themes, WeChat modal, lightbox).
- `projects/` — Standalone interactive project pages (`doin-it-right`, `DexJiT`, etc.).
- `thoughts/`, `learning/`, `journal/`, `life/` — Generated static subpages.
- `_thoughts/`, `_courses/`, `_textbooks/`, `_notes/`, `_journal/`, `_misc/`, `life/*.md` — Markdown sources and media assets.
- `scripts/build_subpages.py` — Static generator that compiles all Markdown sources into unified HTML subpages.
- `.nojekyll` — Tells GitHub Pages to serve static files directly (including `_journal/` photos and `_notes/` PDFs).

## Local Preview & Updating Content

1. Edit `index.html` for homepage updates, or edit/add Markdown files under `_journal/`, `_thoughts/`, `_courses/`, `_textbooks/`, `_notes/`, `_misc/`, or `life/`.
2. Rebuild static subpages after editing Markdown:
   ```bash
   python3 scripts/build_subpages.py
   ```
3. Preview locally:
   ```bash
   python3 -m http.server 8080
   ```
4. Commit and push to `master` to deploy on GitHub Pages.

> The previous Jekyll / AcademicPages version is archived at Git tag `legacy-academicpages`.
