# Portfolio Site Generator

A Python CLI tool that fetches any GitHub user's public profile data and generates a complete static portfolio website with a dark theme, animated particle background, and glassmorphism design.

## Features

- Fetches profile info, repositories, and activity from the GitHub API
- Generates a full static site with:
  - Hero section with avatar, bio, stats
  - Featured projects grid with language colors
  - Skills breakdown with animated progress bars
  - Blog pages from local markdown files (optional)
  - Recent activity feed
  - Contact/social links
- Animated particle network background (vanilla JS canvas)
- Glassmorphism cards with scroll fade-in animations
- Responsive design (mobile-friendly)
- Auto-deploy to GitHub Pages via `gh` CLI

## Requirements

- Python 3.8+
- `jinja2` and `markdown` (see requirements.txt)
- `gh` CLI (only needed for `--deploy`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python portfolio_generator.py <username> [--token TOKEN] [--output DIR] [--blog DIR] [--deploy]
```

### Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `username` | (required) | GitHub username |
| `--token`, `-t` | `GITHUB_TOKEN` env var | GitHub personal access token (optional, for higher rate limits) |
| `--output`, `-o` | `site` | Output directory |
| `--blog`, `-b` | `blog` | Directory containing `.md` blog posts (used only if it exists) |
| `--deploy`, `-d` | off | Auto-deploy to GitHub Pages |

### Examples

```bash
# Generate a site locally
python portfolio_generator.py octocat

# Generate and deploy to GitHub Pages
python portfolio_generator.py octocat --deploy

# Use a token for higher API rate limits
python portfolio_generator.py octocat --token ghp_yourtoken

# Custom output directory
python portfolio_generator.py octocat --output my-site
```

## Blog Posts

To add a blog section, create a `blog/` directory with `.md` files:

```markdown
---
title: My First Post
date: 2026-01-15
summary: A short description of this post.
---

Your markdown content here...
```

If no front matter is provided, the title is derived from the filename and the date from the file's modification time.

## Deployment

With `--deploy`, the tool will:
1. Create a `<username>.github.io` repo if it doesn't exist
2. Push the generated site to GitHub Pages
3. Your site will be live at `https://<username>.github.io/`

Requires the `gh` CLI to be installed and authenticated (`gh auth login`).

## License

MIT
