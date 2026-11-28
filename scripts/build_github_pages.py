#!/usr/bin/env python3
"""Build a GitHub Pages project site with the required repository URL prefix."""
from __future__ import annotations

import argparse
import re
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = Path(tempfile.gettempdir()) / "lesbeauxreper-github-pages"
OWNER = "asala77722"
REPOSITORY = "tubular-nougat-709f97"
NETLIFY_ORIGIN = "https://tubular-nougat-709f97.netlify.app"
PAGES_ORIGIN = f"https://{OWNER}.github.io"
PAGES_PREFIX = f"/{REPOSITORY}"
PAGES_URL = f"{PAGES_ORIGIN}{PAGES_PREFIX}"

# The preview copy is intentionally local-only; the public comparator is comparer.html.
EXCLUDED_FILES = {"apercu-comparateur.html", "_headers"}
EXCLUDED_DIRS = {".git", ".github", "__pycache__", "docs", "node_modules", "scripts", "_site"}

ROOT_LINK_RE = re.compile(
    r"(?P<prefix>\b(?:href|src|action|poster|data-[\w-]+|xlink:href)\s*=\s*[\"'])"
    r"(?P<path>/(?!/)[^\"']*)",
    re.IGNORECASE,
)
CSS_URL_RE = re.compile(r"url\(\s*(?P<quote>[\"']?)/(?P<path>(?!/)[^\"')]+)", re.IGNORECASE)


def should_copy(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        return False
    if path.name in EXCLUDED_FILES or path.name == ".gitignore":
        return False
    # Only ship static files; Python sources and project notes stay in the repository.
    return path.suffix.lower() in {
        ".html", ".css", ".js", ".svg", ".json", ".xml", ".txt",
        ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2",
    }


def rewrite_text(path: Path, text: str) -> str:
    # GitHub Pages project sites are served below /<repository>/, unlike Netlify's root site.
    if path.suffix.lower() == ".html":
        text = ROOT_LINK_RE.sub(lambda match: match.group("prefix") + PAGES_PREFIX + match.group("path"), text)
    elif path.suffix.lower() == ".css":
        text = CSS_URL_RE.sub(
            lambda match: "url(" + match.group("quote") + PAGES_PREFIX + "/" + match.group("path"),
            text,
        )
    # Canonical, Open Graph, JSON-LD, sitemap and robots URLs all point to the Pages site.
    return text.replace(NETLIFY_ORIGIN, PAGES_URL)


def build(output: Path = DEFAULT_OUTPUT) -> int:
    output = output.resolve()
    if output == ROOT or ROOT in output.parents:
        raise SystemExit("Build error: choose an output directory outside the source repository.")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    copied = 0
    for source in ROOT.rglob("*"):
        if not source.is_file() or not should_copy(source):
            continue
        relative = source.relative_to(ROOT)
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix.lower() in {".html", ".css", ".js", ".xml", ".txt"}:
            text = source.read_text(encoding="utf-8")
            destination.write_text(rewrite_text(source, text), encoding="utf-8")
        else:
            shutil.copy2(source, destination)
        copied += 1

    if not (output / "index.html").is_file() or not (output / "comparer.html").is_file():
        raise SystemExit("Build error: index.html or comparer.html is missing from the Pages output.")

    # Keep GitHub Pages from applying Jekyll transformations to these static files.
    (output / ".nojekyll").write_text("", encoding="utf-8")

    # Guard against publishing stale Netlify canonicals or broken root-relative links.
    bad_netlify = []
    bad_root_links = []
    for html in output.rglob("*.html"):
        text = html.read_text(encoding="utf-8")
        if NETLIFY_ORIGIN in text:
            bad_netlify.append(str(html.relative_to(output)))
        for match in re.finditer(r"\b(?:href|src|action|poster)\s*=\s*[\"'](/(?!/)[^\"']*)", text, re.IGNORECASE):
            value = match.group(1)
            if not (value == PAGES_PREFIX or value.startswith(PAGES_PREFIX + "/")):
                bad_root_links.append((str(html.relative_to(output)), value))
    if bad_netlify or bad_root_links:
        raise SystemExit(f"Build verification failed: Netlify={bad_netlify}; root links={bad_root_links[:10]}")

    print(f"GitHub Pages site ready: {copied} static files in {output}")
    print(f"Public URL: {PAGES_URL}/")
    return copied


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="temporary Pages artifact directory")
    build(parser.parse_args().output)
