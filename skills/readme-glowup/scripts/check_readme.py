#!/usr/bin/env python3
import argparse
import urllib.error
import urllib.request
import json
import os
import re
import sys
from urllib.parse import unquote

SEVERITY = {"low": 0, "medium": 1, "high": 2}
APP_KINDS = {"gui-app", "menu-bar-app", "web-app", "cli"}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2705\u274C]")


def slug(text):
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~\[\]()!]", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def strip_code(text):
    return re.sub(r"(?ms)^(```|~~~).*?^\1\s*$", lambda m: "\n" * m.group(0).count("\n"), text)


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def check(path, kinds=(), root=None, online=False):
    with open(path, encoding="utf-8", errors="replace") as handle:
        raw = handle.read()
    root = root or os.path.dirname(os.path.abspath(path))
    base = os.path.dirname(os.path.abspath(path))
    text = strip_code(raw)
    out = []

    def add(index, rule, severity, message):
        out.append({"line": line_of(text, index) if index is not None else 1, "rule": rule, "severity": severity, "message": message})

    images = []
    for m in re.finditer(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text):
        images.append((m.start(), m.group(2), m.group(1)))
    for m in re.finditer(r"<img\b[^>]*>", text, re.I):
        tag = m.group(0)
        src = re.search(r"\bsrc\s*=\s*[\"']([^\"']+)", tag)
        alt = re.search(r"\balt\s*=\s*[\"']([^\"']*)", tag)
        images.append((m.start(), src.group(1) if src else "", alt.group(1) if alt else None))
    for m in re.finditer(r"<source\b[^>]*srcset\s*=\s*[\"']([^\"']+)", text, re.I):
        images.append((m.start(), m.group(1).split()[0], "source"))
    links = [(m.start(), m.group(1)) for m in re.finditer(r"(?<!!)\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text)]
    links += [(m.start(), m.group(1)) for m in re.finditer(r"<a\b[^>]*href\s*=\s*[\"']([^\"']+)", text, re.I)]

    for index, src, alt in images:
        if alt is None or (alt != "source" and not alt.strip()):
            add(index, "missing-alt", "high", "Image without alt text. Describe what it shows, for example \"Main window with the plant list\".")
        if re.search(r"github\.com/[^/]+/[^/]+/blob/", src) and "raw=true" not in src:
            add(index, "blob-image", "high", "Image links to a GitHub blob page, which is HTML, not the image. Use a relative path.")
        if src.startswith("http://"):
            add(index, "insecure-image", "low", "Image over http. Use https or a relative path.")
    badges = sum(1 for _, src, _ in images if "img.shields.io" in src or "badge" in src.lower())
    if badges > 8:
        add(None, "too-many-badges", "medium", f"{badges} badges. Keep the few a visitor acts on: build, release, license, platform.")

    headings = [(m.start(), len(m.group(1)), m.group(2).strip()) for m in re.finditer(r"(?m)^(#{1,6})\s+(.+?)\s*#*\s*$", text)]
    headings += [(m.start(), int(m.group(1)), re.sub(r"<[^>]+>", "", m.group(2)).strip()) for m in re.finditer(r"<h([1-6])\b[^>]*>(.*?)</h\1>", text, re.I | re.S)]
    headings.sort()
    anchors = {slug(h) for _, _, h in headings}
    anchors |= {m.group(1).lower() for m in re.finditer(r"<a\s+(?:name|id)\s*=\s*[\"']([^\"']+)", text, re.I)}

    total = 0
    for index, target in [(i, s) for i, s, _ in images] + links:
        if online and re.match(r"^https?://", target or ""):
            status = probe(target)
            if status and status >= 400:
                add(index, "dead-url", "high" if (index, target) in [(i, s) for i, s, _ in images] else "medium", f"{target} answers {status}.")
            elif status is None:
                add(index, "unreachable-url", "low", f"Could not reach {target}.")
        if not target or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", target, re.I):
            continue
        if target.startswith("#"):
            if unquote(target[1:]).lower() not in anchors:
                add(index, "dead-anchor", "medium", f"Link to {target}, but no heading has that anchor.")
            continue
        clean = unquote(target.split("#")[0].split("?")[0])
        if not clean:
            continue
        full = os.path.normpath(os.path.join(root if clean.startswith("/") else base, clean.lstrip("/")))
        if not os.path.exists(full):
            add(index, "broken-path", "high", f"{clean} does not exist in the repository.")
        elif full.lower().endswith(IMAGE_EXT) or full.lower().endswith((".mp4", ".mov")):
            size = os.path.getsize(full)
            total += size
            if size > 10 * 1024 * 1024:
                add(index, "huge-image", "high", f"{clean} is {size / 1048576:.1f} MB. GitHub stops showing images over 10 MB; shorten or compress it.")
            elif size > 3 * 1024 * 1024:
                add(index, "heavy-image", "medium", f"{clean} is {size / 1048576:.1f} MB. Aim for under 3 MB so the page loads fast.")

    if total > 8 * 1024 * 1024:
        add(None, "heavy-page", "medium", f"Local images add up to {total / 1048576:.1f} MB. Keep the page under about 8 MB.")
    for m in re.finditer(r"(?:/Users/[A-Za-z0-9._-]+|/home/[a-z0-9._-]+|[A-Z]:\\\\?Users\\\\?|file://)", raw):
        add(m.start(), "local-path", "high", "A path from someone's own machine. Use a relative path or a placeholder like ~/.")
    for m in re.finditer(r"(?i)\b(?:lorem ipsum|TODO|TBD|FIXME|your-username|your_username|YOUR_REPO|<your[-_ ]?\w+>|coming soon)\b", text):
        add(m.start(), "placeholder", "medium", f"Placeholder text \"{m.group(0)}\". Fill it in or remove it.")

    h1 = [h for h in headings if h[1] == 1]
    if len(h1) > 1:
        add(h1[1][0], "several-h1", "low", "More than one top-level heading. Use one title and ## for sections.")
    previous = 0
    for index, level, title in headings:
        if previous and level > previous + 1:
            add(index, "heading-skip", "low", f"Heading jumps from level {previous} to {level}.")
        previous = level
    with_emoji = [h for h in headings if EMOJI.search(h[2])]
    if headings and 0 < len(with_emoji) < len(headings) - 1 and len(with_emoji) >= 2:
        add(with_emoji[0][0], "mixed-emoji-headings", "low", "Some section headings have emoji and some don't. Pick one style.")

    titles = " ".join(h[2].lower() for h in headings)
    if not re.search(r"install|setup|getting started|quick ?start|download|usage|how to|get started|einrichtung|installation", titles):
        add(None, "no-install", "high", "No section on how to install or start. Add one near the top, with a command people can copy.")
    if not re.search(r"licen[cs]e|lizenz", titles + " " + text[-1500:].lower()):
        add(None, "no-license-note", "low", "No license section. Add a short one at the end that links the LICENSE file.")

    body = re.sub(r"(?s)<!--.*?-->", "", text)
    first = [l for l in body.split("\n")[:25] if l.strip() and not l.lstrip().startswith(("#", "<", "!", "[!", "[![", "|", ">")) and not re.match(r"^\s*\[!\[", l)]
    if not first:
        add(None, "no-pitch", "medium", "No plain sentence near the top that says what this is. Lead with one line a stranger understands.")
    if set(kinds) & APP_KINDS and not [i for i in images if "shields.io" not in i[1] and "badge" not in i[1].lower()]:
        add(None, "no-visual", "high", "An app without a screenshot, GIF or terminal image. Show it working near the top.")
    lines = raw.count("\n") + 1
    if lines > 300 and not re.search(r"(?i)table of contents|inhalt|^\s*[-*]\s*\[[^\]]+\]\(#", raw, re.M):
        add(None, "no-toc", "low", f"{lines} lines without a table of contents. Add a short one, or move details to docs/.")
    out.sort(key=lambda f: (f["line"], -SEVERITY[f["severity"]]))
    return out


def probe(url):
    for method in ("HEAD", "GET"):
        try:
            request = urllib.request.Request(url, method=method, headers={"User-Agent": "readme-check"})
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status
        except urllib.error.HTTPError as error:
            if method == "HEAD" and error.code in (403, 405, 501):
                continue
            return error.code
        except (urllib.error.URLError, OSError, ValueError):
            return None
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a README for broken images and links, missing alt text, local paths, placeholders and missing sections.")
    parser.add_argument("readme", nargs="?", default="README.md")
    parser.add_argument("--kind", nargs="*", default=[], help="Project kinds from inspect_repo.py, for example gui-app cli")
    parser.add_argument("--root", help="Repository root, for links that start with /")
    parser.add_argument("--min", choices=list(SEVERITY), default="low")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--online", action="store_true", help="Also request every http(s) link and image, for dead badges and links")
    parser.add_argument("--strict", action="store_true", help="Exit with 1 when something is found")
    args = parser.parse_args(argv)
    if not os.path.exists(args.readme):
        print(f"{args.readme} not found", file=sys.stderr)
        return 2
    findings = [f for f in check(args.readme, args.kind, args.root, args.online) if SEVERITY[f["severity"]] >= SEVERITY[args.min]]
    if args.json:
        json.dump(findings, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        for f in findings:
            print(f"{args.readme}:{f['line']}: {f['severity']}: [{f['rule']}] {f['message']}")
        counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ("high", "medium", "low")}
        print(f"\n{len(findings)} findings: {counts['high']} high, {counts['medium']} medium, {counts['low']} low")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    sys.exit(main())
