#!/usr/bin/env python3
"""Portfolio Site Generator.

Fetches a GitHub user's public data and generates a complete static
portfolio website with dark theme, particle background, and glassmorphism.

Usage:
    python portfolio_generator.py <username> [--token TOKEN] [--output DIR] [--blog DIR] [--deploy]
"""

import argparse
import os
import sys

import site_builder
import deployer


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a portfolio website from GitHub profile data.",
    )
    parser.add_argument("username", help="GitHub username")
    parser.add_argument(
        "-t", "--token", default=None,
        help="GitHub personal access token (overrides GITHUB_TOKEN env var)",
    )
    parser.add_argument(
        "-o", "--output", default="site",
        help="Output directory (default: site)",
    )
    parser.add_argument(
        "-b", "--blog", default="blog",
        help="Blog posts directory containing .md files (default: blog)",
    )
    parser.add_argument(
        "-d", "--deploy", action="store_true",
        help="Auto-deploy to GitHub Pages via gh CLI",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    token = args.token or os.environ.get("GITHUB_TOKEN")

    if token:
        print("Authenticating with provided token...")
    else:
        print("No token provided - using unauthenticated access (60 req/hr limit).")

    site_builder.build_site(args.username, token, args.output, args.blog)

    if args.deploy:
        deployer.deploy(args.username, token, args.output)

    print("\nDone!")


if __name__ == "__main__":
    main()
