---
name: readme-glowup
description: Turns a plain or outdated README into one that sells the project at a glance. Captures real screenshots of the running app (macOS windows, iOS Simulator, web pages, terminal output as crisp SVG), turns recordings into small GIFs, composes hero, before/after and gallery images plus a 1280×640 social preview, writes a clear structure with install steps people can copy, adds a small set of working badges, and suggests GitHub topics and a description. Use when the user asks to improve, redesign, polish or write a README, add screenshots, a demo GIF, badges or topics, make a repository look good or get more stars, or prepare a project for launch.
license: MIT
---

# readme-glowup

A visitor decides in about ten seconds whether a repository is worth their time. In that time they read the name, one sentence, and look at one picture. A great README makes those three things unmistakable, then gets out of the way: install, use, done.

## What good looks like

- **The first screen answers three questions:** what is it, what does it look like, how do I get it. Title, a one-line pitch, a real image of the thing working, a handful of badges, and install within the first scroll.
- **Real visuals.** Screenshots and GIFs of the actual project with clean demo data. Never mock-ups of features that do not exist, never stock images.
- **Light and dark.** If the project has both appearances, the README shows the one that matches the reader's GitHub theme.
- **Copyable commands.** Every install and usage step is a code block that works when pasted.
- **Honest.** No invented numbers, users, testimonials, benchmarks or badges for things that do not exist. A prototype says what does not work yet, in one short note. The project's own voice stays.
- **Light pages.** Each image under 3 MB, the whole first screen under about 8 MB.

## Scripts

All scripts use only the Python standard library, except where noted. Run them with `python3 <skill folder>/scripts/<name>.py --help`.

| Script | What it does |
|---|---|
| `inspect_repo.py [repo]` | JSON with remote, license, latest tag, workflows, stack (languages, platforms, frameworks, kind of project), existing images and README headings |
| `check_readme.py README.md --kind …` | Broken images and links, missing alt text, blob image links, image and page weight, local paths, placeholders, missing install section, no visual for an app; `--online` also requests every URL and badge |
| `capture_window.swift <App> out.png` | macOS: captures one app window without the desktop, activates it first and stops if it stays inactive (`swift` runs it; needs Screen Recording permission) |
| `wrap_app.py .build/debug/App` | macOS: wraps a bare executable in a minimal .app so its windows become active |
| `term_svg.py out.svg --cmd "…"` | Runs a command and draws its colored output as an SVG terminal window, light or dark theme |
| `make_gif.py rec.mov out.gif` | Turns a screen recording into a small GIF with a two-pass palette (needs `ffmpeg`) |
| `showcase.py hero/compare/gallery/banner/social out.png images…` | Composes screenshots into a polished image; `--theme both` makes light and dark |
| `render.py page.html out.png` | Renders HTML, SVG or a URL to PNG with headless Chrome, or WebKit on macOS |
| `badges.py [repo]` | A short row of shields.io badges that resolve: CI, release, license, platform, language |
| `topics.py [repo] --add …` | Up to 20 GitHub topics; `--apply --description "…"` writes them with `gh` |

## Run it

1. **Inspect.** Run `inspect_repo.py` and `check_readme.py` (pass the kinds from the first). Read the existing README, the manifests, the entry points and any docs, so you know what the project really does, how it is installed and what it looks like. Check in the code that each feature you plan to describe actually works; buttons and settings that do nothing yet are not features. Note what is good and must stay.
2. **Plan.** Tell the user, briefly: the outline you will write, each image you will make and how (screenshot of which screen, GIF of which flow, terminal image of which command), the badges, and the topics and description. Then wait for a go. If the user said to just do it, continue without waiting.
3. **Capture.** Make the visuals from the real project, as described in [references/visuals.md](references/visuals.md). Look at every image you make before using it: right content, nothing cut off, no personal data, no clutter, readable at README size.
4. **Compose.** Use `showcase.py` for the hero, before/after, gallery or banner where it helps, and always for the social preview. Prefer one strong hero over many small pictures.
5. **Write.** Restructure the README following [references/structure.md](references/structure.md). Keep accurate content and the author's tone; cut what is outdated, repeated or padding. Put images under `docs/assets/` (or the folder the project already uses) and link them relatively.
6. **Badges, topics, description.** Follow [references/badges-topics.md](references/badges-topics.md). Use `badges.py` and `topics.py`, then edit by hand: drop anything that does not help a visitor decide. Setting topics and the description on GitHub, and pushing, change something public: do it only when the user asked for it or agrees.
7. **Check.** Run `check_readme.py --strict --online` until it is clean, or each remaining finding is intended. Check that every command in the README runs. If the repository is on GitHub, view the pushed README there in light and dark theme.
8. **Report.** List what changed, each image with its size, and the steps only the user can do, like uploading the social preview (Settings → General → Social preview; GitHub has no API for it) or recording a demo that needs their accounts.

## Rules for images

- Show the product, not the desktop. Capture single windows, or crop to the part that matters. Hide unrelated windows, notifications and menu bar clutter.
- Use neutral demo data: no real names, email addresses, file paths, tokens, chat logs, account avatars or anything from the user's own machine. Read [references/visuals.md](references/visuals.md) for how.
- Size the window before capturing, for example 1000×640 points for a Mac app, so screenshots match.
- A GIF shows one flow in under 20 seconds, starts on a meaningful frame, and has no mouse wandering. Over 5 MB, shorten it or lower fps, width or colors.
- Terminal output goes in as SVG from `term_svg.py`, not as a photo of a terminal.
- Every image has alt text that says what it shows.

## Keep

- Existing logos, a deliberate visual identity, translations and their language links, sponsor and contributor sections, and any legal notes.
- What the author wrote about why they made it, unless it is long; then shorten, don't delete.
- Badges and sections the project actually needs, even if they are not in the template.

## Checklist

- The first screen has the name, one sentence, a real image, at most about six badges, and a way to install.
- Every image is real, current, under 3 MB, has alt text, and contains no personal data.
- Light and dark images use `<picture>` when the project supports both appearances.
- Install and usage are copyable code blocks that work.
- `check_readme.py --strict` passes.
- Topics, description and social preview are prepared, and applied only with the user's agreement.
