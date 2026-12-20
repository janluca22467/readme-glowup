#!/usr/bin/env python3
import argparse
import os
import plistlib
import shutil
import subprocess
import sys


def wrap(binary, out_dir=None, bundle_id=None, name=None):
    binary = os.path.abspath(binary)
    name = name or os.path.basename(binary)
    out_dir = out_dir or os.path.join(os.path.dirname(binary), "..")
    app = os.path.abspath(os.path.join(out_dir, name + ".app"))
    if os.path.exists(app):
        shutil.rmtree(app)
    macos = os.path.join(app, "Contents", "MacOS")
    os.makedirs(macos)
    shutil.copy2(binary, os.path.join(macos, os.path.basename(binary)))
    info = {
        "CFBundleExecutable": os.path.basename(binary),
        "CFBundleIdentifier": bundle_id or os.path.basename(binary),
        "CFBundleName": name,
        "CFBundlePackageType": "APPL",
        "NSPrincipalClass": "NSApplication",
        "NSHighResolutionCapable": True,
    }
    with open(os.path.join(app, "Contents", "Info.plist"), "wb") as handle:
        plistlib.dump(info, handle)
    if shutil.which("codesign"):
        subprocess.run(["codesign", "-s", "-", "--force", app], capture_output=True)
    return app


def main(argv=None):
    parser = argparse.ArgumentParser(description="Wrap a bare macOS executable, such as a Swift package build, in a minimal .app so its windows become active and look normal in screenshots.")
    parser.add_argument("binary", help="For example .build/debug/MyApp")
    parser.add_argument("--out", help="Folder for the .app; defaults to the folder above the binary, inside .build")
    parser.add_argument("--bundle-id", help="Defaults to the executable name, so the app keeps reading the same preferences domain it uses without a bundle")
    parser.add_argument("--name")
    args = parser.parse_args(argv)
    app = wrap(args.binary, args.out, args.bundle_id, args.name)
    print(app)
    print(f"Start it with: open -n \"{app}\" --args -AppleLanguages '(en)' -AppleLocale en_US", file=sys.stderr)
    print(f"Remove it afterwards with: rm -rf \"{app}\"", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
