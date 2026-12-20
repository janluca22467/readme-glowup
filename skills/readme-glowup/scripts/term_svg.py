#!/usr/bin/env python3
import argparse
import os
import re
import subprocess
import sys
from xml.sax.saxutils import escape

THEMES = {
    "dark": {
        "bg": "#1E1E1E", "fg": "#D4D4D4", "bar": "#2D2D2D", "border": "#3A3A3A", "prompt": "#7FB4FF", "title": "#9A9A9A",
        "ansi": ["#1E1E1E", "#F14C4C", "#23D18B", "#E5E510", "#3B8EEA", "#D670D6", "#29B8DB", "#CCCCCC",
                 "#666666", "#F14C4C", "#23D18B", "#F5F543", "#3B8EEA", "#D670D6", "#29B8DB", "#FFFFFF"],
    },
    "light": {
        "bg": "#FFFFFF", "fg": "#1F2328", "bar": "#F0F0F0", "border": "#D0D7DE", "prompt": "#0550AE", "title": "#6E7781",
        "ansi": ["#24292F", "#CF222E", "#116329", "#4D2D00", "#0969DA", "#8250DF", "#1B7C83", "#6E7781",
                 "#57606A", "#A40E26", "#1A7F37", "#633C01", "#218BFF", "#A475F9", "#3192AA", "#8C959F"],
    },
}
CSI = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])")
OSC = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


def color_256(n, theme):
    if n < 16:
        return theme["ansi"][n]
    if n < 232:
        n -= 16
        steps = [0, 95, 135, 175, 215, 255]
        return "#%02X%02X%02X" % (steps[n // 36], steps[(n // 6) % 6], steps[n % 6])
    level = 8 + (n - 232) * 10
    return "#%02X%02X%02X" % (level, level, level)


def parse(text, theme):
    text = OSC.sub("", text.replace("\r\n", "\n").expandtabs(8))
    lines = []
    for raw in text.split("\n"):
        if "\r" in raw:
            raw = raw.split("\r")[-1]
        lines.append(raw)
    state = {"fg": None, "bg": None, "bold": False, "dim": False, "italic": False, "underline": False}
    result = []
    for raw in lines:
        spans = []
        pos = 0
        for match in CSI.finditer(raw):
            if match.start() > pos:
                spans.append((raw[pos:match.start()], dict(state)))
            pos = match.end()
            if match.group(2) != "m":
                continue
            codes = [int(c) if c.isdigit() else 0 for c in (match.group(1) or "0").split(";")]
            i = 0
            while i < len(codes):
                c = codes[i]
                if c == 0:
                    state.update(fg=None, bg=None, bold=False, dim=False, italic=False, underline=False)
                elif c == 1:
                    state["bold"] = True
                elif c == 2:
                    state["dim"] = True
                elif c == 3:
                    state["italic"] = True
                elif c == 4:
                    state["underline"] = True
                elif c == 22:
                    state.update(bold=False, dim=False)
                elif c == 23:
                    state["italic"] = False
                elif c == 24:
                    state["underline"] = False
                elif 30 <= c <= 37:
                    state["fg"] = theme["ansi"][c - 30]
                elif 90 <= c <= 97:
                    state["fg"] = theme["ansi"][c - 90 + 8]
                elif 40 <= c <= 47:
                    state["bg"] = theme["ansi"][c - 40]
                elif 100 <= c <= 107:
                    state["bg"] = theme["ansi"][c - 100 + 8]
                elif c == 39:
                    state["fg"] = None
                elif c == 49:
                    state["bg"] = None
                elif c in (38, 48) and i + 1 < len(codes):
                    key = "fg" if c == 38 else "bg"
                    if codes[i + 1] == 5 and i + 2 < len(codes):
                        state[key] = color_256(codes[i + 2], theme)
                        i += 2
                    elif codes[i + 1] == 2 and i + 4 < len(codes):
                        state[key] = "#%02X%02X%02X" % tuple(codes[i + 2:i + 5])
                        i += 4
                i += 1
        if pos < len(raw):
            spans.append((raw[pos:], dict(state)))
        result.append([(t, s) for t, s in spans if t])
    while result and not result[-1]:
        result.pop()
    return result


def build_svg(lines, theme_name="dark", title="", prompt_line=None, font_size=14, chrome=True, max_cols=None, padding=20):
    theme = THEMES[theme_name]
    char_w = font_size * 0.6
    line_h = round(font_size * 1.45, 2)
    rows = list(lines)
    if prompt_line is not None:
        rows.insert(0, [("$ ", {"fg": theme["prompt"], "bold": True}), (prompt_line, {"bold": True})])
    width_cols = max([sum(len(t) for t, _ in r) for r in rows] + [20])
    if max_cols:
        width_cols = min(width_cols, max_cols)
    bar = 36 if chrome else 0
    width = round(padding * 2 + width_cols * char_w)
    height = round(bar + padding * 2 + max(len(rows), 1) * line_h)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title or prompt_line or "Terminal output", {chr(34): "&quot;"})}">']
    out.append(f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="{theme["bg"]}" stroke="{theme["border"]}"/>')
    if chrome:
        out.append(f'<path d="M0.5 10.5a10 10 0 0 1 10-10h{width - 21}a10 10 0 0 1 10 10v{bar - 10}h-{width - 1}z" fill="{theme["bar"]}"/>')
        for i, color in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            out.append(f'<circle cx="{18 + i * 20}" cy="{bar / 2}" r="6" fill="{color}"/>')
        if title:
            out.append(f'<text x="{width / 2}" y="{bar / 2 + 4.5}" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif" font-size="13" fill="{theme["title"]}">{escape(title)}</text>')
    font = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
    out.append(f'<g font-family="{font}" font-size="{font_size}" fill="{theme["fg"]}" xml:space="preserve">')
    for index, row in enumerate(rows):
        y = bar + padding + index * line_h + font_size
        col = 0
        pieces = []
        for text, style in row:
            if max_cols and col >= max_cols:
                break
            if max_cols:
                text = text[:max_cols - col]
            x = padding + col * char_w
            if style.get("bg"):
                out.append(f'<rect x="{x:.1f}" y="{y - font_size + 1:.1f}" width="{len(text) * char_w:.1f}" height="{line_h:.1f}" fill="{style["bg"]}"/>')
            attrs = [f'x="{x:.1f}"']
            if style.get("fg"):
                attrs.append(f'fill="{style["fg"]}"')
            if style.get("bold"):
                attrs.append('font-weight="bold"')
            if style.get("dim"):
                attrs.append('opacity="0.6"')
            if style.get("italic"):
                attrs.append('font-style="italic"')
            if style.get("underline"):
                attrs.append('text-decoration="underline"')
            pieces.append(f'<tspan {" ".join(attrs)}>{escape(text)}</tspan>')
            col += len(text)
        if pieces:
            out.append(f'<text y="{y:.1f}">{"".join(pieces)}</text>')
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Turn terminal output, with its colors, into an SVG image of a terminal window.")
    parser.add_argument("output", help="SVG file to write")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--cmd", help="Run this shell command and capture its output")
    source.add_argument("--input", help="Read output from this file instead of stdin")
    parser.add_argument("--show-command", help="Command text to show after the prompt; defaults to --cmd")
    parser.add_argument("--no-prompt", action="store_true")
    parser.add_argument("--title", default="")
    parser.add_argument("--theme", choices=sorted(THEMES), default="dark")
    parser.add_argument("--font-size", type=int, default=14)
    parser.add_argument("--max-cols", type=int, default=100)
    parser.add_argument("--max-lines", type=int, default=40)
    parser.add_argument("--no-chrome", action="store_true")
    parser.add_argument("--cwd")
    args = parser.parse_args(argv)
    if args.cmd:
        env = dict(os.environ, FORCE_COLOR="1", CLICOLOR_FORCE="1", COLUMNS=str(args.max_cols), TERM="xterm-256color")
        result = subprocess.run(args.cmd, shell=True, capture_output=True, text=True, cwd=args.cwd, env=env)
        text = result.stdout + result.stderr
    elif args.input:
        with open(args.input, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    else:
        text = sys.stdin.read()
    lines = parse(text, THEMES[args.theme])[:args.max_lines]
    shown = None if args.no_prompt else (args.show_command or args.cmd)
    svg = build_svg(lines, args.theme, args.title, shown, args.font_size, not args.no_chrome, args.max_cols)
    with open(args.output, "w", encoding="utf-8") as handle:
        handle.write(svg)
    print(args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
