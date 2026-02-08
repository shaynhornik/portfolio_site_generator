# Portfolio Site Generator

A Python CLI tool that generates a complete static portfolio website from any GitHub user's public data. Dark theme with animated particle background, glassmorphism cards, and scroll animations.

**No `gh` CLI required** — just Python and a GitHub token.

## Features

- Generates a full static site from your GitHub profile:
  - Hero section with avatar, bio, and stats
  - Featured projects grid with language colors
  - Skills breakdown with animated progress bars
  - Blog pages from local markdown files (optional)
  - Recent activity feed
  - Contact/social links
- Animated particle network background (vanilla JS canvas)
- Glassmorphism cards with scroll fade-in animations
- Responsive design (mobile-friendly)
- One-command deploy to GitHub Pages

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/shaynhornik/portfolio_site_generator.git
cd portfolio_site_generator

# 2. Set up Python environment
python3 -m venv .venv
source .venv/bin/activate       # Linux/Mac
# .venv\Scripts\activate        # Windows
pip install -r requirements.txt

# 3. Generate your site
python portfolio_generator.py YOUR_GITHUB_USERNAME

# 4. Open site/index.html in your browser to preview
```

## Deploy to GitHub Pages

To auto-deploy, you need a GitHub personal access token:

1. Go to https://github.com/settings/tokens
2. Click **Generate new token (classic)**
3. Select the **repo** scope
4. Copy the token

Then run:

```bash
# Deploy with your token
python portfolio_generator.py YOUR_USERNAME --token YOUR_TOKEN --deploy

# Or set the token as an environment variable
export GITHUB_TOKEN=YOUR_TOKEN
python portfolio_generator.py YOUR_USERNAME --deploy
```

This will:
- Create a `YOUR_USERNAME.github.io` repo if it doesn't exist
- Push the generated site to it
- Your site will be live at `https://YOUR_USERNAME.github.io/`

## Usage

```bash
python portfolio_generator.py <username> [--token TOKEN] [--output DIR] [--blog DIR] [--deploy]
```

| Argument | Default | Description |
|----------|---------|-------------|
| `username` | (required) | GitHub username to generate site for |
| `--token`, `-t` | `GITHUB_TOKEN` env var | GitHub personal access token |
| `--output`, `-o` | `site` | Output directory |
| `--blog`, `-b` | `blog` | Directory containing `.md` blog posts |
| `--deploy`, `-d` | off | Deploy to GitHub Pages |

### Examples

```bash
# Generate locally only
python portfolio_generator.py octocat

# Generate and deploy
python portfolio_generator.py octocat --token ghp_abc123 --deploy

# Custom output directory
python portfolio_generator.py octocat --output my-site

# Include blog posts
python portfolio_generator.py octocat --blog ./my-posts --deploy
```

## Blog Posts

Create a `blog/` directory with `.md` files to add a blog section:

```markdown
---
title: My First Post
date: 2026-01-15
summary: A short description of this post.
---

Your markdown content here...
```

If no front matter is provided, the title is derived from the filename and the date from the file's modification time. If no `blog/` directory exists, the blog section is simply omitted.

## Requirements

- Python 3.8+
- A GitHub personal access token (for deployment; optional for local generation)

## License

MIT
