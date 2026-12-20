# Badges, topics, description, social preview

## Badges

Badges are a status line, not decoration. Keep three to six, in this order, and only ones that resolve:

1. Build status of the main workflow
2. Latest release (only if there are releases)
3. License
4. Platform and minimum version, for apps
5. Main language or package registry version (npm, PyPI, crates.io) for libraries
6. Downloads or stars, only once the numbers help

`badges.py` builds 1 to 5 from what the repository has, including the minimum OS version from Package.swift. `check_readme.py --online` requests each badge URL; also look at them once, because a badge that shows "invalid", "not found" or "no releases" still answers 200 and is worse than none.

- Use one style for all of them. `flat` is the default and quiet; `for-the-badge` is loud and only fits a few.
- In static shields.io badges, a hyphen in text is written `--`, an underscore `__`, a space `%20`. `badges.py` does this.
- Registry badges: `https://img.shields.io/npm/v/<pkg>`, `https://img.shields.io/pypi/v/<pkg>`, `https://img.shields.io/crates/v/<crate>`, `https://img.shields.io/homebrew/v/<formula>`.

## Topics

GitHub search and "Explore" use topics. Up to 20, lowercase letters, digits and hyphens, at most 50 characters each.

Pick, in this order:

1. What it is: `menubar-app`, `cli`, `chrome-extension`, `vscode-extension`, `self-hosted`, `agent-skills`
2. The problem or domain, in the words people search for: `plant-care`, `pomodoro`, `screenshots`, `password-manager`
3. Platform: `macos`, `ios`, `linux`, `windows`, `android`, `web`
4. Language and main framework: `swift`, `swiftui`, `rust`, `react`, `fastapi`
5. Ecosystem it plugs into: `claude-code`, `codex`, `home-assistant`, `obsidian`, `raycast`
6. Alternatives people search for: `open-source-alternative`, `<product>-alternative` when it really is one

`topics.py` suggests from the stack and the README; add the domain topics with `--add`, since a script cannot know them. Remove any suggestion that is not true for the project; a keyword in the README is not proof. Then set them only with the user's agreement:

```bash
python3 <skill>/scripts/topics.py . --add plant-care --apply --description "A menu bar app that reminds you to water your plants."
```

## Description and website

- The description is the pitch sentence, under about 120 characters, no emoji at the start.
- Set the website field to the download page, docs site or live demo if there is one (`--homepage`).

## Social preview

The image shown when the repository link is shared on social networks and in chats.

```bash
python3 <skill>/scripts/showcase.py social docs/assets/social-preview.png docs/assets/main-light.png --title "Plantly" --tagline "Never forget to water again." --scale 1
```

- 1280×640 PNG, under 1 MB. The important part sits in the middle 1000×500, because some sites crop.
- GitHub has no API for it. The user uploads it under Settings → General → Social preview. Say so in the report.

## Release assets

If the project ships an app, the README's download link points to `releases/latest`, and the release has a short note with what's new and a screenshot or GIF when the interface changed. Creating releases is outward-facing: only with the user's agreement.
