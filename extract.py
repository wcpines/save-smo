#!/usr/bin/env python3
"""Extract clean content from a Notion HTML scrape."""
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

SRC = Path("/sessions/funny-youthful-bardeen/mnt/Documents/scraped.html")
OUT_MD = Path("/sessions/funny-youthful-bardeen/mnt/outputs/content.md")
OUT_TXT = Path("/sessions/funny-youthful-bardeen/mnt/outputs/content.txt")
OUT_STRUCT = Path("/sessions/funny-youthful-bardeen/mnt/outputs/structure.txt")

html = SRC.read_text(encoding="utf-8")
soup = BeautifulSoup(html, "lxml")

# Find the main page content - Notion uses notion-page-content or main role
main = soup.find("main") or soup.find(attrs={"class": re.compile("notion-page-content")})
if not main:
    # fallback: look for the largest text-bearing div
    main = soup.body

# Strip scripts/styles
for tag in main.find_all(["script", "style", "svg", "noscript"]):
    tag.decompose()

# Helper: get text from a notion block
def block_text(el):
    if el is None:
        return ""
    txt = el.get_text(" ", strip=True)
    return re.sub(r"\s+", " ", txt).strip()

# Walk and emit markdown-ish lines using class hints
lines = []
seen = set()

def emit(line):
    line = line.rstrip()
    if not line:
        if lines and lines[-1] != "":
            lines.append("")
        return
    if line in seen and len(line) < 80:
        return
    seen.add(line)
    lines.append(line)

# Notion class hints
HEADING_CLASSES = {
    "notion-header-block": "#",
    "notion-sub_header-block": "##",
    "notion-sub_sub_header-block": "###",
}

processed_ids = set()

def walk(el, depth=0):
    if el is None or isinstance(el, NavigableString):
        return
    cls = " ".join(el.get("class", []))
    block_id = el.get("data-block-id")

    # Header detection
    for hc, marker in HEADING_CLASSES.items():
        if hc in cls:
            txt = block_text(el)
            if txt:
                emit("")
                emit(f"{marker} {txt}")
                emit("")
            return

    if "notion-text-block" in cls:
        txt = block_text(el)
        if txt:
            emit(txt)
            emit("")
        return

    if "notion-bulleted_list-block" in cls:
        txt = block_text(el)
        if txt:
            emit(f"- {txt}")
        return

    if "notion-numbered_list-block" in cls:
        txt = block_text(el)
        if txt:
            emit(f"1. {txt}")
        return

    if "notion-quote-block" in cls:
        txt = block_text(el)
        if txt:
            emit(f"> {txt}")
            emit("")
        return

    if "notion-callout-block" in cls:
        txt = block_text(el)
        if txt:
            emit(f"> [!NOTE] {txt}")
            emit("")
        return

    if "notion-divider-block" in cls:
        emit("---")
        return

    if "notion-toggle-block" in cls:
        # Just dump the text content
        txt = block_text(el)
        if txt:
            emit(f"<details><summary>{txt[:100]}...</summary>")
            emit(f"{txt}")
            emit("</details>")
        return

    if "notion-image-block" in cls:
        img = el.find("img")
        if img and img.get("src"):
            alt = img.get("alt", "image")
            emit(f"![{alt}]({img['src']})")
            emit("")
        return

    # Recurse for unknown block types
    for child in el.children:
        if not isinstance(child, NavigableString):
            walk(child, depth + 1)

walk(main)

# Also extract all links for reference
links = []
for a in main.find_all("a"):
    href = a.get("href")
    text = block_text(a)
    if href and text and not href.startswith("#"):
        links.append((text, href))

# Write outputs
OUT_MD.parent.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text("\n".join(lines), encoding="utf-8")

# Plain text fallback
plain = main.get_text("\n", strip=True)
plain = re.sub(r"\n{3,}", "\n\n", plain)
OUT_TXT.write_text(plain, encoding="utf-8")

# Structure dump
struct_lines = []
for el in main.find_all(attrs={"class": re.compile("notion-.*-block")}):
    cls = [c for c in el.get("class", []) if c.startswith("notion-") and c.endswith("-block")]
    if cls:
        txt = block_text(el)[:120]
        struct_lines.append(f"{cls[0]:40s} | {txt}")
OUT_STRUCT.write_text("\n".join(struct_lines), encoding="utf-8")

print(f"Wrote {OUT_MD} ({OUT_MD.stat().st_size} bytes, {len(lines)} lines)")
print(f"Wrote {OUT_TXT} ({OUT_TXT.stat().st_size} bytes)")
print(f"Wrote {OUT_STRUCT} ({len(struct_lines)} blocks)")
print(f"Found {len(links)} external links")
