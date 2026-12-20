#!/usr/bin/env python3
import argparse
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
]
CHROME_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"]


def find_chrome():
    if os.environ.get("CHROME_PATH") and os.path.exists(os.environ["CHROME_PATH"]):
        return os.environ["CHROME_PATH"]
    for path in CHROME_PATHS:
        if os.path.exists(path):
            return path
    for name in CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return found
    return None


def to_url(target):
    if "://" in target:
        return target
    return pathlib.Path(os.path.abspath(target)).as_uri()


def render_chrome(chrome, url, out, width, height, scale, dark, delay):
    with tempfile.TemporaryDirectory() as profile:
        command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                   f"--user-data-dir={profile}", f"--window-size={width},{height}",
                   f"--force-device-scale-factor={scale}", f"--virtual-time-budget={int(delay * 1000)}",
                   "--default-background-color=00000000", f"--screenshot={os.path.abspath(out)}", url]
        if dark:
            command.insert(1, "--force-dark-mode")
            command.insert(1, "--blink-settings=preferredColorScheme=0")
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
        return result.returncode == 0 and os.path.exists(out)


def render_webkit(url, out, width, height, scale, dark, delay):
    script = os.path.join(HERE, "render_webkit.swift")
    command = ["swift", script, url, os.path.abspath(out), str(width), str(height), str(scale), "dark" if dark else "light", str(delay)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=240)
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
    return result.returncode == 0 and os.path.exists(out)


def render(target, out, width=1280, height=640, scale=2, dark=False, delay=0.5, engine="auto"):
    url = to_url(target)
    if os.path.exists(out):
        os.remove(out)
    chrome = find_chrome() if engine in ("auto", "chrome") else None
    if chrome and render_chrome(chrome, url, out, width, height, scale, dark, delay):
        return "chrome"
    if engine in ("auto", "webkit") and platform.system() == "Darwin" and shutil.which("swift"):
        if render_webkit(url, out, width, height, scale, dark, delay):
            return "webkit"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render an HTML page, SVG or URL to a PNG with headless Chrome, or with WebKit on macOS.")
    parser.add_argument("target", help="HTML or SVG file, or a URL such as http://localhost:3000")
    parser.add_argument("output", help="PNG file to write")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=640)
    parser.add_argument("--scale", type=float, default=2)
    parser.add_argument("--dark", action="store_true", help="Render with a dark color scheme")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds to wait after load, for fonts and animations")
    parser.add_argument("--engine", choices=["auto", "chrome", "webkit"], default="auto")
    args = parser.parse_args(argv)
    engine = render(args.target, args.output, args.width, args.height, args.scale, args.dark, args.delay, args.engine)
    if not engine:
        print("Could not render. Install Chrome, Chromium or Edge, set CHROME_PATH, or run on macOS with Xcode command line tools.", file=sys.stderr)
        return 1
    print(f"{args.output} ({engine})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
