#!/usr/bin/env python3
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def build_filters(fps, width, crop):
    parts = []
    if crop:
        w, h, x, y = crop.split(":")
        parts.append(f"crop={w}:{h}:{x}:{y}")
    parts.append(f"fps={fps}")
    parts.append(f"scale={width}:-1:flags=lanczos")
    return ",".join(parts)


def make(source, output, start=0.0, duration=None, fps=12, width=760, colors=128, crop=None, ffmpeg=None):
    ffmpeg = ffmpeg or shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found. Install it, for example with brew install ffmpeg.")
    trim = ["-ss", str(start)] + (["-t", str(duration)] if duration else [])
    filters = build_filters(fps, width, crop)
    with tempfile.TemporaryDirectory() as tmp:
        palette = os.path.join(tmp, "palette.png")
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", *trim, "-i", source, "-vf", f"{filters},palettegen=max_colors={colors}:stats_mode=diff", palette], check=True)
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", *trim, "-i", source, "-i", palette, "-lavfi",
                        f"{filters}[v];[v][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-loop", "0", output], check=True)
    return os.path.getsize(output)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Turn a screen recording into a small, sharp README GIF with ffmpeg.")
    parser.add_argument("source", help="Recording, for example from screencapture -v, QuickTime or xcrun simctl io recordVideo")
    parser.add_argument("output")
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--fps", type=int, default=12)
    parser.add_argument("--width", type=int, default=760, help="Output width in pixels; 640 to 900 suits a README")
    parser.add_argument("--colors", type=int, default=128)
    parser.add_argument("--crop", help="w:h:x:y in source pixels")
    args = parser.parse_args(argv)
    try:
        size = make(args.source, args.output, args.start, args.duration, args.fps, args.width, args.colors, args.crop)
    except (RuntimeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    note = "" if size < 5 * 1048576 else "  Over 5 MB: lower --fps, --width or --colors, or cut it shorter."
    print(f"{args.output} {size / 1048576:.1f} MB{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
