"""Blog post processor.

Discovers markdown files in a directory, parses front matter,
and converts them to HTML using the markdown library.
"""

import os
from datetime import datetime

import markdown


def extract_front_matter(content):
    """Extract simple key: value front matter from --- delimiters."""
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content
    meta_raw = parts[1].strip()
    body = parts[2].strip()
    meta = {}
    for line in meta_raw.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, body


def parse_blog_post(filepath, filename):
    """Parse a single .md file into a post dict."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    meta, body = extract_front_matter(content)

    slug = filename.rsplit(".", 1)[0]
    title = meta.get("title", slug.replace("-", " ").replace("_", " ").title())
    date_str = meta.get("date", "")
    summary = meta.get("summary", "")

    if not date_str:
        mtime = os.path.getmtime(filepath)
        date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")

    html_content = markdown.markdown(
        body, extensions=["fenced_code", "tables"]
    )

    return {
        "slug": slug,
        "title": title,
        "date": date_str,
        "summary": summary,
        "html_content": html_content,
        "url": f"blog/{slug}.html",
    }


def process_blog_dir(blog_dir):
    """Find all .md files, parse them, return sorted list of post dicts."""
    posts = []
    for filename in sorted(os.listdir(blog_dir)):
        if not filename.endswith(".md"):
            continue
        filepath = os.path.join(blog_dir, filename)
        if not os.path.isfile(filepath):
            continue
        post = parse_blog_post(filepath, filename)
        if post:
            posts.append(post)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts
