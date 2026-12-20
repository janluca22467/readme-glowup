import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "readme-glowup", "scripts")
sys.path.insert(0, SCRIPTS)


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inspect_repo = load("inspect_repo")
badges = load("badges")
topics = load("topics")
term_svg = load("term_svg")
check_readme = load("check_readme")
showcase = load("showcase")
make_gif = load("make_gif")
wrap_app = load("wrap_app")

MIT = "MIT License\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\n"


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def run(script, *args, cwd=None):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True, cwd=cwd)


class Inspect(unittest.TestCase):
    def test_swift_mac_app(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "LICENSE", MIT)
            write(d, "Package.swift", 'let package = Package(name: "Plantly", platforms: [.macOS(.v14)], targets: [.executableTarget(name: "Plantly")])')
            write(d, "Sources/App.swift", "import SwiftUI\n@main\nstruct PlantlyApp: App { var body: some Scene { MenuBarExtra(\"P\") { } } }\n")
            write(d, "examples/Other/Sources/Main.swift", "import UIKit\n")
            write(d, ".github/workflows/ci.yml", "name: Build\non: push\n")
            subprocess.run(["git", "init", "-q", d])
            subprocess.run(["git", "-C", d, "remote", "add", "origin", "git@github.com:someone/plantly.git"])
            info = json.loads(run("inspect_repo.py", d).stdout)
            self.assertEqual(info["license"]["spdx"], "MIT")
            self.assertEqual(info["remote"]["repo"], "plantly")
            self.assertIn("macos", info["stack"]["platforms"])
            self.assertNotIn("ios", info["stack"]["platforms"])
            self.assertIn("swiftui", info["stack"]["frameworks"])
            self.assertIn("menu-bar-app", info["stack"]["kinds"])
            self.assertEqual(info["workflows"][0]["name"], "Build")
            self.assertEqual(info["stack"]["min_versions"], {"macos": "14"})

    def test_node_web_and_cli(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "package.json", json.dumps({"name": "tool", "bin": {"tool": "x.js"}, "dependencies": {"react": "1"}, "devDependencies": {"typescript": "5"}}))
            stack = json.loads(run("inspect_repo.py", d).stdout)["stack"]
            self.assertEqual(stack["languages"], ["javascript", "typescript"])
            self.assertIn("cli", stack["kinds"])
            self.assertIn("web-app", stack["kinds"])

    def test_remote_parsing(self):
        self.assertEqual(inspect_repo.parse_remote("https://github.com/a/b.git")["url"], "https://github.com/a/b")
        self.assertIsNone(inspect_repo.parse_remote("https://gitlab.com/a/b"))


class Badges(unittest.TestCase):
    def info(self, **extra):
        base = {"remote": {"owner": "o", "repo": "r", "url": "https://github.com/o/r"}, "default_branch": "main",
                "latest_tag": None, "license": {"spdx": "GPL-3.0", "file": "LICENSE"},
                "stack": {"platforms": ["macos"], "languages": ["swift"]}, "workflows": [{"file": "ci.yml", "name": "CI"}]}
        base.update(extra)
        return base

    def test_escapes_hyphens_and_skips_missing_release(self):
        built = badges.build(self.info(), min_version="14")
        kinds = [b[0] for b in built]
        self.assertEqual(kinds, ["ci", "license", "platform", "language"])
        license_url = built[1][2]
        self.assertIn("GPL--3.0", license_url)
        self.assertIn("macOS%2014%2B", built[2][2])

    def test_release_when_tagged(self):
        self.assertIn("release", [b[0] for b in badges.build(self.info(latest_tag="v1.0.0"))])

    def test_render_formats(self):
        built = badges.build(self.info())
        self.assertTrue(badges.render(built, "html").startswith('<p align="center">'))
        self.assertIn("[![CI status]", badges.render(built, "markdown"))


class Topics(unittest.TestCase):
    def test_valid_and_limited(self):
        info = {"stack": {"kinds": ["menu-bar-app", "agent-skill"], "platforms": ["macos"], "languages": ["swift"], "frameworks": ["swiftui"]}}
        found = topics.suggest(info, "Works offline. Uses Ollama and Home Assistant. A Readme.", ["Plant Care", "plant_care"])
        self.assertEqual(found[0], "plant-care")
        self.assertIn("home-assistant", found)
        self.assertIn("ollama", found)
        self.assertNotIn("readme", found)
        self.assertLessEqual(len(found), 20)
        for topic in found:
            self.assertRegex(topic, r"^[a-z0-9][a-z0-9-]{0,49}$")


class Terminal(unittest.TestCase):
    def test_colors_and_escaping(self):
        theme = term_svg.THEMES["dark"]
        lines = term_svg.parse("\x1b[1;32mok\x1b[0m <a&b>\n\x1b[38;5;208mx\x1b[38;2;1;2;3my\x1b[0m\n\n", theme)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0][0][1]["bold"])
        self.assertEqual(lines[0][0][1]["fg"], theme["ansi"][2])
        self.assertEqual(lines[1][1][1]["fg"], "#010203")
        svg = term_svg.build_svg(lines, "dark", "t", "run")
        self.assertIn("&lt;a&amp;b&gt;", svg)
        self.assertTrue(svg.startswith("<svg"))

    def test_carriage_return_keeps_last_state(self):
        lines = term_svg.parse("10%\r50%\r100% done\n", term_svg.THEMES["light"])
        self.assertEqual("".join(t for t, _ in lines[0]), "100% done")

    def test_cli_runs_command(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "o.svg")
            result = run("term_svg.py", out, "--cmd", "printf 'hello\\n'", "--theme", "light")
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(out) as handle:
                content = handle.read()
            self.assertIn("hello", content)
            self.assertIn("printf", content)


class CheckReadme(unittest.TestCase):
    def findings(self, text, files=(), kinds=()):
        with tempfile.TemporaryDirectory() as d:
            for rel in files:
                write(d, rel, "x")
            path = write(d, "README.md", text)
            return [f["rule"] for f in check_readme.check(path, kinds)]

    def test_good_readme_is_clean(self):
        text = "# Tool\n\nA tool that does one thing well.\n\n![Main window](docs/a.png)\n\n## Install\n\n```bash\nbrew install tool\n```\n\nSee [usage](#install).\n\n## License\n\nMIT\n"
        self.assertEqual(self.findings(text, ["docs/a.png"], ["gui-app"]), [])

    def test_problems_are_found(self):
        text = ("# A\n# B\n\n![](missing.png)\n<img src=\"https://github.com/o/r/blob/main/x.png\">\n"
                "[jump](#nowhere)\nSee /Users/someone/project\nTODO write this\n#### deep\n")
        found = self.findings(text, kinds=["cli"])
        for rule in ["missing-alt", "broken-path", "blob-image", "dead-anchor", "local-path", "placeholder", "several-h1", "heading-skip", "no-install"]:
            self.assertIn(rule, found)

    def test_code_blocks_are_ignored(self):
        text = "# T\n\nDoes a thing.\n\n## Install\n\n```bash\ncat /Users/me/x TODO\n```\n"
        found = self.findings(text)
        self.assertNotIn("placeholder", found)

    def test_app_without_visual(self):
        text = "# T\n\nDoes a thing.\n\n## Install\n\nDownload it.\n"
        self.assertIn("no-visual", self.findings(text, kinds=["gui-app"]))
        self.assertNotIn("no-visual", self.findings(text, kinds=["library"]))

    def test_strict_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            path = write(d, "README.md", "# T\n\n![](x.png)\n")
            self.assertEqual(run("check_readme.py", path, "--strict").returncode, 1)


class Showcase(unittest.TestCase):
    def test_page_embeds_images_and_escapes_text(self):
        with tempfile.TemporaryDirectory() as d:
            img = write(d, "a.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>')
            doc = showcase.page("compare", "dark", 1600, 800, "A <b>", "t", [img, img], ["Before", "After"], None, None, "")
            self.assertIn("data:image/svg+xml;base64,", doc)
            self.assertIn("A &lt;b&gt;", doc)
            self.assertEqual(doc.count('class="shot"'), 2)
            self.assertIn("Before", doc)

    @unittest.skipUnless(platform.system() == "Darwin" and shutil.which("swift"), "needs macOS WebKit")
    def test_renders_png(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "s.png")
            result = run("showcase.py", "banner", out, "--title", "Test", "--tagline", "Line", "--scale", "1")
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(out, "rb") as handle:
                head = handle.read(24)
            self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
            width = int.from_bytes(head[16:20], "big")
            height = int.from_bytes(head[20:24], "big")
            self.assertEqual((width, height), (1600, 400))


class DarkVariant(unittest.TestCase):
    def test_finds_dark_sibling(self):
        with tempfile.TemporaryDirectory() as d:
            light = write(d, "main-light.png", "x")
            dark = write(d, "main-dark.png", "x")
            alone = write(d, "solo-light.png", "x")
            self.assertEqual(showcase.dark_variant(light), dark)
            self.assertEqual(showcase.dark_variant(alone), alone)


class Weight(unittest.TestCase):
    def test_heavy_page(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("a.png", "b.png", "c.png"):
                with open(os.path.join(d, name), "wb") as handle:
                    handle.write(b"0" * (3 * 1024 * 1024))
            path = write(d, "README.md", "# T\n\nA thing.\n\n## Install\n\nx\n\n![a](a.png) ![b](b.png) ![c](c.png)\n")
            rules = [f["rule"] for f in check_readme.check(path)]
            self.assertIn("heavy-page", rules)


@unittest.skipUnless(platform.system() == "Darwin", "macOS only")
class Wrap(unittest.TestCase):
    def test_wraps_binary(self):
        import plistlib
        with tempfile.TemporaryDirectory() as d:
            binary = write(d, "debug/Tool", "#!/bin/sh\n")
            app = wrap_app.wrap(binary)
            self.assertTrue(app.endswith("Tool.app"))
            with open(os.path.join(app, "Contents", "Info.plist"), "rb") as handle:
                info = plistlib.load(handle)
            self.assertEqual(info["CFBundleIdentifier"], "Tool")
            self.assertTrue(os.path.exists(os.path.join(app, "Contents", "MacOS", "Tool")))


class Gif(unittest.TestCase):
    def test_filters(self):
        self.assertEqual(make_gif.build_filters(12, 760, None), "fps=12,scale=760:-1:flags=lanczos")
        self.assertTrue(make_gif.build_filters(10, 600, "100:50:0:0").startswith("crop=100:50:0:0,"))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_makes_gif(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "in.mp4")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1:size=320x240:rate=10", src], check=True)
            out = os.path.join(d, "out.gif")
            size = make_gif.make(src, out, width=160, fps=5)
            self.assertGreater(size, 0)
            with open(out, "rb") as handle:
                self.assertEqual(handle.read(6), b"GIF89a")


if __name__ == "__main__":
    unittest.main()
