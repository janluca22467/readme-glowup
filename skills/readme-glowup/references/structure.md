# Structure and writing

## The order

1. **Header.** Logo or icon (optional), name, one-line pitch, badges, and links to the website, download or demo if there are any. Centered is fine for apps; left-aligned is fine for libraries.
2. **Hero visual.** The single image or GIF that shows the project working.
3. **Why** (two to four sentences, optional). The problem and what this does differently. No history of the project.
4. **Features.** Five to eight bullets, each starting with what the user gets. Link a GIF or screenshot for the big ones.
5. **Install.** The shortest path first (download link, Homebrew, package manager, one command), then alternatives and building from source.
6. **Usage.** The first thing to do after installing, then the most common tasks, each with a copyable example.
7. **Configuration** (if any). A table of options with defaults.
8. **FAQ or troubleshooting** (if people actually ask things).
9. **Contributing, credits, license.** Short; link CONTRIBUTING.md and LICENSE.

Projects of different kinds shift the weight:

| Kind | Emphasis |
|---|---|
| Desktop or mobile app | Download button or link high up, screenshots, system requirements, privacy note if it uses the network or the microphone |
| CLI | Install command, a terminal image, a table of commands, exit codes for CI |
| Library or SDK | Install line, a 10-line example that runs, link to the full docs, supported versions |
| Web app or self-hosted service | Live demo link, screenshot, Docker or one-click deploy, environment variables table |
| Agent skill or plugin | Install for each agent, how to call it, a before/after, what files it contains |

A README over about 300 lines gets a short table of contents after the hero, or moves details into `docs/`.

## The pitch

One sentence, under about 120 characters, that a stranger understands: what it is plus the main benefit.

- Good: "A menu bar app that reminds you to water your plants, with a widget and iCloud sync."
- Weak: "The ultimate next-gen plant companion 🌱🚀" (empty claims, emoji instead of meaning).
- Weak: "Plantly is a Swift application built with SwiftUI and Core Data." (how it is built, not what it does).

The GitHub description gets the same sentence, or a shorter one.

## Writing

- Short sentences, active voice, second person for instructions ("Run", "Open", "Press ⌘,").
- Name the thing plainly. Drop "simply", "just", "easily", "powerful", "seamless", "blazing fast", "revolutionary", "next-gen", unless the claim is measured and the number is shown.
- One emoji per section heading at most, and either all headings have one or none do. Never emoji in the middle of instructions.
- Commands in fenced code blocks with a language (`bash`, `swift`, `json`), one command per block where people will copy them. No `$` prompt in copyable blocks.
- Keyboard shortcuts as the symbols the platform uses (⌘, ⌥, ⇧ on Mac).
- Keep claims checkable. "Works offline", "No account needed", "Under 2 MB" are good if true.
- Use GitHub alerts for the one or two things people must not miss:

```markdown
> [!NOTE]
> Needs macOS 14 or later.

> [!WARNING]
> Version 2 changes the config format. See the migration notes.
```

- Collapse long secondary content with `<details><summary>Build from source</summary> … </details>`.
- Tables for options, commands and comparisons; bullets for features; numbered steps only for real sequences.

## Header pattern for apps

```html
<p align="center">
  <img src="docs/assets/icon.png" width="128" alt="Plantly icon">
</p>
<h1 align="center">Plantly</h1>
<p align="center">A menu bar app that reminds you to water your plants.</p>
<p align="center">
  <!-- badges from badges.py -->
</p>
<p align="center">
  <a href="https://github.com/owner/plantly/releases/latest"><b>Download</b></a> ·
  <a href="#features">Features</a> ·
  <a href="#install">Install</a>
</p>
```

Comments like the one above are for this example only; do not leave them in a README.

## Things to remove

- Template leftovers: "This project was bootstrapped with…", default framework READMEs, empty sections, "TODO".
- Duplicate content: the same install steps twice, a changelog pasted into the README (link CHANGELOG.md).
- Badges that are broken, always gray, or say nothing a visitor cares about (code size, "made with love", visitors counters).
- Screenshots of an old version.
