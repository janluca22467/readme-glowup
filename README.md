<h1 align="center">readme-glowup</h1>
<p align="center">A skill for Claude Code, Codex and other coding agents that turns a plain README into one that sells your project at a glance.</p>
<p align="center">
  <a href="https://github.com/janluca22467/readme-glowup/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/janluca22467/readme-glowup/ci.yml?style=flat&label=CI" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/made%20with-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/dependencies-none-brightgreen?style=flat" alt="No dependencies">
</p>
<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#the-scripts">Scripts</a>
</p>

<p align="center">
  <img src="docs/assets/before-after.png" width="900" alt="A three-line README next to the same project after one run: centered title, pitch, badges, a framed screenshot of the app, features and install steps">
</p>

Visitors decide in about ten seconds whether a repository is worth their time. They read the name and one sentence, and look at one picture. readme-glowup makes those three things count: it runs your app, takes real screenshots and GIFs, frames them, rewrites the README around a clear pitch and copyable install steps, and prepares badges, topics and a social preview.

The picture above is a real run: an agent got the skill and a small Mac app with a three-line README, and produced everything on the right on its own, including the screenshots in light and dark.

## What it does

- **Real screenshots, not mock-ups.** It launches your app and captures single windows on macOS, iOS Simulator screens with the 9:41 status bar, web pages in light and dark, and terminal output as crisp SVG.
- **Small, sharp GIFs.** It records one flow, driven by the keyboard so no mouse wanders through, and converts it with a two-pass palette.
- **Composed images.** A hero, before/after, gallery or banner, plus a 1280×640 social preview, in light and dark for `<picture>`.
- **A README that reads well.** It puts the pitch, the picture and install on the first screen, writes copyable commands, keeps your voice, and is honest about what doesn't work yet.
- **Badges that resolve.** CI, release, license, platform with the minimum version from your manifest, and language. No badges for things that don't exist.
- **Topics and description.** Up to 20 GitHub topics and a one-line description, applied only when you agree.
- **A check you can run in CI.** Broken images and links, missing alt text, images too heavy for the page, local paths, placeholders and missing sections.

## Install

**Claude Code**, as a plugin:

```bash
claude plugin marketplace add janluca22467/readme-glowup
```

```bash
claude plugin install readme-glowup@readme-glowup
```

Then start a new session, or run `/reload-plugins`.

**Codex:**

```
$skill-installer install https://github.com/janluca22467/readme-glowup/tree/main/skills/readme-glowup
```

**Any other agent:** copy `skills/readme-glowup` into its skills folder, for example `~/.claude/skills/` or `~/.agents/skills/`.

You need Python 3.9 or later. Screenshots of Mac apps and rendering on a Mac use the Swift toolchain that comes with Xcode or its command line tools; elsewhere, rendering uses Chrome, Chromium or Edge. GIFs need `ffmpeg`.

## Use

```
/readme-glowup
/readme-glowup add a demo GIF of the export flow, just do it
make the README of this repo look great and add topics
```

It inspects the project, shows you its plan (outline, each image and how it will make it, badges, topics) and waits for your go. Pushing, setting topics and uploading the social preview stay your call.

> [!NOTE]
> On a Mac, the first screenshot asks for Screen Recording permission for your terminal app. Grant it in System Settings → Privacy & Security.

## The scripts

The skill's scripts also work on their own. They use only the Python standard library.

| Script | What it does |
|---|---|
| `inspect_repo.py` | Remote, license, workflows, languages, platforms with minimum versions, kind of project, existing images |
| `check_readme.py` | Checks a README; `--strict` for CI, `--online` to request every link and badge |
| `capture_window.swift` | Captures one macOS app window, active, without the desktop |
| `wrap_app.py` | Wraps a Swift package executable in a minimal .app so its window looks right |
| `term_svg.py` | Runs a command and draws its colored output as an SVG terminal window |
| `make_gif.py` | Screen recording to small GIF (needs `ffmpeg`) |
| `showcase.py` | Hero, before/after, gallery, banner and social preview images |
| `render.py` | HTML, SVG or a URL to PNG with headless Chrome, or WebKit on macOS |
| `badges.py` | A short row of working shields.io badges |
| `topics.py` | Topic suggestions, and `--apply` to set them with `gh` |

<p align="center">
  <img src="docs/assets/check.svg" width="900" alt="Terminal output of check_readme.py on a three-line README: no install section, no screenshot for an app, no license note, and a leftover placeholder">
</p>

```bash
python3 skills/readme-glowup/scripts/check_readme.py README.md --kind gui-app --strict
```

```bash
python3 skills/readme-glowup/scripts/showcase.py compare before-after.png before.png after.png --labels Before After
```

```bash
python3 skills/readme-glowup/scripts/term_svg.py demo.svg --cmd "mytool --help" --theme dark
```

## How it works

The rules live in plain Markdown, so you can read and change them:

| File | What's in it |
|---|---|
| [SKILL.md](skills/readme-glowup/SKILL.md) | The process, the rules for images, and the checklist |
| [structure.md](skills/readme-glowup/references/structure.md) | Section order per kind of project, the pitch, writing rules |
| [visuals.md](skills/readme-glowup/references/visuals.md) | Capturing on macOS, iOS, web and terminal, clean demo data, GIFs, composing |
| [badges-topics.md](skills/readme-glowup/references/badges-topics.md) | Which badges, which topics, description and social preview |

## License

MIT, see [LICENSE](LICENSE).
