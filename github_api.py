"""GitHub API client for the portfolio site generator.

Fetches user profile, repositories, and activity from the GitHub REST API.
Uses only the Python standard library for HTTP requests.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime


API_BASE = "https://api.github.com"

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#2b7489",
    "Java": "#b07219",
    "C++": "#f34b7d",
    "C": "#555555",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
    "Swift": "#F05138",
    "Kotlin": "#A97BFF",
    "Shell": "#89e051",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Dart": "#00B4AB",
    "Lua": "#000080",
    "C#": "#178600",
    "Scala": "#c22d40",
    "R": "#198CE7",
    "Vim Script": "#199f4b",
    "Haskell": "#5e5086",
    "Elixir": "#6e4a7e",
    "Zig": "#ec915c",
}
DEFAULT_LANGUAGE_COLOR = "#858585"

EVENT_ICONS = {
    "PushEvent": "\u2191",       # up arrow
    "PullRequestEvent": "\u2442", # merge symbol
    "IssuesEvent": "\u25cb",      # circle
    "WatchEvent": "\u2605",       # star
    "CreateEvent": "\u002b",      # plus
    "ForkEvent": "\u2387",        # fork
    "IssueCommentEvent": "\u25e6", # small circle
}


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def _build_request(url, token=None):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github.v3+json")
    req.add_header("User-Agent", "portfolio-site-generator")
    if token:
        req.add_header("Authorization", f"token {token}")
    return req


def api_get(url, token=None):
    req = _build_request(url, token)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        if exc.code == 403:
            reset = exc.headers.get("X-RateLimit-Reset")
            msg = "API rate limit exceeded."
            if reset:
                reset_time = datetime.utcfromtimestamp(int(reset)).strftime(
                    "%Y-%m-%d %H:%M:%S UTC"
                )
                msg += f" Resets at {reset_time}."
            msg += " Use --token to authenticate for higher limits."
            print(f"Error: {msg}", file=sys.stderr)
            sys.exit(1)
        print(f"Error: GitHub API returned HTTP {exc.code} for {url}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Error: Network request failed - {exc.reason}", file=sys.stderr)
        sys.exit(1)


def api_post(url, data, token):
    """Perform a POST request against the GitHub API."""
    body = json.dumps(data).encode()
    req = _build_request(url, token)
    req.method = "POST"
    req.add_header("Content-Type", "application/json")
    req.data = body
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        if exc.code == 422:
            # Repo already exists or validation error
            return None
        print(f"Error: GitHub API returned HTTP {exc.code} for {url}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Error: Network request failed - {exc.reason}", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Data fetching
# ---------------------------------------------------------------------------

def fetch_profile(username, token=None):
    profile = api_get(f"{API_BASE}/users/{username}", token)
    if profile is None:
        print(f"Error: User '{username}' not found.", file=sys.stderr)
        sys.exit(1)
    return profile


def fetch_repos(username, token=None):
    repos = []
    page = 1
    while True:
        url = (
            f"{API_BASE}/users/{username}/repos"
            f"?sort=stars&direction=desc&per_page=100&page={page}"
        )
        batch = api_get(url, token)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_events(username, token=None):
    url = f"{API_BASE}/users/{username}/events/public?per_page=30"
    try:
        return api_get(url, token)
    except SystemExit:
        return []


# ---------------------------------------------------------------------------
# Data processing
# ---------------------------------------------------------------------------

def compute_language_stats(repos):
    counter = Counter()
    for repo in repos:
        lang = repo.get("language")
        if lang:
            counter[lang] += 1
    total = sum(counter.values())
    if total == 0:
        return []
    return [(lang, count / total * 100) for lang, count in counter.most_common()]


def top_repos(repos, n=6):
    original = [r for r in repos if not r.get("fork")]
    original.sort(key=lambda r: r.get("stargazers_count", 0), reverse=True)
    return original[:n]


def format_event(event):
    etype = event.get("type", "")
    repo_name = event.get("repo", {}).get("name", "")
    payload = event.get("payload", {})
    created = event.get("created_at", "")
    date_str = ""
    if created:
        try:
            dt = datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ")
            date_str = dt.strftime("%b %d")
        except ValueError:
            pass

    icon = EVENT_ICONS.get(etype, "\u2022")
    description = None

    if etype == "PushEvent":
        commits = payload.get("commits", [])
        count = len(commits) if commits else payload.get("size", 0)
        if count == 0:
            count = payload.get("distinct_size", 1)
        unit = "commit" if count == 1 else "commits"
        description = f"Pushed {count} {unit} to {repo_name}"
    elif etype == "PullRequestEvent":
        action = payload.get("action", "")
        pr = payload.get("pull_request", {})
        title = pr.get("title", "")
        description = f'{action.capitalize()} PR "{title}" in {repo_name}'
    elif etype == "IssuesEvent":
        action = payload.get("action", "")
        issue = payload.get("issue", {})
        title = issue.get("title", "")
        description = f'{action.capitalize()} issue "{title}" in {repo_name}'
    elif etype == "WatchEvent":
        description = f"Starred {repo_name}"
    elif etype == "CreateEvent":
        ref_type = payload.get("ref_type", "")
        ref = payload.get("ref", "")
        if ref_type == "repository":
            description = f"Created repository {repo_name}"
        elif ref:
            description = f"Created {ref_type} {ref} in {repo_name}"
    elif etype == "ForkEvent":
        forkee = payload.get("forkee", {}).get("full_name", "")
        description = f"Forked {repo_name} to {forkee}"
    elif etype == "IssueCommentEvent":
        issue = payload.get("issue", {})
        title = issue.get("title", "")
        description = f'Commented on "{title}" in {repo_name}'

    if description is None:
        return None

    return {
        "type": etype,
        "icon": icon,
        "description": description,
        "date": date_str,
        "repo": repo_name,
    }


def format_events(events, limit=10):
    result = []
    for event in events:
        formatted = format_event(event)
        if formatted:
            result.append(formatted)
        if len(result) >= limit:
            break
    return result
