#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))

LANG_LOGOS = {
    "swift": ("Swift", "F05138", "swift"),
    "python": ("Python", "3776AB", "python"),
    "typescript": ("TypeScript", "3178C6", "typescript"),
    "javascript": ("JavaScript", "F7DF1E", "javascript"),
    "rust": ("Rust", "000000", "rust"),
    "go": ("Go", "00ADD8", "go"),
    "csharp": ("C%23", "512BD4", "dotnet"),
}
PLATFORM_LABELS = {"macos": "macOS", "ios": "iOS", "watchos": "watchOS", "tvos": "tvOS", "visionos": "visionOS"}


def inspect(root):
    result = subprocess.run([sys.executable, os.path.join(HERE, "inspect_repo.py"), root], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def part(text):
    return quote(text.replace("-", "--").replace("_", "__"), safe="%")


def shield(label, message, color, logo=None, style="flat"):
    url = f"https://img.shields.io/badge/{part(label)}-{part(message)}-{color}?style={style}"
    if logo:
        url += f"&logo={logo}&logoColor=white"
    return url


def build(info, style="flat", min_version=None, include=None):
    remote = info.get("remote")
    badges = []
    if remote:
        slug = f"{remote['owner']}/{remote['repo']}"
        for wf in info.get("workflows", [])[:1]:
            badges.append(("ci", f"{wf['name']} status", f"https://img.shields.io/github/actions/workflow/status/{slug}/{wf['file']}?style={style}&label={quote(wf['name'])}", f"{remote['url']}/actions/workflows/{wf['file']}"))
        if info.get("latest_tag") or "release" in (include or []):
            badges.append(("release", "Latest release", f"https://img.shields.io/github/v/release/{slug}?style={style}&sort=semver", f"{remote['url']}/releases/latest"))
    lic = info.get("license")
    if lic and lic.get("spdx"):
        link = lic["file"]
        badges.append(("license", f"License: {lic['spdx']}", shield("license", lic["spdx"], "blue", style=style), link))
    keys = [p for p in info["stack"].get("platforms", []) if p in PLATFORM_LABELS]
    platforms = [PLATFORM_LABELS[p] for p in keys]
    if platforms:
        mins = info["stack"].get("min_versions", {})
        if min_version and len(platforms) == 1:
            mins = {keys[0]: min_version}
        text = " | ".join(f"{PLATFORM_LABELS[k]} {mins[k]}+" if k in mins else PLATFORM_LABELS[k] for k in keys)
        badges.append(("platform", f"Platform: {text}", shield("platform", text, "lightgrey", "apple", style), None))
    for lang in info["stack"].get("languages", [])[:1]:
        if lang in LANG_LOGOS:
            name, color, logo = LANG_LOGOS[lang]
            badges.append(("language", name.replace("%23", "#"), shield("made with", name, color, logo, style), None))
    if remote and "stars" in (include or []):
        badges.append(("stars", "GitHub stars", f"https://img.shields.io/github/stars/{remote['owner']}/{remote['repo']}?style={style}", f"{remote['url']}/stargazers"))
    return badges


def render(badges, fmt):
    parts = []
    for _, alt, image, link in badges:
        if fmt == "html":
            img = f'<img src="{image}" alt="{alt}">'
            parts.append(f'<a href="{link}">{img}</a>' if link else img)
        else:
            img = f"![{alt}]({image})"
            parts.append(f"[{img}]({link})" if link else img)
    if fmt == "html":
        return '<p align="center">\n  ' + "\n  ".join(parts) + "\n</p>"
    return "\n".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print a small, consistent row of shields.io badges for a repository.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--format", choices=["markdown", "html"], default="html")
    parser.add_argument("--style", choices=["flat", "flat-square", "for-the-badge", "plastic"], default="flat")
    parser.add_argument("--min-version", help="Minimum OS version, for example 14 for macOS 14")
    parser.add_argument("--include", nargs="*", default=[], choices=["release", "stars"], help="Add badges that are off by default")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    badges = build(inspect(args.root), args.style, args.min_version, args.include)
    if args.json:
        json.dump([{"kind": k, "alt": a, "image": i, "link": l} for k, a, i, l in badges], sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(render(badges, args.format))
    return 0


if __name__ == "__main__":
    sys.exit(main())
