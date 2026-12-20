#!/usr/bin/env python3
import argparse
import base64
import html
import mimetypes
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render

SIZES = {"hero": (1600, 900), "social": (1280, 640), "compare": (1600, 800), "gallery": (1600, 800), "banner": (1600, 400)}
THEMES = {
    "light": {"bg": "#F5F5F7", "bg2": "#E8E8ED", "fg": "#1D1D1F", "muted": "#6E6E73", "card": "#FFFFFF", "line": "rgba(0,0,0,.08)", "shadow": "0 30px 60px -20px rgba(0,0,0,.28), 0 0 0 1px rgba(0,0,0,.06)"},
    "dark": {"bg": "#111113", "bg2": "#1C1C1F", "fg": "#F5F5F7", "muted": "#A1A1A6", "card": "#1C1C1E", "line": "rgba(255,255,255,.1)", "shadow": "0 30px 70px -20px rgba(0,0,0,.8), 0 0 0 1px rgba(255,255,255,.08)"},
}


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    if path.lower().endswith(".svg"):
        mime = "image/svg+xml"
    with open(path, "rb") as handle:
        return f"data:{mime};base64," + base64.b64encode(handle.read()).decode()


def dark_variant(path):
    stem, ext = os.path.splitext(path)
    for light, dark in (("-light", "-dark"), ("_light", "_dark"), (".light", ".dark")):
        if stem.endswith(light) and os.path.exists(stem[: -len(light)] + dark + ext):
            return stem[: -len(light)] + dark + ext
    return path


def fit(text, size, width):
    return int(min(size, width / max(len(text) * 0.56, 1)))


def page(kind, theme, width, height, title, tagline, images, labels, accent, logo, footer, bleed=False):
    t = THEMES[theme]
    esc = html.escape
    imgs = [data_uri(p) for p in images]
    accent_css = accent or t["fg"]
    head = f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{width}px;height:{height}px;overflow:hidden}}
body{{background:radial-gradient(120% 90% at 50% 0%,{t['bg']} 40%,{t['bg2']} 100%);color:{t['fg']};font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Segoe UI",Inter,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}}
.shot{{display:block;border-radius:14px;box-shadow:{t['shadow']};max-width:100%;max-height:100%;object-fit:contain}}
.shot.bare{{border-radius:0;box-shadow:none}}
h1{{font-weight:700;letter-spacing:-.02em;line-height:1.05}}
p.tag{{color:{t['muted']};line-height:1.3}}
.label{{font-weight:600;color:{t['muted']};letter-spacing:.01em}}
.logo{{border-radius:22%;box-shadow:0 8px 24px -8px rgba(0,0,0,.35)}}
.accent{{color:{accent_css}}}
.footer{{position:absolute;bottom:28px;left:0;right:0;text-align:center;color:{t['muted']};font-size:20px;font-weight:500}}
</style></head><body>"""
    logo_html = f'<img class="logo" src="{data_uri(logo)}" style="width:{int(height*0.11)}px;height:{int(height*0.11)}px">' if logo else ""
    foot = f'<div class="footer">{esc(footer)}</div>' if footer else ""
    if kind == "social":
        if imgs and bleed:
            shot = f'<img class="shot" src="{imgs[0]}" style="position:absolute;left:{int(width*0.47)}px;top:{int(height*0.16)}px;width:{int(width*0.62)}px;max-width:none;max-height:none">'
        elif imgs:
            shot = f'<div style="position:absolute;left:{int(width*0.48)}px;right:{int(width*0.05)}px;top:{int(height*0.1)}px;bottom:{int(height*0.1)}px;display:flex;align-items:center;justify-content:center"><img class="shot" src="{imgs[0]}"></div>'
        else:
            shot = ""
        text_w = int(width * 0.40) if imgs else int(width * 0.8)
        align = "left" if imgs else "center"
        left = int(width * 0.06) if imgs else int(width * 0.1)
        body = f"""<div style="position:absolute;left:{left}px;top:0;bottom:0;width:{text_w}px;display:flex;flex-direction:column;justify-content:center;gap:22px;text-align:{align};align-items:{'flex-start' if imgs else 'center'}">
{logo_html}<h1 style="font-size:{fit(title, height * 0.115, text_w)}px;white-space:nowrap">{esc(title)}</h1><p class="tag" style="font-size:{int(height*0.045)}px">{esc(tagline)}</p></div>{shot}"""
    elif kind == "banner":
        body = f"""<div style="height:100%;display:flex;align-items:center;justify-content:center;gap:36px;padding:0 80px">{logo_html}
<div><h1 style="font-size:{fit(title, height * 0.24, width * 0.7)}px;white-space:nowrap">{esc(title)}</h1><p class="tag" style="font-size:{int(height*0.085)}px;margin-top:12px">{esc(tagline)}</p></div></div>"""
    elif kind == "hero":
        has_text = bool(title or tagline)
        top = int(height * 0.25) if has_text else int(height * 0.07)
        text = f"""<div style="position:absolute;top:{int(height*0.06)}px;left:0;right:0;text-align:center;display:flex;flex-direction:column;align-items:center;gap:12px">{logo_html}
<h1 style="font-size:{fit(title, height * 0.075, width * 0.85)}px">{esc(title)}</h1><p class="tag" style="font-size:{int(height*0.03)}px">{esc(tagline)}</p></div>""" if has_text else ""
        shot = f'<div style="position:absolute;top:{top}px;left:{int(width*0.07)}px;right:{int(width*0.07)}px;bottom:{int(height*0.07)}px;display:flex;align-items:flex-start;justify-content:center"><img class="shot" src="{imgs[0]}"></div>' if imgs else ""
        body = text + shot
    else:
        has_text = bool(title or tagline)
        top = int(height * 0.2) if has_text else int(height * 0.08)
        text = f"""<div style="position:absolute;top:{int(height*0.05)}px;left:0;right:0;text-align:center"><h1 style="font-size:{int(height*0.065)}px">{esc(title)}</h1>
<p class="tag" style="font-size:{int(height*0.03)}px;margin-top:8px">{esc(tagline)}</p></div>""" if has_text else ""
        gap = int(width * 0.04)
        cells = []
        area = int(height * 0.93) - top
        for i, src in enumerate(imgs):
            label = labels[i] if i < len(labels) else ""
            size = int(height * 0.032)
            lab = f'<div class="label" style="font-size:{size}px">{esc(label)}</div>' if label else ""
            room = area - (size * 2 + 18 if label else 0)
            cells.append(f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px">{lab}<img class="shot" src="{src}" style="max-height:{room}px"></div>')
        body = text + f'<div style="position:absolute;top:{top}px;left:{int(width*0.05)}px;right:{int(width*0.05)}px;bottom:{int(height*0.07)}px;display:flex;align-items:center;gap:{gap}px">' + "".join(cells) + "</div>"
    return head + body + foot + "</body></html>"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compose screenshots into a README hero, a before/after or gallery image, a banner, or a GitHub social preview.")
    parser.add_argument("kind", choices=sorted(SIZES))
    parser.add_argument("output", help="PNG to write; with --theme both, -light and -dark are added to the name")
    parser.add_argument("images", nargs="*", help="Screenshots or SVGs, in order")
    parser.add_argument("--title", default="")
    parser.add_argument("--tagline", default="")
    parser.add_argument("--labels", nargs="*", default=[], help="Captions for compare and gallery, for example Before After")
    parser.add_argument("--logo", help="App icon or logo")
    parser.add_argument("--footer", default="", help="Small line at the bottom, for example the install command")
    parser.add_argument("--accent")
    parser.add_argument("--theme", choices=["light", "dark", "both"], default="light")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--scale", type=float, default=2)
    parser.add_argument("--dark-images", nargs="*", default=[], help="Images for the dark version, in the same order; by default a file named -dark next to a -light one is used")
    parser.add_argument("--bleed", action="store_true", help="social: let the screenshot run off the right edge")
    parser.add_argument("--keep-html", action="store_true", help="Also write the HTML next to the PNG, to tweak by hand")
    args = parser.parse_args(argv)
    if args.kind in ("hero", "compare", "gallery") and not args.images:
        parser.error(f"{args.kind} needs at least one image")
    width, height = SIZES[args.kind]
    width, height = args.width or width, args.height or height
    themes = ["light", "dark"] if args.theme == "both" else [args.theme]
    stem, ext = os.path.splitext(args.output)
    status = 0
    for theme in themes:
        out = f"{stem}-{theme}{ext or '.png'}" if args.theme == "both" else args.output
        images = args.images
        if theme == "dark":
            images = [args.dark_images[i] if i < len(args.dark_images) else dark_variant(p) for i, p in enumerate(args.images)]
            light_only = [p for p in images if p in args.images and not p.lower().endswith(".svg")]
            if light_only and args.theme == "both":
                print("note: no dark screenshot for " + ", ".join(light_only) + "; the dark version shows the light one.", file=sys.stderr)
        doc = page(args.kind, theme, width, height, args.title, args.tagline, images, args.labels, args.accent, args.logo, args.footer, args.bleed)
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as handle:
            handle.write(doc)
            path = handle.name
        if args.keep_html:
            with open(os.path.splitext(out)[0] + ".html", "w", encoding="utf-8") as handle:
                handle.write(doc)
        engine = render.render(path, out, width, height, args.scale, theme == "dark", 0.6)
        os.remove(path)
        if engine:
            print(f"{out} ({width}x{height} @{args.scale:g}x, {engine})")
        else:
            print(f"Could not render {out}.", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
