#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

KIND_TOPICS = {
    "menu-bar-app": ["menubar-app", "macos-app"],
    "gui-app": ["desktop-app"],
    "cli": ["cli", "command-line-tool"],
    "library": ["library"],
    "web-app": ["web-app"],
    "agent-skill": ["agent-skills", "claude-code", "codex", "ai-agents"],
    "claude-code-plugin": ["claude-code", "claude-code-plugin"],
}
PLATFORM_TOPICS = {"macos": ["macos"], "ios": ["ios", "iphone"], "watchos": ["watchos"], "visionos": ["visionos"]}
KEYWORDS = {
    "open source alternative": "open-source-alternative", "self-hosted": "self-hosted", "selfhosted": "self-hosted",
    "privacy": "privacy", "local-first": "local-first", "offline": "offline-first", "llm": "llm", "ollama": "ollama",
    "openai": "openai", "claude": "claude", "mcp": "mcp", "model context protocol": "mcp", "home assistant": "home-assistant",
    "dark mode": "dark-mode", "accessibility": "accessibility", "productivity": "productivity",
    "automation": "automation", "dashboard": "dashboard", "chrome extension": "chrome-extension", "vs code": "vscode-extension",
    "obsidian": "obsidian", "raspberry pi": "raspberry-pi", "docker": "docker", "3d printing": "3d-printing",
    "speech recognition": "speech-recognition", "text to speech": "text-to-speech", "wake word": "wake-word",
    "desktop pet": "desktop-pet", "game": "game", "linter": "linter", "screenshot": "screenshots",
}
VALID = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")


def inspect(root):
    result = subprocess.run([sys.executable, os.path.join(HERE, "inspect_repo.py"), root], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def normalize(topic):
    topic = re.sub(r"[^a-z0-9-]+", "-", topic.lower()).strip("-")
    topic = re.sub(r"-{2,}", "-", topic)
    return topic[:50]


def suggest(info, readme_text="", extra=()):
    stack = info["stack"]
    ordered = []

    def add(*topics):
        for topic in topics:
            topic = normalize(topic)
            if topic and VALID.match(topic) and topic not in ordered:
                ordered.append(topic)

    add(*extra)
    for kind in stack.get("kinds", []):
        add(*KIND_TOPICS.get(kind, []))
    for platform in stack.get("platforms", []):
        add(*PLATFORM_TOPICS.get(platform, [platform]))
    add(*stack.get("languages", []))
    add(*stack.get("frameworks", []))
    lowered = readme_text.lower()
    for phrase, topic in KEYWORDS.items():
        if re.search(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])", lowered):
            add(topic)
    return ordered[:20]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Suggest up to 20 GitHub topics, and set them with --apply.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--add", nargs="*", default=[], help="Topics to put first, for example the problem the project solves")
    parser.add_argument("--description", help="With --apply: also set the repository description")
    parser.add_argument("--homepage", help="With --apply: also set the website link")
    parser.add_argument("--apply", action="store_true", help="Write the topics to GitHub with the gh CLI")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    info = inspect(args.root)
    readme = (info.get("readme") or {}).get("file")
    text = ""
    if readme:
        with open(os.path.join(info["root"], readme), encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    topics = suggest(info, text, args.add)
    if args.json:
        json.dump(topics, sys.stdout)
        sys.stdout.write("\n")
    else:
        print(" ".join(topics))
    if args.apply:
        remote = info.get("remote")
        if not remote:
            print("No GitHub remote named origin; nothing applied.", file=sys.stderr)
            return 2
        command = ["gh", "repo", "edit", f"{remote['owner']}/{remote['repo']}", "--add-topic", ",".join(topics)]
        if args.description:
            command += ["--description", args.description]
        if args.homepage:
            command += ["--homepage", args.homepage]
        return subprocess.run(command).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
