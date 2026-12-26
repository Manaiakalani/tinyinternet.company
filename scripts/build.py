#!/usr/bin/env python3
"""Build the deployable homepage from an explicit runtime-file allowlist."""

from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "dist"
FILES = (
    "index.html",
    "styles.css",
    "values-lines.css",
    "parallax.js",
    "favicon.ico",
    "favicon.svg",
    "apple-touch-icon.png",
    "og-image.jpg",
    "robots.txt",
    "sitemap.xml",
    "background/hero-desktop-2560.webp",
    "background/hero-mobile-1080.webp",
    "fonts/albert-sans-latin.woff2",
    "fonts/besley-500-latin.woff2",
    "fonts/besley-700-latin.woff2",
    "fonts/OFL.txt",
    "logo/mark-desktop.svg",
    "ui/values-sign-frame.webp",
)


def check_local_references() -> None:
    html = (OUTPUT / "index.html").read_text()
    references = re.findall(r"\b(?:href|src)=[\"']([^\"']+)", html)
    for stylesheet in ("styles.css", "values-lines.css"):
        css = (OUTPUT / stylesheet).read_text()
        references.extend(re.findall(r"url\([\"']?([^\"')]+)", css))
        references.extend(re.findall(r"@import\s+[\"']([^\"']+)", css))

    for reference in references:
        if reference.startswith(("https://", "http://", "mailto:", "#", "data:")):
            continue
        relative = reference.split("?", 1)[0].split("#", 1)[0]
        if relative and not (OUTPUT / relative).is_file():
            raise RuntimeError(f"Missing deployed asset: {reference}")


def main() -> None:
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    for relative in FILES:
        source = ROOT / relative
        if not source.is_file():
            raise FileNotFoundError(f"Missing source file: {relative}")
        destination = OUTPUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    check_local_references()
    size = sum(path.stat().st_size for path in OUTPUT.rglob("*") if path.is_file())
    print(f"Built {len(FILES)} files in dist/ ({size / 1024:.0f} KiB)")


if __name__ == "__main__":
    main()
