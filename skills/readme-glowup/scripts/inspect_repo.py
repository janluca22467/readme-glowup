#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp4", ".mov")
SAMPLE_DIRS = {"examples", "example", "demo", "demos", "samples", "sample", "tests", "test", "fixtures", "testdata"}
SKIP_DIRS = {".git", "node_modules", ".build", "build", "dist", "target", ".venv", "venv", "__pycache__", "DerivedData", ".next", "Pods", ".swiftpm"}

LICENSES = [
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("Apache-2.0", r"Apache License\s*\n?\s*Version 2\.0"),
    ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE\s*\n?\s*Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE\s*\n?\s*Version 2"),
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE"),
    ("MPL-2.0", r"Mozilla Public License,? (?:Version|v\.) ?2\.0"),
    ("BSD-3-Clause", r"Neither the name of"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("Unlicense", r"This is free and unencumbered software"),
    ("CC-BY-4.0", r"Creative Commons Attribution 4\.0"),
]


def read(path, limit=200000):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read(limit)
    except OSError:
        return ""


def git(root, *args):
    try:
        result = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def parse_remote(url):
    match = re.search(r"github\.com[:/]([^/]+)/([^/\s]+?)(?:\.git)?/?$", url or "")
    if not match:
        return None
    return {"owner": match.group(1), "repo": match.group(2), "url": f"https://github.com/{match.group(1)}/{match.group(2)}"}


def detect_license(root):
    for name in os.listdir(root):
        if re.match(r"(?i)^(licen[cs]e|copying)(\.md|\.txt)?$", name):
            text = read(os.path.join(root, name), 20000)
            for spdx, pattern in LICENSES:
                if re.search(pattern, text, re.I):
                    return {"spdx": spdx, "file": name}
            return {"spdx": None, "file": name}
    return None


def walk(root):
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".") or d in {".github"}]
        for name in files:
            yield os.path.relpath(os.path.join(current, name), root)


def detect_stack(root, files):
    names = {os.path.basename(f) for f in files}
    tops = set(os.listdir(root))
    stack = {"languages": [], "kinds": [], "platforms": [], "frameworks": [], "package": None, "min_versions": {}}

    def add(key, value):
        if value and value not in stack[key]:
            stack[key].append(value)

    if "Package.swift" in tops or any(f.endswith(".xcodeproj/project.pbxproj") for f in files) or any(f.endswith(".swift") for f in files):
        add("languages", "swift")
        manifest = read(os.path.join(root, "Package.swift"))
        for platform, label in (("macOS", "macos"), ("iOS", "ios"), ("watchOS", "watchos"), ("tvOS", "tvos"), ("visionOS", "visionos")):
            found = re.search(r"\." + platform + r"\(\s*(?:\.v(\d+)(?:_(\d+))?|\"(\d+(?:\.\d+)?))", manifest)
            if found or re.search(r"\." + platform + r"\b", manifest):
                add("platforms", label)
            if found:
                major = found.group(1) or found.group(3)
                stack["min_versions"][label] = major + ("." + found.group(2) if found.group(2) else "")
        swift_text = ""
        for f in [f for f in files if f.endswith(".swift") and not set(f.lower().split("/")[:-1]) & SAMPLE_DIRS][:80]:
            swift_text += read(os.path.join(root, f), 30000)
        if "import SwiftUI" in swift_text:
            add("frameworks", "swiftui")
        if "import AppKit" in swift_text or "NSApplication" in swift_text:
            add("platforms", "macos")
        if "import UIKit" in swift_text:
            add("platforms", "ios")
        if "MenuBarExtra" in swift_text or "NSStatusItem" in swift_text:
            add("kinds", "menu-bar-app")
        if re.search(r"@main\s+struct\s+\w+\s*:\s*App\b", swift_text) or "NSApplicationMain" in swift_text or "NSApplication.shared" in swift_text:
            add("kinds", "gui-app")
        if ".executableTarget" in manifest and "gui-app" not in stack["kinds"]:
            add("kinds", "cli")
        if ".library(" in manifest:
            add("kinds", "library")
    if "package.json" in tops:
        add("languages", "javascript")
        try:
            pkg = json.loads(read(os.path.join(root, "package.json")))
        except ValueError:
            pkg = {}
        stack["package"] = pkg.get("name")
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        if "typescript" in deps or "tsconfig.json" in tops:
            add("languages", "typescript")
        for dep, label in (("react", "react"), ("next", "nextjs"), ("vue", "vue"), ("svelte", "svelte"), ("@sveltejs/kit", "sveltekit"), ("astro", "astro"), ("electron", "electron"), ("express", "express"), ("tailwindcss", "tailwindcss"), ("vite", "vite"), ("@modelcontextprotocol/sdk", "mcp")):
            if dep in deps:
                add("frameworks", label)
        if pkg.get("bin"):
            add("kinds", "cli")
        if any(x in deps for x in ("react", "vue", "svelte", "next", "astro", "@sveltejs/kit")) or "index.html" in tops:
            add("kinds", "web-app")
        if "electron" in deps:
            add("kinds", "gui-app")
    if {"pyproject.toml", "setup.py", "requirements.txt"} & tops:
        add("languages", "python")
        meta = read(os.path.join(root, "pyproject.toml")) + read(os.path.join(root, "requirements.txt"))
        for dep, label in (("fastapi", "fastapi"), ("django", "django"), ("flask", "flask"), ("streamlit", "streamlit"), ("torch", "pytorch"), ("mcp", "mcp")):
            if re.search(r"(?im)^\s*\"?" + dep + r"\b", meta) or re.search(r"[\"']" + dep + r"[\"'>=<~\s]", meta):
                add("frameworks", label)
        if "[project.scripts]" in meta or "console_scripts" in meta:
            add("kinds", "cli")
        match = re.search(r"(?m)^name\s*=\s*\"([^\"]+)\"", meta)
        if match:
            stack["package"] = match.group(1)
    if "Cargo.toml" in tops:
        add("languages", "rust")
        if "[[bin]]" in read(os.path.join(root, "Cargo.toml")) or os.path.exists(os.path.join(root, "src", "main.rs")):
            add("kinds", "cli")
    if "go.mod" in tops:
        add("languages", "go")
        if "main.go" in names:
            add("kinds", "cli")
    if any(f.endswith(".csproj") for f in files):
        add("languages", "csharp")
    if any(f.startswith("skills/") and f.endswith("SKILL.md") for f in files) or "SKILL.md" in tops:
        add("kinds", "agent-skill")
    if ".claude-plugin" in tops:
        add("kinds", "claude-code-plugin")
    if "Dockerfile" in tops or any(re.match(r"(docker-)?compose\.ya?ml$", n) for n in tops):
        add("frameworks", "docker")
    if not stack["kinds"] and stack["languages"]:
        add("kinds", "library")
    return stack


def main(argv=None):
    parser = argparse.ArgumentParser(description="Collect what a README needs to know about a repository, as JSON.")
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root)
    files = list(walk(root))
    readme = next((f for f in os.listdir(root) if re.match(r"(?i)^readme(\.md|\.markdown)?$", f)), None)
    text = read(os.path.join(root, readme)) if readme else ""
    remote = parse_remote(git(root, "remote", "get-url", "origin"))
    workflows = []
    wf_dir = os.path.join(root, ".github", "workflows")
    if os.path.isdir(wf_dir):
        for name in sorted(os.listdir(wf_dir)):
            if name.endswith((".yml", ".yaml")):
                match = re.search(r"(?m)^name:\s*[\"']?([^\"'\n]+)", read(os.path.join(wf_dir, name)))
                workflows.append({"file": name, "name": match.group(1).strip() if match else name})
    images = [f for f in files if f.lower().endswith(IMAGE_EXT)]
    info = {
        "root": root,
        "name": os.path.basename(root),
        "remote": remote,
        "default_branch": git(root, "rev-parse", "--abbrev-ref", "origin/HEAD").replace("origin/", "") or git(root, "branch", "--show-current") or None,
        "latest_tag": git(root, "describe", "--tags", "--abbrev=0") or None,
        "license": detect_license(root),
        "readme": {"file": readme, "lines": text.count("\n") + 1 if text else 0, "headings": re.findall(r"(?m)^#{1,3}\s+(.+)$", text)[:40], "images": len(re.findall(r"!\[|<img\b", text))} if readme else None,
        "stack": detect_stack(root, files),
        "workflows": workflows,
        "images": images[:60],
        "has": {name: os.path.exists(os.path.join(root, name)) for name in ("CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md", "docs")},
    }
    json.dump(info, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
